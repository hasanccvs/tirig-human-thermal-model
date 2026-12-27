"""Show how each ensemble changes the standard man after three hours at rest.

Run from the project root: .venv/Scripts/python validation/clothing.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tirig.core.body import standard_male  # noqa: E402
from tirig.core.environment import ENSEMBLES, Environment, ensemble  # noqa: E402
from tirig.core.solver import Phase, simulate  # noqa: E402

AIR = (15, 20, 25, 29, 35, 40, 45)
HOURS = 3 * 3600.0

for title, value in (("Mean skin", lambda s: s.mean_skin),
                     ("Trunk core", lambda s: s.tissue[1, 0])):
    print(f"{title} after 3 h, °C (40 % humidity, 0.1 m/s)")
    print("air °C  " + "".join(f"{a:>8}" for a in AIR))
    for code in ENSEMBLES:
        states = [simulate(standard_male(), [Phase(HOURS, Environment(a, 40.0, 0.1))],
                           clothing=ensemble(code)).at(HOURS) for a in AIR]
        print(f"{code:<8}" + "".join(f"{value(s):8.2f}" for s in states))
    print()
