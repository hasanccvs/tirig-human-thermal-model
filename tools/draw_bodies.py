"""Draw the three body figures in assets/. Original artwork, defined below.

Each figure lists the right half of its outline as points (x from the midline,
y down). Lists inside a shape are smooth curves that meet at corners.
Run from the project root: .venv/Scripts/python tools/draw_bodies.py
"""
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "src" / "tirig" / "assets"
CENTRE, HEIGHT = 260, 1040

MALE = {
    "head": [[(0, 20), (27, 25), (47, 44), (56, 76), (54, 104), (45, 130), (29, 152)],
             [(29, 152), (30, 172), (40, 186)], [(40, 186), (0, 194)]],
    "trunk": [[(0, 194), (40, 186)], [(40, 186), (72, 200), (104, 212)],
              [(104, 212), (100, 250), (96, 290)],
              [(96, 290), (90, 350), (83, 410), (84, 460), (92, 520)],
              [(92, 520), (50, 540), (0, 556)]],
    "arms": [[(104, 212), (130, 224), (143, 256), (148, 310), (156, 370), (170, 430), (184, 505)],
             [(184, 505), (158, 512)],
             [(158, 512), (140, 450), (126, 395), (114, 340), (96, 290)],
             [(96, 290), (100, 250), (104, 212)]],
    "hands": [[(184, 505), (198, 530), (204, 565), (198, 600), (186, 616)],
              [(186, 616), (172, 604), (164, 570), (158, 512)], [(158, 512), (184, 505)]],
    "legs": [[(92, 520), (98, 580), (94, 660), (80, 735), (82, 800), (76, 870), (60, 966)],
             [(60, 966), (30, 966)],
             [(30, 966), (24, 880), (22, 800), (24, 735), (16, 640), (0, 556)],
             [(0, 556), (50, 540), (92, 520)]],
    "feet": [[(60, 966), (66, 990), (80, 1010), (78, 1022)], [(78, 1022), (54, 1026), (28, 1022)],
             [(28, 1022), (26, 1000), (30, 966)], [(30, 966), (60, 966)]],
}

FEMALE = {
    "head": [[(0, 20), (26, 25), (45, 43), (53, 74), (51, 102), (41, 130), (22, 152)],
             [(22, 152), (23, 174), (32, 190)], [(32, 190), (0, 198)]],
    "trunk": [[(0, 198), (32, 190)], [(32, 190), (60, 204), (86, 216)],
              [(86, 216), (84, 252), (82, 286)],
              [(82, 286), (80, 330), (66, 395), (74, 450), (98, 520)],
              [(98, 520), (52, 544), (0, 562)]],
    "arms": [[(86, 216), (108, 226), (119, 256), (124, 310), (134, 370), (150, 430), (165, 503)],
             [(165, 503), (143, 509)],
             [(143, 509), (125, 450), (111, 395), (100, 340), (82, 286)],
             [(82, 286), (84, 252), (86, 216)]],
    "hands": [[(165, 503), (178, 528), (183, 560), (178, 594), (168, 610)],
              [(168, 610), (155, 598), (148, 564), (143, 509)], [(143, 509), (165, 503)]],
    "legs": [[(98, 520), (106, 578), (98, 660), (78, 738), (80, 800), (72, 870), (54, 966)],
             [(54, 966), (28, 966)],
             [(28, 966), (22, 880), (18, 800), (20, 738), (10, 640), (0, 562)],
             [(0, 562), (52, 544), (98, 520)]],
    "feet": [[(54, 966), (59, 990), (71, 1010), (69, 1022)], [(69, 1022), (48, 1026), (26, 1022)],
             [(26, 1022), (24, 1000), (28, 966)], [(28, 966), (54, 966)]],
}

# About ten years old: head one sixth of the height, shorter legs, narrow trunk.
# Drawn at 80 % of the adult height, standing on the same ground line.
CHILD = {
    "head": [[(0, 222), (28, 227), (48, 246), (57, 278), (55, 307), (44, 336), (21, 358)],
             [(21, 358), (22, 374), (30, 386)], [(30, 386), (0, 393)]],
    "trunk": [[(0, 393), (30, 386)], [(30, 386), (54, 397), (76, 407)],
              [(76, 407), (74, 435), (71, 463)],
              [(71, 463), (68, 510), (65, 555), (67, 600), (73, 650)],
              [(73, 650), (38, 666), (0, 680)]],
    "arms": [[(76, 407), (96, 416), (106, 442), (110, 485), (118, 535), (129, 580), (140, 634)],
             [(140, 634), (119, 639)],
             [(119, 639), (105, 595), (94, 550), (85, 505), (71, 463)],
             [(71, 463), (74, 435), (76, 407)]],
    "hands": [[(140, 634), (151, 654), (155, 680), (151, 706), (142, 719)],
              [(142, 719), (131, 709), (125, 682), (119, 639)], [(119, 639), (140, 634)]],
    "legs": [[(73, 650), (77, 696), (73, 755), (62, 812), (64, 860), (60, 910), (49, 976)],
             [(49, 976), (25, 976)],
             [(25, 976), (19, 912), (17, 860), (19, 812), (11, 745), (0, 680)],
             [(0, 680), (38, 666), (73, 650)]],
    "feet": [[(49, 976), (54, 996), (66, 1012), (64, 1022)], [(64, 1022), (45, 1026), (23, 1022)],
             [(23, 1022), (21, 1002), (25, 976)], [(25, 976), (49, 976)]],
}


def curve(points):
    """Catmull-Rom spline through the points as cubic Bezier segments."""
    if len(points) == 2:
        return f"L{points[1][0]:.1f} {points[1][1]:.1f}"
    padded = [points[0], *points, points[-1]]
    parts = []
    for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):
        parts.append("C" + " ".join(f"{v:.1f}" for v in (
            b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6,
            c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])))
    return " ".join(parts)


def path(sections, mirror):
    side = -1 if mirror else 1
    placed = [[(CENTRE + side * x, y) for x, y in s] for s in sections]
    x, y = placed[0][0]
    return f"M{x:.1f} {y:.1f} " + " ".join(curve(s) for s in placed) + " Z"


def closed(sections):
    """Join the right half and its mirror image into one outline."""
    right = [[(CENTRE + x, y) for x, y in s] for s in sections]
    left = [[(CENTRE - x, y) for x, y in reversed(s)] for s in reversed(sections)]
    x, y = right[0][0]
    return f"M{x:.1f} {y:.1f} " + " ".join(curve(s) for s in right + left) + " Z"


for name, figure in (("male", MALE), ("female", FEMALE), ("child", CHILD)):
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * CENTRE} {HEIGHT}">']
    for segment, sections in figure.items():
        if segment in ("head", "trunk"):
            d = closed(sections)
        else:
            d = path(sections, True) + " " + path(sections, False)
        lines.append(f'  <path id="{segment}" fill="#C9CED3" stroke="#FFFFFF" '
                     f'stroke-width="3" stroke-linejoin="round" d="{d}"/>')
    (ASSETS / f"{name}.svg").write_text("\n".join(lines + ["</svg>", ""]), encoding="utf-8")
