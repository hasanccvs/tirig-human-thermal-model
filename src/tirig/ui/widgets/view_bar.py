"""Choice of view: skin, core or difference."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QCheckBox, QComboBox, QHBoxLayout, QWidget

from .. import theme
from .basics import Segmented


class ViewBar(QWidget):
    changed = Signal()

    def __init__(self, t):
        super().__init__()
        self._t = t
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(3 * theme.STEP)
        self._mode = Segmented(t, {m: f"view.{m}" for m in ("skin", "core", "difference")}, "skin")
        self._reference = QComboBox()
        self._reference.addItem("", "set_point")
        self._reference.addItem("", "start")
        self._reference.hide()
        self._values = QCheckBox()
        self._values.setChecked(True)
        row.addWidget(self._mode)
        row.addWidget(self._reference)
        row.addStretch(1)
        row.addWidget(self._values)
        self._mode.changed.connect(self._on_mode)
        self._reference.currentIndexChanged.connect(lambda _: self.changed.emit())
        self._values.toggled.connect(lambda _: self.changed.emit())
        self.retranslate()

    @property
    def mode(self):
        return self._mode.value

    @property
    def table(self):
        return "difference" if self.mode == "difference" else "temperature"

    @property
    def reference(self):
        return self._reference.currentData()

    @property
    def show_values(self):
        return self._values.isChecked()

    def choose(self, mode):
        self._mode.choose(mode)

    def _on_mode(self, mode):
        self._reference.setVisible(mode == "difference")
        self.changed.emit()

    def retranslate(self):
        self._mode.retranslate()
        self._reference.setItemText(0, self._t("view.from_set_point"))
        self._reference.setItemText(1, self._t("view.from_start"))
        self._values.setText(self._t("view.values"))
