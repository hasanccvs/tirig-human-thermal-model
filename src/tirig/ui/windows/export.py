"""Choose an output, its options and its language, then write the file."""
from functools import partial
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QDialog, QFileDialog, QHBoxLayout, QVBoxLayout, QWidget

from ... import export
from ...core.results import write_csv
from ...i18n.translator import Translator
from .. import theme
from ..runs import Task
from ..widgets.basics import NumberEdit, Segmented, button, label, line

# Output -> file formats it offers
KINDS = {"body": ("png", "svg"), "sequence": ("png",), "animation": ("gif",),
         "chart": ("png", "svg"), "data": ("csv",)}
SHOWS_VIEW = ("body", "sequence", "animation")
DEFAULT_SECONDS = 10


class _Row(QWidget):
    """Caption above a line of controls."""

    def __init__(self, *widgets, stretch=False):
        super().__init__()
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(theme.STEP)
        self.caption = label("muted", "small")
        column.addWidget(self.caption)
        row = QHBoxLayout()
        row.setSpacing(2 * theme.STEP)
        for widget in widgets:
            row.addWidget(widget, 1 if stretch else 0)
        if not stretch:
            row.addStretch(1)
        column.addLayout(row)


class ExportWindow(QDialog):
    def __init__(self, t, run, view, time, segment, parent=None):
        super().__init__(parent)
        self._t, self._run, self._view, self._time, self._segment = t, run, view, time, segment
        self._minutes = run.result.time[-1] / 60
        self.task, self._message = None, None
        self.setFixedWidth(460)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        column = QVBoxLayout(self)
        column.setContentsMargins(24, 20, 24, 16)
        column.setSpacing(3 * theme.STEP)

        self.kind = QComboBox()
        for name in KINDS:
            self.kind.addItem("", name)
        self.format = Segmented(str.upper, {"png": "png", "svg": "svg"}, "png")
        self.count = Segmented(str, {str(n): str(n) for n in export.SEQUENCE_LENGTHS}, "4")
        self.moments = [NumberEdit(t) for _ in range(max(export.SEQUENCE_LENGTHS))]
        speed = max(1, round(self._minutes / DEFAULT_SECONDS))
        self.start, self.end, self.speed = (NumberEdit(t, v) for v in (0, self._minutes, speed))
        self.language = Segmented(str.upper, {"tr": "tr", "en": "en"}, t.language)
        for edit in (*self.moments, self.start, self.end, self.speed):
            edit.setFixedWidth(60)
        self._rows = {
            "what": _Row(self.kind, stretch=True), "format": _Row(self.format), "count": _Row(self.count),
            "moments": _Row(*self.moments),
            "start": _Row(self.start), "end": _Row(self.end), "speed": _Row(self.speed),
            "language": _Row(self.language),
        }
        period = QHBoxLayout()
        for name, row in self._rows.items():
            if name in ("start", "end", "speed"):
                period.addWidget(row)
            if name == "speed":
                period.addStretch(1)
                column.addLayout(period)
            elif name not in ("start", "end"):
                column.addWidget(row)
        self.length, self.note = label("muted", "small", wrap=True), label("muted", "small", wrap=True)
        self.message = label("muted", "small", wrap=True)
        for widget in (self.length, self.note, line(), self.message):
            column.addWidget(widget)
        foot = QHBoxLayout()
        foot.addStretch(1)
        self.close_button, self.save = button(), button("primary")
        for b in (self.close_button, self.save):
            foot.addWidget(b)
        column.addStretch(1)
        column.addLayout(foot)

        self.kind.currentIndexChanged.connect(lambda _: self._arrange())
        self.count.changed.connect(lambda _: self._spread_moments())
        for edit in (*self.moments, self.start, self.end, self.speed):
            edit.textEdited.connect(lambda _: self._check())
        self.close_button.clicked.connect(self.reject)
        self.save.clicked.connect(self._choose_target)
        self.save.setDefault(True)
        self._spread_moments()
        self.retranslate()

    # --- options --------------------------------------------------------------

    @property
    def chosen(self):
        return self.kind.currentData()

    @property
    def extension(self):
        formats = KINDS[self.chosen]
        return self.format.value if len(formats) > 1 else formats[0]

    def _spread_moments(self):
        count = int(self.count.value)
        whole = self._minutes >= 2 * count
        for i, edit in enumerate(self.moments):
            minute = self._minutes * i / (count - 1)
            edit.set_value((round(minute) if whole and i < count - 1 else round(minute, 2))
                           if i < count else None)
            edit.setVisible(i < count)
        self._check()

    def _arrange(self):
        kind = self.chosen
        for name, kinds in {"format": ("body", "chart"), "count": ("sequence",), "moments": ("sequence",),
                            "start": ("animation",), "end": ("animation",), "speed": ("animation",),
                            "language": ("body", "sequence", "animation", "chart")}.items():
            self._rows[name].setVisible(kind in kinds)
        notes = []
        if kind == "body":
            notes.append(self._t("figure.moment", minute=self._t.compact(round(self._time / 60, 2))) + ".")
        if kind == "chart":
            notes.append(self._t(f"axis.segment.{self._segment}") + ".")
        if kind in SHOWS_VIEW:
            notes.append(self._t("export.view_note"))
        if kind == "data":
            notes.append(self._t("export.csv_note"))
        self.note.setText(" ".join(notes))
        self.length.setVisible(kind == "animation")
        self._message = None
        self._check()

    def _numbers(self, edits, low=0.0, high=None):
        """Values of the boxes, or None after marking the bad ones."""
        high = self._minutes if high is None else high
        values = []
        for edit in edits:
            try:
                value = edit.value()
                good = value is not None and low <= value <= high + 1e-9
            except ValueError:
                good = False
            edit.mark(not good)
            values.append(value if good else None)
        return None if None in values else values

    def _job(self):
        """The function that writes the file, or a (key, values) problem."""
        run, view, t = self._run, self._view, Translator(self.language.value)
        kind, limits = self.chosen, ("error.range", {"low": 0, "high": self._t.compact(self._minutes)})
        if kind == "body":
            return partial(export.body_image, run=run, time=self._time, view=view, t=t)
        if kind == "chart":
            return partial(export.chart, run=run, segment=self._segment, t=t)
        if kind == "data":
            return partial(write_csv, result=run.result)
        if kind == "sequence":
            minutes = self._numbers(self.moments[:int(self.count.value)])
            if minutes is None:
                return limits
            if any(a >= b for a, b in zip(minutes, minutes[1:])):
                return "export.moments_order", {}
            return partial(export.sequence, run=run, times=[m * 60 for m in minutes], view=view, t=t)
        period, speed = self._numbers([self.start, self.end]), self._numbers([self.speed], 0.01, 1000)
        if period is None:
            return limits
        if speed is None:
            return "error.number", {}
        if period[0] >= period[1]:
            return "export.order", {}
        seconds = export.animation_seconds(period[0] * 60, period[1] * 60, speed[0])
        self.length.setText(self._t("export.length", seconds=self._t.number(seconds, 1)))
        if seconds > export.MAX_ANIMATION_SECONDS:
            return "export.too_long", {"limit": export.MAX_ANIMATION_SECONDS}
        return partial(export.animation, run=run, view=view, t=t, start=period[0] * 60,
                       end=period[1] * 60, minutes_per_second=speed[0])

    def _check(self):
        job = self._job()
        usable = callable(job)
        self.save.setEnabled(usable and self.task is None)
        if not usable:
            self._say("error", *job)
        elif self._message is None or self._message[0] == "error":
            self._say("muted", None, {})

    def _say(self, role, key, values):
        self._message = (role, key, values)
        self.message.setProperty("role", role)
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.setText(self._t(key, **values) if key else "")

    # --- writing --------------------------------------------------------------

    def _choose_target(self):
        extension = self.extension
        name = export.file_name(self.chosen, self._run, Translator(self.language.value),
                                self._time, extension)
        path, _ = QFileDialog.getSaveFileName(self, self._t("export.title"), name,
                                              f"{self._t(f'filter.{extension}')} (*.{extension})")
        if path:
            self.write(path)

    def write(self, path):
        job = self._job()
        if not callable(job) or self.task is not None:
            return
        if Path(path).suffix.lower() != f".{self.extension}":
            path = f"{path}.{self.extension}"
        self.task = Task(partial(job, path), self)
        self.task.done.connect(lambda: self._finish("muted", "status.saved", name=Path(path).name))
        self.task.failed.connect(lambda: self._finish("error", "error.save"))
        self._say("muted", "status.saving", {})
        self.save.setEnabled(False)
        self.task.start()

    def _finish(self, role, key, **values):
        task, self.task = self.task, None
        task.wait()
        task.deleteLater()
        self.save.setEnabled(True)
        self._say(role, key, values)

    def done(self, result):
        """Closing waits for a file that is being written, so it is never cut short."""
        if self.task is not None:
            self.task.wait()
        super().done(result)

    def retranslate(self):
        t = self._t
        self.setWindowTitle(t("export.title"))
        for name, row in self._rows.items():
            row.caption.setText(t(f"export.{name}"))
        for i, name in enumerate(KINDS):
            self.kind.setItemText(i, t(f"export.{name}"))
        self.kind.setAccessibleName(t("export.what"))
        for edit, name in ((self.start, "start"), (self.end, "end"), (self.speed, "speed"),
                           *((m, "moments") for m in self.moments)):
            edit.setAccessibleName(t(f"export.{name}"))
        self.close_button.setText(t("button.close"))
        self.save.setText(t("export.save"))
        self._arrange()
