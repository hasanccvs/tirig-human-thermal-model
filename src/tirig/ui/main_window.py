"""The main window: ties inputs, figure, time, chart and results together."""
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QMainWindow, QMenuBar, QVBoxLayout, QWidget

from ..core.parameters import SEGMENTS
from ..core.scenario import REMARKS, notices, read_study, write_study
from ..run import Run, View, view_values
from . import theme
from .panels.inputs import InputPanel
from .panels.results import ResultPanel
from .runs import Worker
from .widgets.basics import Logo, Segmented, button, label
from .widgets.body_view import BodyView, ColourScale
from .widgets.chart import Chart
from .widgets.timeline import Timeline
from .widgets.view_bar import ViewBar
from .windows.about import AboutWindow
from .windows.coefficients import CoefficientsWindow
from .windows.compare import CompareWindow
from .windows.export import ExportWindow


class _Status(QWidget):
    """State on the left, lasting warnings on the right."""

    def __init__(self, t):
        super().__init__()
        self._t, self._state, self._values, self._notices = t, "status.empty", {}, ()
        self.setObjectName("status")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        row = QHBoxLayout(self)
        row.setContentsMargins(16, 5, 16, 5)
        row.setSpacing(4 * theme.STEP)
        self.state = label("muted", "small")
        self.warnings, self.remarks = label("warning", "small", bold=True), label("muted", "small")
        for widget in (self.state, self.warnings, self.remarks):
            row.addWidget(widget)
        row.addStretch(1)

    def show_state(self, key, **values):
        self._state, self._values = key, values
        self.retranslate()

    def show_notices(self, codes):
        self._notices = tuple(codes)
        self.retranslate()

    def retranslate(self):
        t = self._t
        self.state.setText(t(self._state, **self._values))
        for widget, key, chosen in (
                (self.warnings, "status.warning", [c for c in self._notices if c not in REMARKS]),
                (self.remarks, "status.note", [c for c in self._notices if c in REMARKS])):
            text = t(key, text="; ".join(t(f"warning.{c}") for c in chosen)) if chosen else ""
            widget.setText(text)
            widget.setToolTip(text)
            widget.setVisible(bool(chosen))
            widget.setMinimumWidth(0)


class MainWindow(QMainWindow):
    def __init__(self, t, on_language=None):
        super().__init__()
        self.t, self._on_language = t, on_language
        self.runs, self.run, self.worker = [], None, None
        self.segment = "trunk"
        self._compare = self._coefficients = self._about = None
        self.setMinimumSize(1280, 720)
        self._build_header()
        self._build_body()
        t.changed.append(self.retranslate)
        self.retranslate()
        self._on_edit()

    # --- layout ---------------------------------------------------------------

    def _build_header(self):
        header = QWidget()
        header.setObjectName("header")
        header.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        row = QHBoxLayout(header)
        row.setContentsMargins(16, 6, 16, 6)
        row.setSpacing(4 * theme.STEP)
        name = QHBoxLayout()
        name.setSpacing(2 * theme.STEP)
        self._title, self._subtitle = label(size="subtitle", bold=True), label("muted")
        for widget in (Logo("tirig-mark", 28), self._title, self._subtitle):
            name.addWidget(widget)
        row.addLayout(name)
        bar = QMenuBar()
        bar.setNativeMenuBar(False)
        self._menus, self.actions_ = {}, {}
        for menu, actions in {"file": ("open", "save", "export", "quit"), "run": ("calculate", "cancel", "compare"),
                              "help": ("coefficients", "about")}.items():
            self._menus[menu] = bar.addMenu("")
            for name in actions:
                self.actions_[name] = action = QAction(self)
                self._menus[menu].addAction(action)
        self.actions_["calculate"].setShortcut(QKeySequence("F5"))
        self.actions_["cancel"].setShortcut(QKeySequence("Esc"))
        self.actions_["cancel"].setEnabled(False)
        self.actions_["quit"].setShortcut(QKeySequence("Ctrl+Q"))
        self.actions_["open"].setShortcut(QKeySequence("Ctrl+O"))
        self.actions_["save"].setShortcut(QKeySequence("Ctrl+S"))
        self.actions_["export"].setShortcut(QKeySequence("Ctrl+E"))
        self.actions_["export"].setEnabled(False)
        for name, slot in (("open", self.choose_study), ("save", self.choose_study_target),
                           ("export", self.open_export), ("quit", self.close), ("calculate", self.calculate), ("cancel", self.cancel),
                           ("compare", self.open_compare), ("coefficients", self.open_coefficients),
                           ("about", self.open_about)):
            self.actions_[name].triggered.connect(lambda _=False, s=slot: s())
        bar.setFont(theme.font())
        row.addWidget(bar, 0, Qt.AlignmentFlag.AlignVCenter)
        row.addStretch(1)
        self.details = button("segment")
        self.details.setCheckable(True)
        self.details.setChecked(True)
        row.addWidget(self.details)
        self.language = Segmented(lambda code: code.upper(), {"tr": "tr", "en": "en"}, self.t.language)
        self.language.changed.connect(self._choose_language)
        row.addWidget(self.language)
        self.setMenuWidget(header)

    def _build_body(self):
        t = self.t
        self.inputs, self.results, self.status = InputPanel(t), ResultPanel(t), _Status(t)
        self.bar, self.body, self.scale = ViewBar(t), BodyView(t), ColourScale(t)
        self.timeline, self.chart = Timeline(t), Chart(t)
        centre = QWidget()
        centre.setObjectName("surface")
        centre.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        column = QVBoxLayout(centre)
        column.setContentsMargins(16, 10, 16, 10)
        column.setSpacing(2 * theme.STEP)
        column.addWidget(self.bar)
        figure = QHBoxLayout()
        figure.addWidget(self.body, 1)
        figure.addWidget(self.scale)
        column.addLayout(figure, 3)
        column.addWidget(self.timeline)
        column.addWidget(self.chart, 2)

        root = QWidget()
        rows = QVBoxLayout(root)
        rows.setContentsMargins(0, 0, 0, 0)
        rows.setSpacing(0)
        panels = QHBoxLayout()
        panels.setSpacing(0)
        for widget, stretch in ((self.inputs, 0), (centre, 1), (self.results, 0)):
            panels.addWidget(widget, stretch)
        rows.addLayout(panels, 1)
        rows.addWidget(self.status)
        self.setCentralWidget(root)

        self.inputs.edited.connect(self._on_edit)
        self.inputs.calculate.connect(self.calculate)
        self.inputs.cancel.connect(self.cancel)
        self.details.toggled.connect(self.results.setVisible)
        self.body.clicked.connect(self.select)
        self.results.segment_chosen.connect(self.select)
        self.results.sources_wanted.connect(self.open_coefficients)
        self.bar.changed.connect(self._draw)
        self.scale.changed.connect(self._draw)
        self.timeline.changed.connect(lambda _: self._draw())
        self.chart.time_picked.connect(self.timeline.set_time)

    # --- calculation ----------------------------------------------------------

    def _on_edit(self):
        scenario = self.inputs.scenario()
        changed = self.run is not None and scenario != self.run.scenario
        self.inputs.set_stale(changed)
        # Warnings of the result on screen stay until that result is replaced.
        shown = list(self.run.notices) if self.run else []
        if scenario:
            shown += [n for n in notices(scenario) if n not in shown]
        self.status.show_notices(shown)
        if self.worker is None:
            self.status.show_state(
                "status.invalid" if scenario is None else "status.stale" if changed
                else "status.ready" if self.run else "status.empty")
        if self.run is None:
            self._draw_empty()

    def calculate(self):
        if self.worker is not None:
            return
        scenario = self.inputs.scenario()
        if scenario is None:
            self.status.show_state("status.invalid")
            return
        self.worker = Worker(scenario, self)
        self.worker.done.connect(lambda result, codes: self._on_done(scenario, result, codes))
        self.worker.failed.connect(lambda: self._finish("error.calculation"))
        self.worker.cancelled.connect(lambda: self._finish("status.cancelled"))
        self._set_running(True)
        self.status.show_state("status.running")
        self.worker.start()

    def cancel(self):
        if self.worker is not None:
            self.worker.cancel()

    def _set_running(self, running):
        self.inputs.set_running(running)
        self.actions_["calculate"].setEnabled(not running)
        self.actions_["cancel"].setEnabled(running)

    def _finish(self, state):
        worker, self.worker = self.worker, None
        worker.wait()
        worker.deleteLater()
        self._set_running(False)
        self.status.show_state(state)

    def _on_done(self, scenario, result, codes):
        self._finish("status.ready")
        self.run = Run(len(self.runs) + 1, scenario, result, codes)
        self.runs.append(self.run)
        self.actions_["export"].setEnabled(True)
        self.results.show_run(scenario, result)
        self.timeline.set_duration(result.time[-1])
        self.select(self.segment)
        self._on_edit()
        if self._compare:
            self._compare.set_runs(self.runs)

    def closeEvent(self, event):
        if self.worker is not None:
            self.worker.cancel()
            self.worker.wait()
        super().closeEvent(event)

    # --- files ----------------------------------------------------------------

    def choose_study(self):
        path, _ = QFileDialog.getOpenFileName(self, self.t("menu.open"), "", self._study_filter())
        if path:
            self.load_study(path)

    def choose_study_target(self):
        if self.inputs.scenario() is None:
            self.status.show_state("status.invalid")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, self.t("menu.save"), f"{self.t('file.study')}.json", self._study_filter())
        if path:
            self.save_study(path)

    def _study_filter(self):
        return f"{self.t('filter.json')} (*.json)"

    def load_study(self, path):
        """Read a study, show its inputs and calculate it."""
        if self.worker is not None:
            return
        try:
            scenario = read_study(path)
        except (OSError, ValueError):
            self.status.show_state("error.open")
            return
        self.inputs.load(scenario)
        self.calculate()

    def save_study(self, path):
        try:
            write_study(path, self.inputs.scenario())
        except OSError:
            self.status.show_state("error.save")
        else:
            self.status.show_state("status.saved", name=Path(path).name)

    def open_export(self):
        if self.run is None:
            return
        view = View(self.bar.mode, self.bar.reference, self.scale.low, self.scale.high,
                    self.bar.show_values)
        ExportWindow(self.t, self.run, view, self.timeline.time, self.segment, self).open()

    # --- display --------------------------------------------------------------

    def select(self, segment):
        self.segment = segment
        self.body.selected = segment
        self.results.select(segment)
        if self.run:
            self.chart.show_run(self.run.result, segment, SEGMENTS.index(segment))
        self._draw()

    def _draw(self):
        self.scale.use(self.bar.table)
        if self.run is None:
            self._draw_empty()
            return
        time = self.timeline.time
        self.body.show_values = self.bar.show_values
        self.body.show_data(self.run.figure,
                            view_values(self.run, time, self.bar.mode, self.bar.reference),
                            self.scale.low, self.scale.high, self.bar.table)
        if self.bar.table == "temperature":
            self.results.set_scale(self.scale.low, self.scale.high)
        self.results.set_time(time)
        self.chart.set_time(time)

    def _draw_empty(self):
        self.body.show_data(self.inputs.group.value, {}, self.scale.low, self.scale.high)

    # --- other windows and language -------------------------------------------

    def _open(self, window):
        window.show()
        window.raise_()
        window.activateWindow()

    def open_compare(self):
        if self._compare is None:
            self._compare = CompareWindow(self.t, self.runs, self)
        self._open(self._compare)

    def open_coefficients(self):
        if self._coefficients is None:
            self._coefficients = CoefficientsWindow(self.t, self)
        self._open(self._coefficients)

    def open_about(self):
        if self._about is None:
            self._about = AboutWindow(self.t, self)
        self._open(self._about)

    def _choose_language(self, code):
        self.t.set_language(code)
        if self._on_language:
            self._on_language(code)

    def retranslate(self):
        t = self.t
        self.setWindowTitle(f"{t('app.title')} - {t('app.subtitle')}")
        self._title.setText(t("app.title"))
        self._subtitle.setText(t("app.subtitle"))
        self.details.setText(t("menu.details"))
        for name, menu in self._menus.items():
            menu.setTitle(t(f"menu.{name}"))
        for name, action in self.actions_.items():
            action.setText(t(f"menu.{name}"))
        for widget in (self.inputs, self.results, self.status, self.bar, self.body, self.scale,
                       self.timeline, self.chart, self._compare, self._coefficients, self._about):
            if widget is not None:
                widget.retranslate()
