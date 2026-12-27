"""The coloured body figure, its colour scale and the limb cross-section."""
import math
from functools import cache

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QHBoxLayout, QSizePolicy, QToolTip, QVBoxLayout, QWidget

from ...core.parameters import SEGMENTS
from ...outlines import CENTRE, INSIDE, load_outline
from .. import theme
from .basics import NumberEdit


def _painter_path(commands):
    path = QPainterPath()
    for command, v in commands:
        if command == "M":
            path.moveTo(*v)
        elif command == "L":
            path.lineTo(*v)
        elif command == "C":
            path.cubicTo(*v)
        else:
            path.closeSubpath()
    return path


@cache
def load_figure(name):
    return {segment: _painter_path(c) for segment, c in load_outline(name).items()}


class BodyView(QWidget):
    clicked = Signal(str)

    def __init__(self, t, full_height=False):
        """``full_height`` keeps the true size ratio between figures."""
        super().__init__()
        self._t, self._full_height = t, full_height
        self.figure, self.values, self.selected = "male", {}, None
        self.low, self.high = theme.TEMPERATURE_RANGE
        self.table, self.show_values, self.signed = "temperature", True, False
        self.setMouseTracking(True)
        self.setMinimumSize(220, 200)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def show_data(self, figure, values, low, high, table="temperature"):
        """``values`` maps segment names to numbers; empty shows a plain figure."""
        self.figure, self.values, self.low, self.high = figure, values, low, high
        self.table, self.signed = table, table == "difference"
        self.update()

    def _placement(self):
        """Scale and offset from figure to widget coordinates."""
        bounds = QRectF()
        for path in load_figure(self.figure).values():
            bounds = bounds.united(path.boundingRect())
        if self._full_height:
            bounds.setTop(18)
        margin = 2 * theme.STEP
        scale = min((self.height() - 2 * margin) / bounds.height(),
                    (self.width() - 140) / bounds.width())
        x = self.width() / 2 - bounds.center().x() * scale
        y = self.height() - margin - bounds.bottom() * scale
        return scale, x, y

    def segment_at(self, position):
        scale, x, y = self._placement()
        point = QPointF((position.x() - x) / scale, (position.y() - y) / scale)
        return next((s for s, p in load_figure(self.figure).items() if p.contains(point)), None)

    def centre_of(self, segment):
        """A widget position inside the segment (its right-hand part for limbs)."""
        scale, x, y = self._placement()
        part = self._right_part(segment)
        c = part.boundingRect().center()
        return QPointF(c.x() * scale + x, c.y() * scale + y)

    def _right_part(self, segment):
        path = load_figure(self.figure)[segment]
        if segment in INSIDE:
            return path
        half = QPainterPath()
        half.addRect(QRectF(CENTRE, 0, CENTRE, 1040))
        return path.intersected(half)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        scale, x, y = self._placement()
        figure = load_figure(self.figure)
        painter.save()
        painter.translate(x, y)
        painter.scale(scale, scale)
        for segment, path in figure.items():
            painter.setPen(QPen(QColor(theme.SURFACE), 1.5 / scale))
            painter.setBrush(self._colour(segment))
            painter.drawPath(path)
        if self.selected:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(theme.TEXT), 2 / scale))
            painter.drawPath(figure[self.selected])
        painter.restore()
        if self.values and self.show_values:
            self._paint_values(painter, scale, x, y)

    def _colour(self, segment):
        if segment not in self.values:
            return QColor(theme.NO_DATA)
        return theme.data_colour(self.values[segment], self.low, self.high, self.table)

    def _paint_values(self, painter, scale, x, y):
        painter.setFont(theme.font(bold=True))
        for segment in self.values:
            text = self._t.number(self.values[segment], 1, self.signed)
            box = self._right_part(segment).boundingRect()
            cy = box.center().y() * scale + y
            if segment in INSIDE:
                painter.setPen(theme.readable_on(self._colour(segment)))
                cx = box.center().x() * scale + x
                painter.drawText(QRectF(cx - 40, cy - 12, 80, 24), Qt.AlignmentFlag.AlignCenter, text)
                continue
            # Limbs are too narrow: write beside them, joined by a short line.
            part = self._right_part(segment)
            strip = QPainterPath()
            strip.addRect(QRectF(CENTRE, box.center().y() - 1, CENTRE, 2))
            edge = part.intersected(strip).boundingRect().right() * scale + x
            painter.setPen(QPen(QColor(theme.LINE_STRONG), 1))
            painter.drawLine(QPointF(edge + 3, cy), QPointF(edge + 13, cy))
            painter.setPen(QColor(theme.TEXT))
            painter.drawText(QRectF(edge + 17, cy - 12, 60, 24),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)

    def mousePressEvent(self, event):
        segment = self.segment_at(event.position())
        if segment and event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(segment)

    def mouseMoveEvent(self, event):
        segment = self.segment_at(event.position())
        self.setCursor(Qt.CursorShape.PointingHandCursor if segment else Qt.CursorShape.ArrowCursor)
        if segment:
            text = self._t(f"axis.segment.{segment}")
            if segment in self.values:
                text += f"  {self._t.number(self.values[segment], 1, self.signed)} °C"
            QToolTip.showText(event.globalPosition().toPoint(), text, self)
        else:
            QToolTip.hideText()

    def retranslate(self):
        self.setAccessibleName(self._t("view.body"))
        self.update()


class _Bar(QWidget):
    def __init__(self):
        super().__init__()
        self.table = "temperature"
        self.setFixedWidth(16)
        self.setMinimumHeight(80)

    def paintEvent(self, _):
        colours = theme.TABLES[self.table]
        image = QImage(1, 256, QImage.Format.Format_RGB32)
        for i in range(256):
            image.setPixelColor(0, 255 - i, QColor(*(int(c) for c in colours[i])))
        painter = QPainter(self)
        painter.drawImage(QRectF(self.rect()), image)
        painter.setPen(QColor(theme.LINE_STRONG))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))


class _Ticks(QWidget):
    def __init__(self, scale):
        super().__init__()
        self._scale = scale
        self.setFixedWidth(44)

    def paintEvent(self, _):
        s = self._scale
        painter = QPainter(self)
        painter.setFont(theme.font("small"))
        painter.setPen(QColor(theme.TEXT_MUTED))
        for i in range(5):
            f = i / 4
            value = s.low + (s.high - s.low) * f
            y = (1 - f) * (self.height() - 1)
            painter.drawLine(QPointF(0, y), QPointF(4, y))
            top = min(max(y - 8, 0), self.height() - 16)
            digits = 0 if (s.high - s.low) / 4 == int((s.high - s.low) / 4) else 1
            text = s.t.number(value, digits, sign=s.table == "difference")
            painter.drawText(QRectF(8, top, 36, 16), Qt.AlignmentFlag.AlignVCenter, text)


class ColourScale(QWidget):
    """Colour bar with editable limits. The limits never move by themselves."""

    changed = Signal()

    def __init__(self, t):
        super().__init__()
        self.t = t
        self._limits = {"temperature": theme.TEMPERATURE_RANGE,
                        "difference": (-theme.DIFFERENCE_LIMIT, theme.DIFFERENCE_LIMIT)}
        self.table = "temperature"
        self.setFixedWidth(68)
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(2 * theme.STEP)
        self.top, self.bottom = NumberEdit(t), NumberEdit(t)
        self._bar, self._ticks = _Bar(), _Ticks(self)
        row = QHBoxLayout()
        row.setSpacing(0)
        row.addWidget(self._bar)
        row.addWidget(self._ticks)
        column.addWidget(self.top)
        column.addLayout(row, 1)
        column.addWidget(self.bottom)
        self.top.editingFinished.connect(lambda: self._read(self.top))
        self.bottom.editingFinished.connect(lambda: self._read(self.bottom))
        self.retranslate()

    @property
    def low(self):
        return self._limits[self.table][0]

    @property
    def high(self):
        return self._limits[self.table][1]

    def use(self, table):
        self.table = self._bar.table = table
        self._refresh()

    def _read(self, edited):
        try:
            low, high = self.bottom.value(), self.top.value()
            if low is None or high is None:
                raise ValueError
            if self.table == "difference":  # zero stays in the middle
                high = abs(edited.value())
                low = -high
            if not high > low:
                raise ValueError
        except ValueError:
            self._refresh()  # put the last valid limits back
            return
        if (low, high) != self._limits[self.table]:
            self._limits[self.table] = (low, high)
            self.changed.emit()
        self._refresh()

    def _refresh(self):
        self.top.set_value(self.high)
        self.bottom.set_value(self.low)
        self._bar.update()
        self._ticks.update()

    def retranslate(self):
        for edit, key in ((self.top, "view.scale_max"), (self.bottom, "view.scale_min")):
            edit.setToolTip(self.t(key))
            edit.setAccessibleName(self.t(key))
        self._refresh()


class SectionView(QWidget):
    """Four nested rings with the radii of the model's cylinder."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(120)
        self._radii, self._colours = None, None

    def show_section(self, radii, temperatures, low, high):
        self._radii = [r / radii[-1] for r in radii]
        self._colours = [theme.data_colour(v, low, high) for v in temperatures]
        self.update()

    def paintEvent(self, _):
        if self._radii is None:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        size = min(self.width(), self.height()) / 2 - 2
        centre = QPointF(self.width() / 2, self.height() / 2)
        for i in reversed(range(len(self._radii))):
            painter.setPen(QPen(QColor(theme.SURFACE), 1))
            painter.setBrush(self._colours[i])
            r = math.floor(self._radii[i] * size * 10) / 10
            painter.drawEllipse(centre, r, r)
        painter.setPen(QPen(QColor(theme.LINE_STRONG), 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(centre, size, size)


assert set(load_figure("male")) == set(SEGMENTS)
