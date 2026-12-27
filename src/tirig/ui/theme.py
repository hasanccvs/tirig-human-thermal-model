"""Every colour, size and font of the interface."""
from importlib.resources import files

import numpy as np
import pyqtgraph as pg
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette

from ..palette import (DIFFERENCE_LIMIT, DIVERGING, FONTS, LAYER_COLOURS, LINE, LINE_STRONG,  # noqa: F401
                       SEQUENTIAL, SURFACE, TEMPERATURE_RANGE, TEXT, TEXT_MUTED, WARNING,
                       prefers_white_text)

BACKGROUND = "#F4F5F6"
ACCENT = "#1F4E5F"
ACCENT_HOVER = "#2A6579"
ACCENT_PRESSED = "#173C49"
ACCENT_SOFT = "#E6EEF1"
SUCCESS, ERROR = "#2E7D4F", "#B3261E"
NO_DATA = "#C9CED3"

RADIUS = 4
STEP = 4  # every gap is a multiple of this
SIDE_PANEL = 300

FONT_PX = {"small": 12, "normal": 13, "subtitle": 15, "title": 18}

def _diverging_table():
    stops = [s for s, _ in DIVERGING]
    channels = np.array([QColor(c).getRgb()[:3] for _, c in DIVERGING])
    x = np.linspace(0, 1, 256)
    return np.stack([np.interp(x, stops, channels[:, i]) for i in range(3)], axis=1).astype(int)


TABLES = {
    "temperature": pg.colormap.get(SEQUENTIAL).getLookupTable(nPts=256, alpha=False).astype(int),
    "difference": _diverging_table(),
}


def data_colour(value, low, high, table="temperature"):
    """Colour of a data value; values outside the scale take the end colour."""
    position = np.clip((value - low) / (high - low), 0, 1)
    return QColor(*(int(c) for c in TABLES[table][int(round(position * 255))]))


def readable_on(colour):
    """Text colour with enough contrast on a data colour."""
    white = prefers_white_text(colour.redF(), colour.greenF(), colour.blueF())
    return QColor(SURFACE if white else TEXT)


def font(size="normal", bold=False):
    family = FONTS[0] if FONTS[0] in QFontDatabase.families() else FONTS[1]
    result = QFont(family)
    result.setPixelSize(FONT_PX[size])
    if bold:
        result.setWeight(QFont.Weight.DemiBold)
    result.setFeature(QFont.Tag("tnum"), 1)  # digits keep their width while time runs
    return result


_CHECK = str(files("tirig").joinpath("assets", "check.svg")).replace("\\", "/")

STYLE = f"""
QMainWindow, QDialog {{ background: {BACKGROUND}; }}
QWidget#surface, QScrollArea, QWidget#scrolled {{ background: {SURFACE}; border: none; }}
QWidget#header {{ background: {SURFACE}; border-bottom: 1px solid {LINE}; }}
QWidget#status {{ background: {BACKGROUND}; border-top: 1px solid {LINE}; }}
QWidget#left {{ background: {SURFACE}; border-right: 1px solid {LINE}; }}
QWidget#right {{ background: {SURFACE}; border-left: 1px solid {LINE}; }}
QFrame#line {{ background: {LINE}; border: none; max-height: 1px; min-height: 1px; }}
QLabel {{ color: {TEXT}; background: transparent; }}
QLabel[role="muted"] {{ color: {TEXT_MUTED}; }}
QLabel[role="error"] {{ color: {ERROR}; }}
QLabel[role="warning"] {{ color: {WARNING}; }}
QMenuBar {{ background: transparent; color: {TEXT}; }}
QMenuBar::item {{ padding: 4px 10px; background: transparent; border-radius: {RADIUS}px; }}
QMenuBar::item:selected {{ background: {ACCENT_SOFT}; }}
QMenu {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {LINE}; padding: 4px; }}
QMenu::item {{ padding: 5px 24px 5px 12px; border-radius: {RADIUS}px; }}
QMenu::item:selected {{ background: {ACCENT_SOFT}; color: {TEXT}; }}
QMenu::item:disabled {{ color: {LINE_STRONG}; }}
QLineEdit {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {LINE_STRONG};
             border-radius: {RADIUS}px; padding: 4px 6px; selection-background-color: {ACCENT}; }}
QLineEdit:hover {{ border-color: {TEXT_MUTED}; }}
QLineEdit:focus {{ border-color: {ACCENT}; }}
QLineEdit[invalid="true"] {{ border-color: {ERROR}; }}
QPushButton {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {LINE_STRONG};
               border-radius: {RADIUS}px; padding: 5px 12px; }}
QPushButton:hover {{ border-color: {TEXT_MUTED}; background: {BACKGROUND}; }}
QPushButton:pressed {{ background: {LINE}; }}
QPushButton:focus {{ border-color: {ACCENT}; }}
QPushButton:disabled {{ color: {LINE_STRONG}; border-color: {LINE}; }}
QPushButton[kind="primary"] {{ background: {ACCENT}; color: {SURFACE}; border-color: {ACCENT}; padding: 8px 12px; }}
QPushButton[kind="primary"]:hover {{ background: {ACCENT_HOVER}; }}
QPushButton[kind="primary"]:pressed {{ background: {ACCENT_PRESSED}; }}
QPushButton[kind="primary"]:focus {{ border-color: {TEXT}; }}
QPushButton[kind="primary"]:disabled {{ background: {LINE_STRONG}; border-color: {LINE_STRONG}; color: {SURFACE}; }}
QPushButton[kind="link"] {{ background: transparent; border: none; color: {ACCENT}; padding: 4px 0; text-align: left; }}
QPushButton[kind="link"]:hover {{ text-decoration: underline; }}
QPushButton[kind="link"]:focus {{ text-decoration: underline; }}
QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid {TEXT_MUTED}; border-radius: 3px; background: {SURFACE}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border-color: {ACCENT}; image: url("{_CHECK}"); }}
QCheckBox::indicator:focus {{ border-color: {TEXT}; }}
QPushButton[kind="segment"] {{ padding: 4px 10px; }}
QPushButton[kind="segment"]:checked {{ background: {ACCENT_SOFT}; border-color: {ACCENT}; color: {ACCENT}; }}
QTableView {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {LINE}; gridline-color: {LINE};
              selection-background-color: {ACCENT_SOFT}; selection-color: {TEXT}; }}
QHeaderView::section {{ background: {BACKGROUND}; color: {TEXT_MUTED}; border: none;
                        border-bottom: 1px solid {LINE}; padding: 6px 8px; }}
QToolTip {{ background: {SURFACE}; color: {TEXT}; border: 1px solid {LINE_STRONG}; padding: 4px; }}
"""


def apply(app):
    app.setStyle("Fusion")
    palette = QPalette()
    for role, colour in (
            (QPalette.ColorRole.Window, BACKGROUND), (QPalette.ColorRole.Base, SURFACE),
            (QPalette.ColorRole.Button, SURFACE), (QPalette.ColorRole.Text, TEXT),
            (QPalette.ColorRole.WindowText, TEXT), (QPalette.ColorRole.ButtonText, TEXT),
            (QPalette.ColorRole.Highlight, ACCENT), (QPalette.ColorRole.HighlightedText, SURFACE),
            (QPalette.ColorRole.PlaceholderText, TEXT_MUTED), (QPalette.ColorRole.Accent, ACCENT)):
        palette.setColor(role, QColor(colour))
    app.setPalette(palette)
    app.setFont(font())
    app.setStyleSheet(STYLE)
    pg.setConfigOptions(antialias=True, background=SURFACE, foreground=TEXT_MUTED)
