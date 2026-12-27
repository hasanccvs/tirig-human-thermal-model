"""The body figures in assets/, as plain drawing commands."""
import re
import xml.etree.ElementTree as ET
from functools import cache
from importlib.resources import files

LOGO = files("tirig").joinpath("assets", "logo")
CENTRE = 260  # x of the midline in every figure
INSIDE = ("head", "trunk")  # wide enough to carry their own value


@cache
def load_outline(name):
    """Segment name -> list of (command, numbers).

    Reads the M, L, C, Z subset (absolute) that tools/draw_bodies.py writes.
    """
    root = ET.fromstring(files("tirig").joinpath("assets", f"{name}.svg").read_bytes())
    return {e.get("id"): [(command, [float(n) for n in numbers.split()])
                          for command, numbers in re.findall(r"([MLCZ])([^MLCZ]*)", e.get("d"))]
            for e in root}


@cache
def load_mark():
    """The logo mark: polygon points with colour, and (x, y, radius) with colour."""
    group = ET.fromstring(LOGO.joinpath("tirig-mark.svg").read_bytes())
    path = next(e for e in group.iter() if e.tag.endswith("path"))
    dot = next(e for e in group.iter() if e.tag.endswith("circle"))
    points = []
    for command, numbers in re.findall(r"([MLV])([^MLVZ]*)", path.get("d")):
        v = [float(n) for n in numbers.split()]
        points.append((points[-1][0], v[0]) if command == "V" else tuple(v))
    circle = tuple(float(dot.get(k)) for k in ("cx", "cy", "r"))
    return points, path.get("fill"), circle, dot.get("fill")
