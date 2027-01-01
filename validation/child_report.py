"""Tables for Tests 9-11: tuning scan (Test 9), cold (Test 10), exercise (Test 11).

Tests 9 and 10 guided the resting heat distribution, so only Test 11 is validation.

Run from the project root: .venv/Scripts/python validation/child_report.py
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from child_experiments import (COLD, EXERCISE, HEAT, HEAT_MINUTES, MIN, cold_run,
                               exercise_run, heat_run)

from tirig.core.body import Controls
from tirig.core.environment import Clothing, ensemble
from tirig.core.parameters import LAYERS, SEGMENTS, SKIN

LATENT_HEAT = 1048 * 2.326  # J/g; 1048 Btu/lbm in NASA report 20150004602
VELOCITIES = (0.5, 1.0, 2.5)


def heat_job(args):
    name, factors = args
    run = heat_run(name, Controls(*factors) if factors else None)
    skin = [run.at((60 + m) * MIN).mean_skin for m in HEAT_MINUTES]
    return np.array(skin + [run.at(60 * MIN).tissue[1, 0], run.at(120 * MIN).tissue[1, 0]])


def exercise_job(args):
    name, velocity, factors, dressed = args
    person, watts, _, _ = EXERCISE[name]
    clothing = {}
    if dressed:  # legs and feet of ensemble A: shorts, socks and sneakers
        a = ensemble("A")
        only = np.array([0, 0, 0, 0, 1, 1])
        clothing = {"clothing": Clothing(a.insulation * only, a.vapour_resistance * only)}
    run = exercise_run(person, watts, velocity, Controls(*factors) if factors else None, **clothing)
    core = run.tissue[:, 1, 0]
    secreted = np.trapezoid(run.sweat, run.time) / LATENT_HEAT
    return core[-1] - core[0], secreted, run.skin_evaporation[-1]


def main():
    grid = [(s, d) for s in (0.5, 0.6, 0.7, 0.8, 0.9) for d in (1.2, 1.5, 2.0, 2.5)]
    ex_jobs = [(n, v, None, False) for n in EXERCISE for v in VELOCITIES]
    ex_jobs += [(n, 2.5, None, True) for n in EXERCISE]
    ex_jobs += [("boy", 2.5, f, False) for f in ((0.5, 1.5), (0.9, 1.5), (0.7, 1.2), (0.7, 2.5))]
    with ProcessPoolExecutor(6) as pool:
        heat = list(pool.map(heat_job, [("man", None), ("boy", None)] + [("boy", g) for g in grid]))
        cold = dict(zip(COLD, pool.map(cold_run, COLD)))
        exercise = list(pool.map(exercise_job, ex_jobs))

    print("TEST 9, heat (tuning): model / measured, °C")
    for name, r in zip(("man", "boy"), heat):
        m = HEAT[name]
        print(f"  {name}: skin " + "  ".join(f"{a:.2f}/{b:.2f}" for a, b in zip(r, m["skin"]))
              + f" | rectal {r[4]:.2f}/{m['rectal'][0]} -> {r[5]:.2f}/{m['rectal'][1]}")
    man, target_boy, target_man = heat[0][:4], np.array(HEAT["boy"]["skin"]), np.array(HEAT["man"]["skin"])
    print("\n  Scan. abs: RMS of the boy's skin error. diff: RMS error of boy minus man.")
    print("  sweat dilation   abs   diff  rectal rise (measured 0.07)")
    for g, r in zip(grid, heat[2:]):
        absolute = np.sqrt(np.mean((r[:4] - target_boy) ** 2))
        difference = np.sqrt(np.mean((r[:4] - man - (target_boy - target_man)) ** 2))
        print(f"  {g[0]:5.1f} {g[1]:8.1f} {absolute:6.3f} {difference:6.3f} {r[5] - r[4]:6.2f}")

    print("\nTEST 10, cold at 60 min (guided the resting heat distribution): model / measured (difference)")
    for name, run in cold.items():
        end = run.at(130 * MIN)
        values = {s: end.tissue[SEGMENTS.index(s), SKIN] for s in ("arms", "trunk", "feet", "legs")}
        values["rectal"] = end.tissue[1, LAYERS.index("core")]
        values["metabolism"] = run.metabolism[-1] / run.body.total_area
        print(f"  {name}: " + "  ".join(
            f"{k} {v:.1f}/{COLD[name][k]} ({v - COLD[name][k]:+.1f})" for k, v in values.items()))
        print(f"       rectal at start of cooling {run.at(70 * MIN).tissue[1, 0]:.2f}")

    print("\nTEST 11, exercise (validation)")
    print("  group         m/s  boy factors  shoes  core rise (meas.)   sweat mL (meas.)")
    for (name, v, f, dressed), (rise, sweat, _) in zip(ex_jobs, exercise):
        _, _, measured_rise, measured_sweat = EXERCISE[name]
        print(f"  {name:<12}{v:5.1f}  {str(f or ''):<12} {'yes' if dressed else 'no':<5}"
              f"  {rise:+.2f} ({measured_rise})        {sweat:5.0f} ({measured_sweat})")


if __name__ == "__main__":
    main()
