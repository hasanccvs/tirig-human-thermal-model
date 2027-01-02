"""Test 12 (docs/MODEL.md section 9): one hour of sitting, then 90 min of cycling.

Gagnon D, Jay O, Kenny GP (2013). J Physiol 591(11):2925-2935.
doi:10.1113/jphysiol.2012.248823

An independent validation: no coefficient was tuned or chosen with these data.

    .venv/Scripts/python validation/gagnon_2013.py
Writes validation/results/gagnon_2013_points.csv.
"""
import csv
from typing import NamedTuple

import numpy as np
from child_experiments import MIN, ROOT
from jos3_comparison import errors

from tirig.core.body import Person, Sex, build_body
from tirig.core.environment import NUDE, Environment, saturation_pressure
from tirig.core.parameters import CORE, SEGMENTS, SKIN
from tirig.core.solver import Phase, simulate

TARGET = ROOT / "validation" / "results" / "gagnon_2013_points.csv"
CYCLIST = Person(Sex.MALE, 28, 181, 82.7, 18)
REST_HEAT = 58.0  # W/m², assumption
VELOCITIES = (0.1, 0.2, 0.3)  # m/s, not reported; 0.1 is the assumption used
REST, CYCLING = 60, 90  # min
MINUTES = (0, 2, 5, 8, 10, 15, 30, 60, 90)  # of cycling, evaporation readings
STEADY = (30, 90)  # min of cycling, sweat rate
LATENT_HEAT = 2426.0  # J/g, as in the experiment
SKIN_WEIGHTS = {"trunk": 0.6, "legs": 0.4}  # Ramanathan


class Condition(NamedTuple):
    air: float              # °C
    heat: float             # W, M - W
    vapour_pressure: float  # kPa
    core_rise: float        # °C, rectal
    skin: float             # °C, end
    sweat: float            # g/min, mean of STEADY, read from Figure 2
    evaporation: tuple      # W at MINUTES, read from Figure 1, breathing included


CONDITIONS = (
    Condition(30.17, 219, 1.3, 0.2, 34.5, 2.9, (42, 52, 62, 66, 72, 78, 114, 135, 153)),
    Condition(30.17, 377, 1.3, 0.5, 34.2, 6.5, (42, 73, 120, 165, 197, 238, 271, 293, 296)),
    Condition(30.17, 496, 1.3, 0.8, 34.4, 9.4, (44, 98, 182, 262, 305, 353, 394, 418, 422)),
    Condition(30.33, 292, 0.8, 0.4, 34.4, 4.75, (50, 72, 85, 102, 115, 163, 203, 211, 225)),
    Condition(35.16, 292, 0.8, 0.3, 35.4, 6.65, (115, 152, 167, 188, 207, 248, 271, 302, 291)),
    Condition(40.12, 292, 0.8, 0.3, 36.3, 8.6, (183, 237, 262, 278, 297, 335, 363, 375, 362)),
    Condition(45.27, 292, 0.8, 0.3, 38.1, 10.3, (255, 320, 344, 360, 370, 402, 429, 429, 441)),
)


class Point(NamedTuple):
    velocity: float  # m/s
    air: float       # °C
    heat: float      # W
    quantity: str
    minute: int | None  # of cycling; None for the mean of STEADY
    unit: str
    measured: float
    tirig: float


def environment(condition, velocity):
    saturated = float(saturation_pressure(condition.air))
    return Environment(condition.air, 100 * condition.vapour_pressure / saturated, velocity)


def phases(condition, velocity, area):
    room = environment(condition, velocity)
    return [Phase(REST * MIN, room, REST_HEAT * area, activity="rest"),
            Phase(CYCLING * MIN, room, condition.heat, activity="exercise")]


def respiratory_evaporation(heat, vapour_pressure):
    """ASHRAE, W. Heat M - W stands in for M: the mechanical work was not given."""
    return 0.0173 * heat * (5.87 - vapour_pressure)


def grams_per_minute(watts):
    return watts * 60 / LATENT_HEAT


def compare(condition, velocity):
    """All points of one condition."""
    body = build_body(CYCLIST)
    run = simulate(body, phases(condition, velocity, body.total_area), clothing=NUDE)
    start, end = run.at(REST * MIN), run.at((REST + CYCLING) * MIN)
    breath = respiratory_evaporation(condition.heat, condition.vapour_pressure)
    resting_breath = respiratory_evaporation(REST_HEAT * body.total_area, condition.vapour_pressure)

    def point(quantity, minute, unit, measured, value):
        return Point(velocity, condition.air, condition.heat, quantity, minute, unit, measured,
                     float(value))

    trunk = SEGMENTS.index("trunk")
    skin = sum(w * end.tissue[SEGMENTS.index(s), SKIN] for s, w in SKIN_WEIGHTS.items())
    a, b = ((REST + m) * MIN for m in STEADY)
    late = (run.time >= a) & (run.time <= b)
    steady = np.trapezoid(run.skin_evaporation[late], run.time[late]) / (b - a)
    points = [
        point("core rise", CYCLING, "°C", condition.core_rise,
              end.tissue[trunk, CORE] - start.tissue[trunk, CORE]),
        point("mean skin", CYCLING, "°C", condition.skin, skin),
        point("sweat, breathing included", None, "g/min", condition.sweat,
              grams_per_minute(steady + breath)),
        point("sweat, skin only", None, "g/min", condition.sweat, grams_per_minute(steady)),
    ]
    for minute, measured in zip(MINUTES, condition.evaporation):
        on_skin = np.interp((REST + minute) * MIN, run.time, run.skin_evaporation)
        # Minute 0 is the end of the rest.
        points.append(point("evaporation", minute, "W", measured,
                            on_skin + (breath if minute else resting_breath)))
    return points


def points_of(velocity):
    return [p for condition in CONDITIONS for p in compare(condition, velocity)]


def summary(points):
    """Rows (quantity, minute, unit, errors)."""
    groups = {}
    for p in points:
        groups.setdefault((p.quantity, p.minute, p.unit), []).append(p)
    return [(*key, errors([p.tirig for p in g], [p.measured for p in g]))
            for key, g in groups.items()]


def write_points(path, points):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("air_speed_m_s", "air_C", "heat_W", "quantity", "minute", "unit",
                         "measured", "tirig"))
        for p in points:
            minute = "-".join(map(str, STEADY)) if p.minute is None else p.minute
            writer.writerow((*p[:4], minute, p.unit, p.measured, f"{p.tirig:.4f}"))


def main():
    runs = {v: points_of(v) for v in VELOCITIES}
    TARGET.parent.mkdir(exist_ok=True)
    write_points(TARGET, [p for points in runs.values() for p in points])

    print("Gagnon 2013, independent validation. Air speed (assumed) 0.1 m/s\n")
    print(f"{'quantity':<27}{'min':>5}  " + "".join(
        f"{f'{c.air:.0f}°C {c.heat:.0f}W':>14}" for c in CONDITIONS) + "   measured/TIRIG")
    rows = {}
    for p in runs[VELOCITIES[0]]:
        rows.setdefault((p.quantity, p.minute), []).append(p)
    for (quantity, minute), group in rows.items():
        digits = 0 if group[0].unit == "W" else 2
        print(f"{quantity:<27}{'' if minute is None else minute:>5}  " + "".join(
            f"{f'{p.measured:.{digits}f}/{p.tirig:.{digits}f}':>14}" for p in group))

    print(f"\n{'RMSE / MAE / mean deviation':<40}" + "".join(f"{f'{v} m/s':>23}" for v in VELOCITIES))
    for group in zip(*(summary(points) for points in runs.values())):
        quantity, minute, unit, _ = group[0]
        digits = 0 if unit == "W" else 2
        name = quantity if minute is None else f"{quantity}, {minute} min"
        print(f"{name:<33}{unit:<7}" + "".join(
            f"{f'{r:.{digits}f} / {m:.{digits}f} / {d:+.{digits}f}':>23}" for *_, (r, m, d) in group))
    print("\nNo mechanical work was given, so M - W replaces M in the breathing term (ASHRAE).")
    print("The measured sweat matches the measured evaporation without breathing; 'skin only'\n"
          "is therefore the like-for-like comparison.")


if __name__ == "__main__":
    main()
