"""Temperature of the selected region's layers over time."""
import math

import pyqtgraph as pg
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from ...core.parameters import LAYERS
from .. import theme
from .basics import label


class _Axis(pg.AxisItem):
    def __init__(self, t, orientation):
        super().__init__(orientation)
        self._t = t
        self.setTickFont(theme.font("small"))
        self.setPen(theme.LINE_STRONG)
        self.setTextPen(theme.TEXT_MUTED)

    def tickStrings(self, values, scale, spacing):
        digits = max(0, -math.floor(math.log10(spacing * scale)))
        return [self._t.number(v * scale, digits) for v in values]


class Chart(QWidget):
    time_picked = Signal(float)  # s

    def __init__(self, t):
        super().__init__()
        self._t = t
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(theme.STEP)
        head = QHBoxLayout()
        head.setSpacing(3 * theme.STEP)
        self.title = label(bold=True)
        head.addWidget(self.title)
        head.addStretch(1)
        self._legend = []
        for _ in LAYERS:
            item = label("muted", "small")
            head.addWidget(item)
            self._legend.append(item)
        column.addLayout(head)

        self._axes = {side: _Axis(t, side) for side in ("bottom", "left")}
        self.plot = pg.PlotWidget(axisItems=self._axes)
        self.plot.setMinimumHeight(120)
        self.plot.setMenuEnabled(False)
        self.plot.hideButtons()
        self.plot.setMouseEnabled(x=False, y=False)
        self.plot.showGrid(y=True, alpha=0.15)
        self.lines = [self.plot.plot(pen=pg.mkPen(c, width=2)) for c in theme.LAYER_COLOURS]
        self.cursor = pg.InfiniteLine(angle=90, movable=True, pen=pg.mkPen(theme.TEXT, width=1),
                                      hoverPen=pg.mkPen(theme.ACCENT, width=2))
        self.cursor.sigDragged.connect(lambda c: self.time_picked.emit(c.value() * 60))
        self.cursor.hide()
        self.plot.addItem(self.cursor)
        self.plot.scene().sigMouseClicked.connect(self._on_click)
        column.addWidget(self.plot, 1)
        self.segment = "trunk"
        self._show_ticks(False)  # nothing to measure before the first run
        self.retranslate()

    def _show_ticks(self, visible):
        for axis in self._axes.values():
            axis.setStyle(showValues=visible)

    def _on_click(self, event):
        if self.cursor.isVisible():
            self.time_picked.emit(self.plot.plotItem.vb.mapSceneToView(event.scenePos()).x() * 60)

    def show_run(self, result, segment, index):
        self.segment = segment
        minutes = result.time / 60
        for layer, item in enumerate(self.lines):
            item.setData(minutes, result.tissue[:, index, layer])
        self.cursor.setBounds((0, minutes[-1]))
        self.cursor.show()
        self._show_ticks(True)
        self.plot.setXRange(0, minutes[-1], padding=0.03)
        self.retranslate()

    def set_time(self, seconds):
        self.cursor.setValue(seconds / 60)

    def retranslate(self):
        self.title.setText(self._t(f"axis.segment.{self.segment}"))
        for item, layer, colour in zip(self._legend, LAYERS, theme.LAYER_COLOURS):
            item.setText(f'<span style="color:{colour}">━</span> {self._t(f"axis.layer.{layer}")}')
        style = {"color": theme.TEXT_MUTED, "font-size": f"{theme.FONT_PX['small']}px"}
        self._axes["bottom"].setLabel(self._t("result.chart_time"), **style)
        self._axes["left"].setLabel(self._t("result.chart_temperature"), **style)
        for axis in self._axes.values():
            axis.picture = None
            axis.update()
