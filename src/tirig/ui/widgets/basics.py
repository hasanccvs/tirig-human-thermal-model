"""Small shared building blocks."""
from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QVBoxLayout, QWidget)

from ...outlines import LOGO
from .. import theme


def line():
    frame = QFrame()
    frame.setObjectName("line")
    return frame


def label(role=None, size="normal", bold=False, wrap=False):
    widget = QLabel()
    widget.setFont(theme.font(size, bold))
    if role:
        widget.setProperty("role", role)
    widget.setWordWrap(wrap)
    return widget


def button(kind=None):
    widget = QPushButton()
    if kind:
        widget.setProperty("kind", kind)
    return widget


class Logo(QWidget):
    """One of the logo files at a fixed height."""

    def __init__(self, name, height):
        super().__init__()
        self._drawing = QSvgRenderer(LOGO.joinpath(f"{name}.svg").read_bytes(), self)
        size = self._drawing.viewBoxF()
        self.setFixedSize(round(height * size.width() / size.height()), height)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._drawing.render(painter, QRectF(self.rect()))


class Segmented(QWidget):
    """A row of mutually exclusive buttons."""

    changed = Signal(str)

    def __init__(self, t, options, selected):
        """``options`` maps a value to its text key."""
        super().__init__()
        self._t, self._options, self._buttons = t, options, {}
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(theme.STEP)
        group = QButtonGroup(self)
        for value in options:
            b = button("segment")
            b.setCheckable(True)
            b.setChecked(value == selected)
            b.clicked.connect(lambda _=False, v=value: self.changed.emit(v))
            group.addButton(b)
            row.addWidget(b)
            self._buttons[value] = b
        self.retranslate()

    @property
    def value(self):
        return next(v for v, b in self._buttons.items() if b.isChecked())

    def choose(self, value):
        self._buttons[value].setChecked(True)
        self.changed.emit(value)

    def retranslate(self):
        for value, b in self._buttons.items():
            b.setText(self._t(self._options[value]))


class NumberEdit(QLineEdit):
    """Accepts a decimal comma or point and follows the current language."""

    def __init__(self, t, value=None):
        super().__init__()
        self._t = t
        self.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.setMinimumWidth(40)
        self.set_value(value)

    def set_value(self, value):
        self.setText("" if value is None else self._t.compact(value))

    def value(self):
        """The number, or None when empty. Raises ValueError otherwise."""
        return None if not self.text().strip() else self._t.parse(self.text())

    def mark(self, invalid):
        if bool(self.property("invalid")) != invalid:
            self.setProperty("invalid", invalid)
            self.style().unpolish(self)
            self.style().polish(self)

    def retranslate(self):
        try:
            self.set_value(self.value())
        except ValueError:
            pass  # keep what the user typed


class Field(QWidget):
    """Label above, number box, message below."""

    edited = Signal()

    def __init__(self, t, key, low, high):
        super().__init__()
        self._t, self._key, self.low, self.high = t, key, low, high
        self.touched = False
        self._message = None
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(theme.STEP)
        self.title, self.edit = label("muted", "small"), NumberEdit(t)
        self.setMinimumWidth(1)  # equal columns even when a message is long
        self.message = label("error", "small", wrap=True)
        for w in (self.title, self.edit, self.message):
            column.addWidget(w)
        self.title.setBuddy(self.edit)
        self.message.hide()
        self.edit.textEdited.connect(self._on_edit)
        self.retranslate()

    def _on_edit(self):
        self.touched = True
        self.edited.emit()

    def set_default(self, value):
        if not self.touched:
            self.edit.set_value(value)

    def read(self):
        """The value when valid; otherwise None, with the reason shown."""
        try:
            value = self.edit.value()
            if value is None:
                raise ValueError
        except ValueError:
            return self.show_error("error.number")
        if not self.low <= value <= self.high:
            return self.show_error("error.range", low=self.low, high=self.high)
        self.show_error(None)
        return value

    def show_error(self, key, **values):
        self._message = (key, values) if key else None
        self.edit.mark(key is not None)
        self.message.setVisible(key is not None)
        if key:
            self.message.setText(self._t(key, **values))
            self.edit.setAccessibleDescription(self.message.text())

    def retranslate(self):
        self.title.setText(self._t(self._key))
        self.edit.setAccessibleName(self.title.text())
        self.edit.retranslate()
        if self._message:
            self.message.setText(self._t(self._message[0], **self._message[1]))


class ValueRows(QWidget):
    """Names on the left, right-aligned values on the right."""

    def __init__(self, t, keys):
        super().__init__()
        self._t, self._keys = t, keys
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setVerticalSpacing(theme.STEP)
        grid.setColumnStretch(0, 1)
        self._names, self._values = [], []
        for row in range(len(keys)):
            name, value = label("muted"), label(bold=True)
            value.setAlignment(Qt.AlignmentFlag.AlignRight)
            grid.addWidget(name, row, 0)
            grid.addWidget(value, row, 1)
            self._names.append(name)
            self._values.append(value)
        self.retranslate()

    def set_values(self, texts):
        for widget, text in zip(self._values, texts):
            widget.setText(text)

    def texts(self):
        return [v.text() for v in self._values]

    def retranslate(self):
        for widget, key in zip(self._names, self._keys):
            widget.setText(self._t(key))
