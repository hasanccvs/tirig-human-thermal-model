"""Figures and animations written to files. Uses matplotlib only, no UI library."""
import math
import textwrap
import unicodedata

import matplotlib
import numpy as np
from matplotlib import font_manager
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.cm import ScalarMappable
from matplotlib.colorbar import Colorbar
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.figure import Figure
from matplotlib.patches import Circle, PathPatch, Polygon
from matplotlib.path import Path
from matplotlib.ticker import FuncFormatter, MaxNLocator
from PIL import Image

from . import __version__, palette
from .core.parameters import LAYERS, SEGMENTS
from .outlines import CENTRE, INSIDE, load_mark, load_outline
from .run import view_values

DPI = 300
SEQUENCE_LENGTHS = (4, 5, 6)
FRAMES_PER_SECOND = 10
MAX_ANIMATION_SECONDS = 60
_ANIMATION_DPI = 110
_LINE = 0.17  # inches per caption line
_CODES = {"M": [Path.MOVETO], "L": [Path.LINETO], "C": [Path.CURVE4] * 3, "Z": [Path.CLOSEPOLY]}
_MAPS = {
    False: matplotlib.colormaps[palette.SEQUENTIAL],
    True: LinearSegmentedColormap.from_list("difference", palette.DIVERGING),
}


def _style():
    installed = {f.name for f in font_manager.fontManager.ttflist}
    family = [f for f in palette.FONTS if f in installed] + ["DejaVu Sans"]
    return matplotlib.rc_context({
        "font.family": family, "font.size": 8, "text.color": palette.TEXT,
        "axes.edgecolor": palette.LINE_STRONG, "axes.labelcolor": palette.TEXT_MUTED,
        "xtick.color": palette.TEXT_MUTED, "ytick.color": palette.TEXT_MUTED,
        "axes.linewidth": 0.6, "svg.fonttype": "none", "svg.hashsalt": "tirig",
    })


# --- texts -------------------------------------------------------------------

def _moment(t, time):
    return t("figure.moment", minute=t.compact(round(time / 60, 2)))


def _view_name(t, view):
    return t(f"figure.{view.mode}_{view.reference}" if view.signed else f"figure.{view.mode}")


def _conditions(run, t, width):
    """Person, clothing, activity and surroundings, wrapped to ``width`` characters."""
    s, person = run.scenario, run.scenario.person
    lines = [t("figure.person", group=t(f"person.{run.figure}"), age=t.compact(person.age),
               height=t.compact(person.height), weight=t.compact(person.weight),
               fat=t.compact(person.fat))]
    heat = t.number(s.metabolism / s.body.total_area, 0)
    lines.append(f"{t(f'clothing.{s.clothing}')}; {t('figure.activity', value=heat)}")
    lines.append("; ".join(
        t("figure.phase" if p.radiant is None else "figure.phase_radiant", minutes=t.compact(p.minutes),
          air=t.compact(p.air), humidity=t.compact(p.humidity), velocity=t.compact(p.velocity),
          **({} if p.radiant is None else {"radiant": t.compact(p.radiant)}))
        for p in s.surroundings))
    return [part for line in lines for part in textwrap.wrap(line, width)]


def _warnings(run, t, width):
    if not run.warnings:
        return []
    text = t("status.warning", text="; ".join(t(f"warning.{w}") for w in run.warnings))
    return textwrap.wrap(text, width)


class _Sheet:
    """A figure with a caption on top and room for drawings below it (inches)."""

    def __init__(self, run, t, title, width, height):
        characters = int((width - 0.4) * 17)
        conditions, warnings = _conditions(run, t, characters), _warnings(run, t, characters)
        caption = 0.42 + _LINE * (len(conditions) + len(warnings)) + 0.1
        self.width, self.height = width, height + caption + 0.2
        self.figure = Figure(figsize=(self.width, self.height), facecolor=palette.SURFACE)
        self.canvas = FigureCanvasAgg(self.figure)
        self.title = self._text(0.2, 0.28, title, size=10, weight="bold")
        y = 0.28 + _LINE + 0.04
        for line in conditions:
            self._text(0.2, y, line, color=palette.TEXT_MUTED)
            y += _LINE
        for line in warnings:
            self._text(0.2, y, line, color=palette.WARNING, weight="bold")
            y += _LINE
        self._text(width - 0.2, self.height - 0.1, t("figure.made_with", program=t("app.title"),
                                                     version=__version__),
                   color=palette.TEXT_MUTED, size=6, ha="right")

        self._draw_mark()

    def _draw_mark(self):
        """The logo mark in the top right corner."""
        points, ink, (x, y, radius), warm = load_mark()
        side = 0.34
        axes = self.figure.add_axes(((self.width - 0.2 - side) / self.width,
                                     1 - (0.14 + side) / self.height,
                                     side / self.width, side / self.height))
        axes.add_patch(Polygon(points, color=ink, linewidth=0))
        axes.add_patch(Circle((x, y), radius, color=warm, linewidth=0))
        axes.set(xlim=(-20, 638), ylim=(740, -60), aspect="equal", anchor="NE")
        axes.axis("off")

    def _text(self, x, y, text, **style):
        return self.figure.text(x / self.width, 1 - y / self.height, text, **style)

    def axes(self, x, y, width, height):
        """Axes at inches from the left and bottom edges."""
        return self.figure.add_axes((x / self.width, (y + 0.2) / self.height,
                                     width / self.width, height / self.height))


# --- body figure -------------------------------------------------------------

def _path(commands):
    points, codes = [], []
    for command, v in commands:
        points += [(0, 0)] if command == "Z" else list(zip(v[::2], v[1::2]))
        codes += _CODES[command]
    return Path(points, codes)


class _Body:
    """The body figure on its own axes; ``show`` recolours it."""

    def __init__(self, axes, name, view, t):
        self._view, self._t = view, t
        self._norm, self._map = Normalize(view.low, view.high, clip=True), _MAPS[view.signed]
        paths = {s: _path(c) for s, c in load_outline(name).items()}
        extents = np.array([p.get_extents().extents for p in paths.values()])
        left, top = extents[:, :2].min(axis=0)
        right, bottom = extents[:, 2:].max(axis=0)
        axes.set(xlim=(left - 10, right + 85), ylim=(bottom + 6, top - 6), aspect="equal")
        axes.axis("off")
        self._patches, self._labels = {}, {}
        for segment, path in paths.items():
            patch = PathPatch(path, edgecolor=palette.SURFACE, linewidth=0.8)
            axes.add_patch(patch)
            self._patches[segment] = patch
            if not view.show_values:
                continue
            if segment in INSIDE:
                y = path.get_extents().extents[[1, 3]].mean()
                label = axes.text(CENTRE, y, "", ha="center", va="center", weight="bold")
            else:
                edge, y = self._right_edge(path)
                axes.plot([edge + 6, edge + 24], [y, y], color=palette.LINE_STRONG, lw=0.7)
                label = axes.text(edge + 30, y, "", ha="left", va="center", weight="bold")
            self._labels[segment] = label

    @property
    def artists(self):
        return [*self._patches.values(), *self._labels.values()]

    @staticmethod
    def _right_edge(path):
        """Outer edge of the right-hand limb at the middle of its height."""
        outline = path.interpolated(1).to_polygons(closed_only=False)
        limb = max(outline, key=lambda polygon: polygon[:, 0].max())
        y = (limb[:, 1].min() + limb[:, 1].max()) / 2
        x0, y0 = limb[:-1].T
        x1, y1 = limb[1:].T
        crossing = (y0 - y) * (y1 - y) <= 0
        crossing &= y0 != y1
        x = x0[crossing] + (y - y0[crossing]) / (y1 - y0)[crossing] * (x1 - x0)[crossing]
        return x.max(), y

    def show(self, values):
        for segment, value in values.items():
            colour = self._map(self._norm(value))
            self._patches[segment].set_facecolor(colour)
            if segment in self._labels:
                self._labels[segment].set_text(self._t.number(value, 1, sign=self._view.signed))
                if segment in INSIDE:
                    white = palette.prefers_white_text(*colour[:3])
                    self._labels[segment].set_color(palette.SURFACE if white else palette.TEXT)


def _scale(axes, view, t):
    bar = Colorbar(axes, ScalarMappable(Normalize(view.low, view.high), _MAPS[view.signed]))
    bar.set_ticks(np.linspace(view.low, view.high, 5))
    digits = 0 if (view.high - view.low) % 4 == 0 and float(view.low).is_integer() else 1
    bar.ax.yaxis.set_major_formatter(
        FuncFormatter(lambda v, _: t.number(v, digits, sign=view.signed)))
    bar.set_label(t("figure.scale_difference" if view.signed else "figure.scale"))
    bar.outline.set_linewidth(0.5)
    bar.ax.tick_params(width=0.6, length=2.5)


def _body_sheet(run, view, t):
    sheet = _Sheet(run, t, "", 4.6, 5.2)
    body = _Body(sheet.axes(0.2, 0.1, 3.3, 5.0), run.figure, view, t)
    _scale(sheet.axes(3.7, 0.6, 0.14, 4.0), view, t)
    return sheet, body


def _show_moment(sheet, body, run, time, view, t):
    sheet.title.set_text(f"{_view_name(t, view)}, {_moment(t, time)}")
    body.show(view_values(run, time, view.mode, view.reference))


def body_image(path, run, time, view, t):
    """One moment, as PNG or SVG by the file extension."""
    with _style():
        sheet, body = _body_sheet(run, view, t)
        _show_moment(sheet, body, run, time, view, t)
        sheet.figure.savefig(path, dpi=DPI)


def sequence(path, run, times, view, t):
    """Four to six moments side by side on one scale."""
    if len(times) not in SEQUENCE_LENGTHS:
        raise ValueError("a sequence has four to six moments")
    each, height = 1.55, 2.9
    with _style():
        sheet = _Sheet(run, t, _view_name(t, view), 0.3 + each * len(times) + 0.95, height + 0.25)
        for i, time in enumerate(times):
            axes = sheet.axes(0.15 + i * each, 0.05, each, height)
            _Body(axes, run.figure, view, t).show(view_values(run, time, view.mode, view.reference))
            axes.set_title(_moment(t, time), fontsize=8, pad=3)
        _scale(sheet.axes(0.3 + each * len(times), 0.35, 0.12, height - 0.6), view, t)
        sheet.figure.savefig(path, dpi=DPI)


def animation_seconds(start, end, minutes_per_second):
    return (end - start) / 60 / minutes_per_second


def _gif_palette(view):
    """One palette for every frame: the colour scale plus the inks blended with white."""
    def ramp(colour, steps):
        ink = np.array(to_rgb(colour))
        return ink + np.linspace(0, 1, steps)[:, None] * (1 - ink)

    _, ink, _, warm = load_mark()
    entries = np.concatenate([_MAPS[view.signed](np.linspace(0, 1, 188))[:, :3],
                              ramp(palette.TEXT, 24), ramp(palette.TEXT_MUTED, 16),
                              ramp(palette.WARNING, 12), ramp(ink, 8), ramp(warm, 8)])
    image = Image.new("P", (1, 1))
    image.putpalette(np.round(entries * 255).astype(np.uint8).tobytes())
    return image


def animation(path, run, view, t, start, end, minutes_per_second):
    """GIF from ``start`` to ``end`` (s) at the given number of minutes per second."""
    seconds = animation_seconds(start, end, minutes_per_second)
    if not 0 < seconds <= MAX_ANIMATION_SECONDS:
        raise ValueError("animation length is out of range")
    times = np.linspace(start, end, max(2, math.ceil(round(seconds * FRAMES_PER_SECOND, 6)) + 1))
    with _style():
        sheet, body = _body_sheet(run, view, t)
        sheet.figure.set_dpi(_ANIMATION_DPI)
        # Draw what never changes once, then only the moving parts on top of it.
        moving = [*body.artists, sheet.title]
        for artist in moving:
            artist.set_animated(True)
        sheet.canvas.draw()
        still = sheet.canvas.copy_from_bbox(sheet.figure.bbox)
        colours, frames = _gif_palette(view), []
        for time in times:
            _show_moment(sheet, body, run, time, view, t)
            # Whole minutes keep the title steady; the colours use the exact time.
            sheet.title.set_text(f"{_view_name(t, view)}, {_moment(t, round(time / 60) * 60)}")
            sheet.canvas.restore_region(still)
            for artist in moving:
                sheet.figure.draw_artist(artist)
            image = Image.fromarray(np.asarray(sheet.canvas.buffer_rgba())[..., :3].copy())
            frames.append(image.quantize(palette=colours, dither=Image.Dither.NONE))
    frames[0].save(path, save_all=True, append_images=frames[1:], loop=0,
                   duration=1000 // FRAMES_PER_SECOND, optimize=False)


# --- chart -------------------------------------------------------------------

def chart(path, run, segment, t):
    """Temperatures of one region's layers over the whole run."""
    with _style():
        sheet = _Sheet(run, t, t(f"axis.segment.{segment}"), 6.4, 3.4)
        axes = sheet.axes(0.65, 0.5, 5.55, 2.65)
        index, minutes = SEGMENTS.index(segment), run.result.time / 60
        for layer, (name, colour) in enumerate(zip(LAYERS, palette.LAYER_COLOURS)):
            axes.plot(minutes, run.result.tissue[:, index, layer], color=colour, lw=1.6,
                      label=t(f"axis.layer.{name}"))
        axes.set(xlim=(0, minutes[-1]), xlabel=t("result.chart_time"),
                 ylabel=t("result.chart_temperature"))
        axes.spines[["top", "right"]].set_visible(False)
        axes.grid(axis="y", color=palette.LINE, lw=0.5)
        axes.set_axisbelow(True)
        for axis in (axes.xaxis, axes.yaxis):
            axis.set_major_locator(MaxNLocator(8, steps=[1, 2, 5, 10]))
            axis.set_major_formatter(FuncFormatter(lambda v, _: t.compact(round(v, 6))))
        axes.legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=4, frameon=False,
                    borderaxespad=0, handlelength=1.4, labelcolor=palette.TEXT)
        sheet.figure.savefig(path, dpi=DPI)


# --- names -------------------------------------------------------------------

def _plain(text):
    """Lower-case ASCII, safe in any file system."""
    text = text.replace("ı", "i").replace("İ", "i")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return "-".join(text.split())


def file_name(kind, run, t, time, extension):
    """Suggested name, e.g. body_child_30min.png."""
    parts = [t(f"file.{kind}"), t(f"person.{run.figure}")]
    if kind == "body":
        parts.append(f"{round(time / 60)}{t('file.minute')}")
    return "_".join(_plain(p) for p in parts) + f".{extension}"
