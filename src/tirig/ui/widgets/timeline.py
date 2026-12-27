"""Play button, slider and clock."""
from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QSlider, QStyle, QWidget

from .. import theme
from .basics import label

FRAME_MS = 40
PLAY_SECONDS = 15  # a whole run plays in this time


def clock(seconds):
    minutes = int(round(seconds / 60))
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


class Timeline(QWidget):
    changed = Signal(float)  # s

    def __init__(self, t):
        super().__init__()
        self._t = t
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * theme.STEP)
        self.play, self.slider, self.clock = QPushButton(), QSlider(Qt.Orientation.Horizontal), label()
        self.play.setFixedSize(32, 28)
        self.play.setIconSize(QSize(14, 14))
        self.play.setStyleSheet("padding: 0;")
        self.slider.setSingleStep(60)
        self.slider.setPageStep(600)
        self.clock.setMinimumWidth(92)
        self.clock.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(self.play)
        row.addWidget(self.slider, 1)
        row.addWidget(self.clock)
        self._timer = QTimer(self)
        self._timer.setInterval(FRAME_MS)
        self._timer.timeout.connect(self._advance)
        self.play.clicked.connect(self._toggle)
        self.slider.valueChanged.connect(self._on_value)
        self.set_duration(None)

    def set_duration(self, seconds):
        """Set the length of the run and go to its end; None disables."""
        self._stop()
        self.setEnabled(seconds is not None)
        self.slider.blockSignals(True)
        self.slider.setRange(0, int(seconds or 0))
        self.slider.setValue(int(seconds or 0))
        self.slider.blockSignals(False)
        self._show_clock()

    @property
    def time(self):
        return float(self.slider.value())

    def set_time(self, seconds):
        self.slider.setValue(int(round(seconds)))

    def _on_value(self, value):
        self._show_clock()
        self.changed.emit(float(value))

    def _show_clock(self):
        self.clock.setText(f"{clock(self.slider.value())} / {clock(self.slider.maximum())}")

    def _toggle(self):
        if self._timer.isActive():
            self._stop()
            return
        if self.slider.value() == self.slider.maximum():
            self.slider.setValue(0)
        self._timer.start()
        self.retranslate()

    def _advance(self):
        step = max(1, round(self.slider.maximum() * FRAME_MS / 1000 / PLAY_SECONDS))
        self.slider.setValue(self.slider.value() + step)
        if self.slider.value() == self.slider.maximum():
            self._stop()

    def _stop(self):
        self._timer.stop()
        self.retranslate()

    def retranslate(self):
        playing = self._timer.isActive()
        icon = QStyle.StandardPixmap.SP_MediaPause if playing else QStyle.StandardPixmap.SP_MediaPlay
        self.play.setIcon(self.style().standardIcon(icon))
        text = self._t("view.pause" if playing else "view.play")
        self.play.setToolTip(text)
        self.play.setAccessibleName(text)
        self.slider.setAccessibleName(self._t("view.time"))
