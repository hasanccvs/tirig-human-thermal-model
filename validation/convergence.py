"""Does the solver tolerance matter? Results from 1e-4 to 1e-9.

The solver (LSODA) chooses its own steps from a tolerance, so there is no fixed
step to refine. Instead the relative and the absolute tolerance are changed
together and every result is compared with the one at 1e-9. The default of the
program stays 1e-6.

    .venv/Scripts/python validation/convergence.py
Writes validation/results/convergence.csv.
"""
import csv
import time
from typing import NamedTuple

import numpy as np
from child_experiments import EXERCISE, ROOT, cold_run, exercise_run, heat_run

from tirig.core import solver
from tirig.core.parameters import CORE, SEGMENTS

TARGET = ROOT / "validation" / "results" / "convergence.csv"
TOLERANCES = (1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9)
REFERENCE = TOLERANCES[-1]
PERSON, WATTS, *_ = EXERCISE["man, per kg"]
CASES = {
    "heat, man": lambda: heat_run("man"),
    "cold, boy": lambda: cold_run("boy"),
    "exercise, man": lambda: exercise_run(PERSON, WATTS, 2.5),
}


class Row(NamedTuple):
    case: str
    tolerance: float
    any_node: float    # °C, largest difference from the reference, all nodes and minutes
    trunk_core: float  # °C
    mean_skin: float   # °C
    energy_error: float  # share of the heat produced
    seconds: float


def solve(case, tolerance):
    """One run with another tolerance; the default is restored afterwards."""
    default = solver.RTOL, solver.ATOL
    solver.RTOL = solver.ATOL = tolerance
    try:
        started = time.perf_counter()
        result = CASES[case]()
        return result, time.perf_counter() - started
    finally:
        solver.RTOL, solver.ATOL = default


def differences(result, reference):
    """Largest differences over the run: any node, trunk core, mean skin; °C."""
    def largest(a, b):
        return float(np.abs(a - b).max())

    def skin(r):
        return np.array([r.at(t).mean_skin for t in r.time])

    trunk = SEGMENTS.index("trunk")
    return (max(largest(result.tissue, reference.tissue), largest(result.blood, reference.blood)),
            largest(result.tissue[:, trunk, CORE], reference.tissue[:, trunk, CORE]),
            largest(skin(result), skin(reference)))


def study(case, tolerances=TOLERANCES):
    reference, _ = solve(case, REFERENCE)
    rows = []
    for tolerance in tolerances:
        result, seconds = solve(case, tolerance)
        rows.append(Row(case, tolerance, *differences(result, reference),
                        result.energy_balance_error, seconds))
    return rows


def main():
    rows = [row for case in CASES for row in study(case)]
    with open(TARGET, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("case", "tolerance", "max_difference_any_node_C",
                         "max_difference_trunk_core_C", "max_difference_mean_skin_C"))
        for r in rows:
            writer.writerow((r.case, f"{r.tolerance:.0e}", *(f"{v:.2e}" for v in r[2:5])))
    print(f"Largest difference from the run at {REFERENCE:.0e}, °C. Default: {solver.RTOL:.0e}\n")
    print(f"{'case':<15}{'tolerance':>10}{'any node':>12}{'trunk core':>12}{'mean skin':>12}"
          f"{'energy':>12}{'s':>7}")
    for r in rows:
        print(f"{r.case:<15}{r.tolerance:>10.0e}{r.any_node:>12.1e}{r.trunk_core:>12.1e}"
              f"{r.mean_skin:>12.1e}{r.energy_error:>12.1e}{r.seconds:>7.2f}")


if __name__ == "__main__":
    main()
