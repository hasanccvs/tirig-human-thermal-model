"""Record the program in use for the READMEs, without showing a window.

Run from the project root: .venv/Scripts/python tools/readme_gifs.py tr
(and once more with en). The cursor is drawn; every value is a real result.
"""
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

from tirig import ui  # noqa: F401  (loads Qt safely)
from tirig.core.body import Person, Sex
from tirig.core.scenario import Scenario, Surroundings
from tirig.i18n.translator import Translator
from tirig.run import Run
from tirig.ui import theme
from tirig.ui.main_window import MainWindow
from tirig.ui.windows.coefficients import CoefficientsWindow
from tirig.ui.windows.compare import CompareWindow

from PySide6.QtCore import QPointF, Qt  # isort: skip
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPolygonF  # isort: skip
from PySide6.QtWidgets import QApplication  # isort: skip

MEDIA = Path(__file__).resolve().parents[1] / "docs" / "media"
WIDTH = 960
ARROW = [(0, 0), (0, 17), (4, 13.5), (7, 20), (10, 18.7), (7.2, 12.5), (12.5, 12.5)]


def interface_palette():
    """Both data scales plus the interface colours blended with white."""
    def ramp(colour, steps):
        ink = np.array(QColor(colour).getRgb()[:3])
        return ink + np.linspace(0, 1, steps)[:, None] * (255 - ink)

    entries = np.concatenate([
        theme.TABLES["temperature"][np.linspace(0, 255, 120).astype(int)],
        theme.TABLES["difference"][np.linspace(0, 255, 48).astype(int)],
        ramp(theme.TEXT, 32), ramp(theme.TEXT_MUTED, 16), ramp(theme.ACCENT, 24), ramp("#D84E2A", 8),
        [QColor(c).getRgb()[:3] for c in (theme.BACKGROUND, theme.LINE, theme.LINE_STRONG,
                                          theme.ACCENT_SOFT, theme.NO_DATA, *theme.LAYER_COLOURS[1:])]])
    image = Image.new("P", (1, 1))
    image.putpalette(np.round(entries).astype(np.uint8).tobytes())
    return image


class Recorder:
    """Collects frames of one window with a drawn cursor."""

    def __init__(self, app, window):
        self.app, self.window, self.frames, self.times = app, window, [], []
        window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        window.show()
        self.cursor = QPointF(window.width() * 0.55, window.height() * 0.6)
        self.settle()

    def settle(self):
        for _ in range(8):
            self.app.processEvents()

    def shot(self, milliseconds, pressed=False):
        self.settle()
        picture = self.window.grab()
        painter = QPainter(picture)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(self.cursor)
        if pressed:
            painter.setPen(QPen(QColor(theme.ACCENT), 3))
            painter.drawEllipse(QPointF(0, 0), 14, 14)
        painter.setPen(QPen(QColor(theme.SURFACE), 1.5))
        painter.setBrush(QColor(theme.TEXT))
        painter.drawPolygon(QPolygonF([QPointF(x * 1.3, y * 1.3) for x, y in ARROW]))
        painter.end()
        image = picture.toImage().convertToFormat(QImage.Format.Format_RGB888)
        data = np.frombuffer(image.constBits(), np.uint8).reshape(image.height(), image.bytesPerLine())
        full = Image.fromarray(data[:, :image.width() * 3].reshape(image.height(), image.width(), 3).copy())
        height = round(full.height * WIDTH / full.width)
        self.frames.append(full.resize((WIDTH, height), Image.Resampling.LANCZOS))
        self.times.append(milliseconds)

    def go(self, widget, point=None):
        """Move the cursor to a widget and press."""
        inside = point or QPointF(widget.rect().center())
        target = QPointF(widget.mapTo(self.window, inside.toPoint()))
        start = self.cursor
        for step in (0.35, 0.7, 0.92, 1.0):
            self.cursor = start + (target - start) * step
            self.shot(60)
        self.shot(200, pressed=True)

    def type(self, edit, text):
        for i in range(1, len(text) + 1):
            edit.setText(text[:i])
            edit.textEdited.emit(edit.text())
            self.shot(130)

    def save(self, name):
        colours = interface_palette()
        frames = [f.quantize(palette=colours, dither=Image.Dither.NONE) for f in self.frames]
        path = MEDIA / f"{name}.gif"
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=self.times, loop=0,
                       optimize=False)
        print(f"{path.name}: {len(frames)} frames, {sum(self.times) / 1000:.0f} s, "
              f"{path.stat().st_size // 1024} KB")


def play(recorder, timeline, frames, milliseconds=90):
    for i in range(frames + 1):
        timeline.set_time(timeline.slider.maximum() * i / frames)
        recorder.shot(milliseconds)


def first_run(app, t):
    """Describe a cold room, calculate, play the result, look at one region."""
    window = MainWindow(t)
    window.resize(1280, 720)
    r = Recorder(app, window)
    r.shot(900)
    r.go(window.inputs.phases.add)
    window.inputs.phases.add.click()
    r.shot(350)
    air, speed = (window.inputs.phases.rows[1][0][i] for i in (1, 4))
    r.go(air)
    r.type(air, "17")
    r.go(speed)
    r.type(speed, t.compact(0.3))
    r.go(window.inputs.run)
    window.calculate()
    while window.worker is not None:
        app.processEvents()
        time.sleep(0.002)
    r.shot(900)
    r.go(window.timeline.play)
    play(r, window.timeline, 30)
    r.shot(700)
    r.go(window.body, window.body.centre_of("feet"))
    window.select("feet")
    r.shot(1300)
    r.go(window.bar._mode._buttons["difference"])
    window.bar.choose("difference")
    r.shot(2200)
    r.save(f"first_run_{t.language}")
    window.close()


def comparison(app, t):
    """A man and a boy in the same hot room."""
    rooms = (Surroundings(60, 29, 40, 0.1), Surroundings(60, 40, 40, 0.1))
    runs = []
    for number, person in enumerate((Person(Sex.MALE, 25, 172, 74.4, 15),
                                     Person(Sex.MALE, 10, 138, 32, 15)), start=1):
        scenario = Scenario(person, "nude", rooms, 58.0, "rest")
        runs.append(Run(number, scenario, scenario.run(), ()))
    window = CompareWindow(t, runs)
    window.resize(1080, 640)
    r = Recorder(app, window)
    r.shot(800)
    r.go(window.timeline.play)
    play(r, window.timeline, 36)
    r.shot(900)
    r.go(window.bar._mode._buttons["core"])
    window.bar.choose("core")
    r.shot(2200)
    r.save(f"compare_{t.language}")
    window.close()


def sources(app, t):
    """Search the coefficients and read where they come from."""
    window = CoefficientsWindow(t)
    window.resize(1080, 460)
    r = Recorder(app, window)
    r.shot(900)
    r.go(window.search)
    r.type(window.search, {"tr": "giysi yalıtım", "en": "clothing insul"}[t.language])
    r.shot(1600)
    window.search.clear()
    r.shot(300)
    r.type(window.search, {"tr": "varsayım", "en": "assumed"}[t.language])
    r.shot(2400)
    r.save(f"sources_{t.language}")
    window.close()


if __name__ == "__main__":
    application = QApplication([])
    theme.apply(application)
    for record in (first_run, comparison, sources):
        record(application, Translator(sys.argv[1]))
