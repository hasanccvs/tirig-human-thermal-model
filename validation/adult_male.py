"""Print Tests 2-4 of docs/MODEL.md against Stolwijk's tables and the reference.

Run from the project root: .venv/Scripts/python validation/adult_male.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

import numpy as np  # noqa: E402
import test_validation_adult as cases  # noqa: E402

from tirig.core.body import standard_male  # noqa: E402
from tirig.core.environment import Environment  # noqa: E402
from tirig.core.solver import simulate, steady_state  # noqa: E402


def row(name, run, minute, core, core_ref, skin, skin_ref):
    c, s = cases.trunk_core(run, minute), cases.mean_skin(run, minute)
    print(f"{name:<9}{minute:>5} | {c:6.2f} {core:6.2f} {c - core:+6.2f} {c - core_ref:+7.3f}"
          f" | {s:6.2f} {skin:6.2f} {s - skin:+6.2f} {s - skin_ref:+7.3f}")


body = standard_male()
state = steady_state(body, Environment(29.45, 30.0, 0.1), control=False)
print(f"Set points, largest difference: {np.abs(state.tissue - body.set_point).max():.3f} °C\n")
print("                 trunk core                    mean skin")
print("run        min |  model  table  diff  vs ref |  model  table  diff  vs ref")

phases = [cases.rest(30, 30)]
for m in (124.3, 223.5, 370.2):
    phases += [cases.exercise(30, 30, m), cases.rest(30, 30)]
run = simulate(body, phases)
hot = simulate(body, [cases.rest(30, 30), cases.rest(120, 48)])
cold = simulate(body, [cases.rest(60, 43), cases.rest(120, 17)])
for case in cases.EXERCISE:
    row("exercise", run, *case)
row("hot", hot, 150, 37.56, 37.42, 36.82, 36.70)
row("cold", cold, 180, 36.54, 36.37, 28.78, 28.33)
print("\nEnergy balance error, % of production: "
      + ", ".join(f"{100 * r.energy_balance_error:.4f}" for r in (run, hot, cold)))
