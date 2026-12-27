"""Two runs side by side on one colour scale."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QDialog, QGridLayout, QHBoxLayout, QVBoxLayout,
                               QWidget)

from ...run import view_values
from .. import theme
from ..panels.results import whole_body_values
from ..widgets.basics import label, line
from ..widgets.body_view import BodyView, ColourScale
from ..widgets.timeline import Timeline
from ..widgets.view_bar import ViewBar

# Text key, decimals, unit
ROWS = (("compare.trunk_core", 2, "°C"), ("result.mean_skin", 2, "°C"), ("result.sweating", 0, "W/m²"),
        ("result.skin_blood_flow", 0, "L/h"), ("result.metabolic_heat", 0, "W/m²"))


def summary(run, time):
    time = min(time, run.result.time[-1])
    return (float(run.result.at(time).tissue[1, 0]), *whole_body_values(run.result, time))


class CompareWindow(QDialog):
    def __init__(self, t, runs, parent=None):
        super().__init__(parent)
        self._t, self._runs = t, []
        self.resize(1080, 680)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        surface = QWidget()
        surface.setObjectName("surface")
        outer.addWidget(surface)
        column = QVBoxLayout(surface)
        column.setContentsMargins(16, 12, 16, 12)
        column.setSpacing(3 * theme.STEP)
        self.empty = label("muted", wrap=True)
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        column.addWidget(self.empty, 1)
        self.content = QWidget()
        column.addWidget(self.content, 1)
        inner = QVBoxLayout(self.content)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.setSpacing(3 * theme.STEP)
        self.bar = ViewBar(t)
        inner.addWidget(self.bar)
        sides = QHBoxLayout()
        sides.setSpacing(4 * theme.STEP)
        self.choices, self.bodies, self._heads = [], [], []
        for _ in range(2):
            side = QVBoxLayout()
            head, choice, body = label("muted", "small"), QComboBox(), BodyView(t, full_height=True)
            choice.setSizeAdjustPolicy(
                QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            choice.currentIndexChanged.connect(self._on_choice)
            for w in (head, choice):
                side.addWidget(w)
            side.addWidget(body, 1)
            sides.addLayout(side, 1)
            self._heads.append(head)
            self.choices.append(choice)
            self.bodies.append(body)
        self.scale = ColourScale(t)
        sides.addWidget(self.scale)
        inner.addLayout(sides, 1)
        self.timeline = Timeline(t)
        inner.addWidget(self.timeline)
        inner.addWidget(line())
        grid = QGridLayout()
        grid.setHorizontalSpacing(6 * theme.STEP)
        grid.setVerticalSpacing(theme.STEP)
        grid.setColumnStretch(0, 1)
        self.cells = []
        for r in range(len(ROWS) + 1):
            row = []
            for c in range(4):
                cell = label("muted" if r == 0 or c == 0 else None, bold=r > 0 and c > 0)
                if c:
                    cell.setAlignment(Qt.AlignmentFlag.AlignRight)
                grid.addWidget(cell, r, c)
                row.append(cell)
            self.cells.append(row)
        inner.addLayout(grid)
        for signal in (self.bar.changed, self.scale.changed):
            signal.connect(self._draw)
        self.timeline.changed.connect(lambda _: self._draw())
        self.set_runs(runs)

    def set_runs(self, runs):
        """Offer the given runs and pick the last two."""
        self._runs = list(runs)
        enough = len(self._runs) >= 2
        self.content.setVisible(enough)
        self.empty.setVisible(not enough)
        for choice, offset in zip(self.choices, (2, 1)):
            choice.blockSignals(True)
            choice.clear()
            for run in self._runs:
                choice.addItem("", run)
            choice.setCurrentIndex(len(self._runs) - offset if enough else -1)
            choice.blockSignals(False)
        self.retranslate()
        if enough:
            self._on_choice()

    def _chosen(self):
        return [self._runs[c.currentIndex()] for c in self.choices]

    def _on_choice(self, _=None):
        self.timeline.set_duration(max(r.result.time[-1] for r in self._chosen()))
        self._draw()

    def _draw(self):
        if len(self._runs) < 2:
            return
        self.scale.use(self.bar.table)
        time, both = self.timeline.time, []
        for run, body in zip(self._chosen(), self.bodies):
            own = min(time, run.result.time[-1])
            body.show_values = self.bar.show_values
            body.show_data(run.figure, view_values(run, own, self.bar.mode, self.bar.reference),
                           self.scale.low, self.scale.high, self.bar.table)
            both.append(summary(run, time))
        for row, (_, digits, unit), first, second in zip(self.cells[1:], ROWS, *both):
            row[1].setText(f"{self._t.number(first, digits)} {unit}")
            row[2].setText(f"{self._t.number(second, digits)} {unit}")
            row[3].setText(f"{self._t.number(second - first, digits, sign=True)} {unit}")

    def retranslate(self):
        t = self._t
        self.setWindowTitle(t("compare.title"))
        self.empty.setText(t("compare.need_two"))
        heads = (t("compare.quantity"), t("compare.left"), t("compare.right"), t("compare.difference"))
        for cell, text in zip(self.cells[0], heads):
            cell.setText(text)
        for row, (key, _, _) in zip(self.cells[1:], ROWS):
            row[0].setText(t(key))
        for head, choice, text in zip(self._heads, self.choices, heads[1:3]):
            head.setText(text)
            choice.setAccessibleName(text)
            for i, run in enumerate(self._runs):
                choice.setItemText(i, run.name(t))
        for widget in (self.bar, self.scale, self.timeline, *self.bodies):
            widget.retranslate()
        self._draw()
