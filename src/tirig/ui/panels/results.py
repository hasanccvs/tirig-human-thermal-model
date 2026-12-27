"""Right panel: selected region, whole body and confidence."""
import numpy as np
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QComboBox, QScrollArea, QVBoxLayout, QWidget

from ...core.parameters import LAYERS, SEGMENTS
from ...core.scenario import assumptions
from .. import theme
from ..widgets.basics import ValueRows, button, label, line
from ..widgets.body_view import SectionView

DASH = "–"
WHOLE_BODY = ("mean_skin", "sweating", "skin_blood_flow", "metabolic_heat")


def whole_body_values(result, time):
    """Mean skin °C, sweating W/m², skin blood flow L/h, metabolic heat W/m²."""
    def at(series):
        return float(np.interp(time, result.time, series))

    area = result.body.total_area
    return (result.at(time).mean_skin, at(result.sweat) / area,
            at(result.skin_blood_flow), at(result.metabolism) / area)


class ResultPanel(QWidget):
    segment_chosen = Signal(str)
    sources_wanted = Signal()

    def __init__(self, t):
        super().__init__()
        self._t, self._titles = t, []
        self._result, self._scenario, self._time = None, None, 0.0
        self._scale = theme.TEMPERATURE_RANGE
        self.setObjectName("right")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setFixedWidth(theme.SIDE_PANEL)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(1, 0, 0, 0)
        inside = QWidget()
        inside.setObjectName("scrolled")
        column = QVBoxLayout(inside)
        column.setContentsMargins(16, 12, 16, 12)
        column.setSpacing(2 * theme.STEP)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inside)
        outer.addWidget(scroll)

        self._title(column, "result.region")
        self.segment = QComboBox()
        for name in SEGMENTS:
            self.segment.addItem("", name)
        self.segment.activated.connect(lambda _: self.segment_chosen.emit(self.segment.currentData()))
        column.addWidget(self.segment)
        self.section = SectionView()
        column.addWidget(self.section)
        self.layers = ValueRows(t, [f"axis.layer.{name}" for name in LAYERS])
        column.addWidget(self.layers)
        column.addWidget(line())
        self._title(column, "result.whole_body")
        self.body = ValueRows(t, [f"result.{name}" for name in WHOLE_BODY])
        column.addWidget(self.body)
        column.addWidget(line())
        self._title(column, "confidence.title")
        self.confidence = label("muted", wrap=True)
        self.sources = button("link")
        self.sources.clicked.connect(self.sources_wanted)
        column.addWidget(self.confidence)
        column.addWidget(self.sources, 0, Qt.AlignmentFlag.AlignLeft)
        column.addStretch(1)
        self.select("trunk")
        self.retranslate()

    def _title(self, column, key):
        title = label(size="subtitle", bold=True)
        column.addWidget(title)
        self._titles.append((title, key))

    def select(self, segment):
        self.segment.setCurrentIndex(SEGMENTS.index(segment))
        self._refresh()

    def show_run(self, scenario, result):
        self._scenario, self._result = scenario, result
        self._show_confidence()

    def set_scale(self, low, high):
        self._scale = (low, high)
        self._refresh()

    def set_time(self, time):
        self._time = time
        self._refresh()

    def _refresh(self):
        if self._result is None:
            self.layers.set_values([DASH] * len(LAYERS))
            self.body.set_values([DASH] * len(WHOLE_BODY))
            return
        index, t = self.segment.currentIndex(), self._t
        values = self._result.at(self._time).tissue[index]
        self.section.show_section(self._result.body.layer_radii[index], values, *self._scale)
        self.layers.set_values([f"{t.number(v)} °C" for v in values])
        skin, sweat, flow, heat = whole_body_values(self._result, self._time)
        self.body.set_values([f"{t.number(skin)} °C", f"{t.number(sweat, 0)} W/m²",
                              f"{t.number(flow, 0)} L/h", f"{t.number(heat, 0)} W/m²"])

    def _show_confidence(self):
        keys = assumptions(self._scenario) if self._scenario else []
        self.confidence.setVisible(self._scenario is not None)
        if keys:
            self.confidence.setText("\n".join(
                [self._t("confidence.intro"), *("• " + self._t(f"coefficient.{k}") for k in keys)]))
        else:
            self.confidence.setText(self._t("confidence.none"))

    def retranslate(self):
        for title, key in self._titles:
            title.setText(self._t(key))
        for i, name in enumerate(SEGMENTS):
            self.segment.setItemText(i, self._t(f"axis.segment.{name}"))
        self.segment.setAccessibleName(self._t("result.region"))
        self.section.setToolTip(self._t("result.section"))
        self.sources.setText(self._t("confidence.sources"))
        self.layers.retranslate()
        self.body.retranslate()
        self._show_confidence()
        self._refresh()
