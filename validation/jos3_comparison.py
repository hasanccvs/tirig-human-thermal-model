"""Model comparison: TIRIG and JOS-3 for the adult male experiments of Tests 9-11.

This compares two models with the same measurements. It is not a validation:
Inoue 2006 and 2009 guided TIRIG's resting heat distribution.

JOS-3 is used as an installed package, through its public interface only:
    .venv/Scripts/python -m pip install -e ".[benchmark]"
    .venv/Scripts/python validation/jos3_comparison.py
Writes validation/results/model_comparison_points.csv and ..._series.csv.
"""
import csv
import time
from typing import NamedTuple

import numpy as np
from child_experiments import (COLD, EXERCISE, HEAT, HEAT_MINUTES, MAN, MIN, RESTING, RIDER_MAN,
                               ROOT, cold_run, exercise_run, heat_run)

from tirig.core.body import build_body
from tirig.core.parameters import LATENT_HEAT, SEGMENTS, SKIN

TARGET = ROOT / "validation" / "results"
VELOCITIES = (0.5, 1.0, 2.5)
GROUPS = ("man, per kg", "man, same W")
REPEATS = 3  # the fastest of these counts as the computing time
# What is compared: TIRIG region and JOS-3 segment
MAPPING = {
    "core": ("trunk", "Pelvis"),
    "arms": ("arms", "LArm"),
    "trunk": ("trunk", "Pelvis"),
    "feet": ("feet", "LFoot"),
    "legs": ("legs", "LThigh"),
}
MODELS = ("TIRIG", "JOS-3")


class Stage(NamedTuple):
    minutes: int
    start: float                # °C
    end: float                  # °C, reached linearly
    watts: float | None = None  # basal when omitted


class Series(NamedTuple):
    """One run of one model, a value per minute from the start (index 0)."""

    core: np.ndarray        # °C
    mean_skin: np.ndarray   # °C
    skin: dict              # °C, by site
    metabolism: np.ndarray  # W/m²
    sweat: np.ndarray       # W, see SWEAT_NOTE
    weight_loss: np.ndarray  # g/s, JOS-3 only (Wle); nan for TIRIG
    sweat_total: float      # mL
    weight_loss_total: float  # mL
    seconds: float


class Point(NamedTuple):
    experiment: str
    case: str
    velocity: float  # m/s
    quantity: str
    detail: str
    unit: str
    measured: float
    tirig: float
    jos3: float


SWEAT_NOTE = """Sweat is not the same quantity in the two models:
  TIRIG  sweat secreted, before the limit of what can evaporate
  JOS-3  Esweat, summed over the 17 segments: only the sweat that evaporates
  JOS-3  Wle: whole weight loss, so also moisture diffusing through the skin and breathing"""


def minute_plan(stages):
    """Air temperature at the middle of each minute, and heat, for a model with 1 min steps."""
    plan = []
    for s in stages:
        for minute in range(s.minutes):
            plan.append((s.start + (s.end - s.start) * (minute + 0.5) / s.minutes, s.watts))
    return plan


def millilitres(watts, seconds):
    """Evaporated or secreted water for a mean latent heat flow; 1 g = 1 mL."""
    return watts * seconds / float(LATENT_HEAT)  # kJ/kg is J/g


def errors(model, measured):
    """RMSE, mean absolute error and mean deviation (model minus measured)."""
    difference = np.subtract(model, measured)
    return (float(np.sqrt(np.mean(difference ** 2))), float(np.abs(difference).mean()),
            float(difference.mean()))


def largest_error(model, measured):
    """Largest absolute error of the single points."""
    return float(np.abs(np.subtract(model, measured)).max())


def fastest(run):
    """Result and shortest wall-clock time of a few repeats, s."""
    times = []
    for _ in range(REPEATS):
        started = time.perf_counter()
        result = run()
        times.append(time.perf_counter() - started)
    return result, min(times)


def tirig_series(run):
    r, seconds = fastest(run)
    minutes = np.arange(0, r.time[-1] + 1, MIN)

    def at(values):
        return np.interp(minutes, r.time, values)

    return Series(
        core=at(r.tissue[:, SEGMENTS.index(MAPPING["core"][0]), 0]),
        mean_skin=np.array([r.at(m).mean_skin for m in minutes]),
        skin={site: at(r.tissue[:, SEGMENTS.index(MAPPING[site][0]), SKIN])
              for site in ("arms", "trunk", "feet", "legs")},
        metabolism=at(r.metabolism) / r.body.total_area,
        sweat=at(r.sweat),
        weight_loss=np.full(len(minutes), np.nan),
        sweat_total=millilitres(np.trapezoid(r.sweat, r.time), 1),
        weight_loss_total=np.nan,
        seconds=seconds,
    )


def jos3_series(person, stages, velocity, humidity):
    import jos3  # only this script needs it

    def run():
        model = jos3.JOS3(height=person.height / 100, weight=person.weight, fat=person.fat,
                          age=person.age, sex="male", ex_output="all")
        model.posture, model.Icl = "sitting", 0
        model.RH, model.Va = humidity, velocity
        basal = float(model.BMR * model.BSA.sum())
        for air, watts in minute_plan(stages):
            model.Ta = model.Tr = air
            model.PAR = 1.0 if watts is None else watts / basal
            model.simulate(1)
        return model

    model, seconds = fastest(run)
    r = {key: np.array(values) for key, values in model.dict_results().items() if key != "ModTime"}
    sweat = np.sum([r[k] for k in r if k.startswith("Esweat")], axis=0)
    # Row 0 is the model's own starting state; every later row covers one minute.
    return Series(
        core=r["Tcr" + MAPPING["core"][1]],
        mean_skin=r["TskMean"],
        skin={site: r["Tsk" + MAPPING[site][1]] for site in ("arms", "trunk", "feet", "legs")},
        metabolism=r["Met"] / model.BSA.sum(),
        sweat=sweat,
        weight_loss=r["Wle"],
        sweat_total=millilitres(sweat[1:].sum(), MIN),
        weight_loss_total=float(r["Wle"][1:].sum() * MIN),  # 1 g = 1 mL
        seconds=seconds,
    )


def run_all():
    """(experiment, case, velocity) -> (TIRIG, JOS-3)."""
    watts = RESTING["man"] * build_body(MAN).total_area
    runs = {
        ("Inoue 2009, heat", "man", 0.1): (
            tirig_series(lambda: heat_run("man")),
            jos3_series(MAN, [Stage(60, 28, 28, watts), Stage(50, 28, 40, watts),
                              Stage(10, 40, 40, watts)], 0.1, 40)),
        ("Inoue 2006, cold", "man", 0.1): (
            tirig_series(lambda: cold_run("man")),
            jos3_series(MAN, [Stage(60, 28, 28, watts), Stage(10, 30, 30, watts),
                              Stage(60, 30, 17, watts)], 0.1, 40)),
    }
    for group in GROUPS:
        heat = EXERCISE[group][1]
        stages = ([Stage(20, 35, 35, heat), Stage(10, 35, 35)] * 4)[:-1]
        for v in VELOCITIES:
            runs["Leites 2016, exercise", group, v] = (
                tirig_series(lambda: exercise_run(RIDER_MAN, heat, v)),
                jos3_series(RIDER_MAN, stages, v, 35))
    return runs


def points_of(runs):
    points = []
    for (experiment, case, v), pair in runs.items():
        def add(quantity, detail, unit, measured, value):
            points.append(Point(experiment, case, v, quantity, detail, unit, measured,
                                *(float(value(s)) for s in pair)))

        if "heat" in experiment:
            for minute, measured in zip(HEAT_MINUTES, HEAT["man"]["skin"]):
                add("mean skin", f"{minute} min of heating", "°C", measured,
                    lambda s: s.mean_skin[60 + minute])
            start, end = HEAT["man"]["rectal"]
            add("core", "start of heating", "°C", start, lambda s: s.core[60])
            add("core", "end of heating", "°C", end, lambda s: s.core[120])
            add("core rise", "during heating", "°C", round(end - start, 2),
                lambda s: s.core[120] - s.core[60])
        elif "cold" in experiment:
            for site in ("arms", "trunk", "feet", "legs"):
                add("local skin", f"{site}, end of cooling", "°C", COLD["man"][site],
                    lambda s: s.skin[site][130])
            add("core", "end of cooling", "°C", COLD["man"]["rectal"], lambda s: s.core[130])
            add("metabolic heat", "end of cooling", "W/m²", COLD["man"]["metabolism"],
                lambda s: s.metabolism[130])
        else:
            _, _, rise, sweat = EXERCISE[case]
            add("core rise", "whole session", "°C", rise, lambda s: s.core[-1] - s.core[0])
            add("sweat", "secreted / JOS-3 Esweat", "mL", sweat, lambda s: s.sweat_total)
            points.append(Point(experiment, case, v, "sweat", "secreted / JOS-3 Wle", "mL", sweat,
                                pair[0].sweat_total, pair[1].weight_loss_total))
    return points


def summary(points):
    """Rows (quantity, unit, condition, n, TIRIG errors, JOS-3 errors).

    Errors are RMSE, mean absolute error, mean deviation and largest absolute error.
    """
    def all_errors(group, model):
        values, measured = [getattr(p, model) for p in group], [p.measured for p in group]
        return (*errors(values, measured), largest_error(values, measured))

    groups = {}
    for p in points:
        name = p.quantity
        if p.quantity == "core rise":
            name += ", exercise" if "exercise" in p.experiment else ", heat"
        elif p.quantity == "sweat":
            name += ", JOS-3 as " + p.detail.split()[-1]
        condition = f"{p.velocity} m/s" if "exercise" in p.experiment else ""
        groups.setdefault((name, p.unit, condition), []).append(p)
    return [(*key, len(g), all_errors(g, "tirig"), all_errors(g, "jos3"))
            for key, g in groups.items()]


def mapping_text():
    return "\n".join(f"  {name + (' skin' if name != 'core' else ''):<12}{a} = {b}"
                     for name, (a, b) in MAPPING.items())


def write_points(path, points):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("experiment", "case", "air_speed_m_s", "quantity", "detail", "unit",
                         "measured", "tirig", "jos3"))
        for p in points:
            writer.writerow((*p[:6], p.measured, f"{p.tirig:.4f}", f"{p.jos3:.4f}"))


def write_series(path, runs):
    sites = ("arms", "trunk", "feet", "legs")
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("experiment", "case", "air_speed_m_s", "model", "minute", "core_C",
                         "mean_skin_C", *(f"{s}_skin_C" for s in sites), "metabolic_heat_W_m2",
                         "sweat_W", "weight_loss_Wle_g_s"))
        for key, pair in runs.items():
            for model, s in zip(MODELS, pair):
                for m in range(len(s.core)):
                    values = (s.core[m], s.mean_skin[m], *(s.skin[x][m] for x in sites),
                              s.metabolism[m], s.sweat[m], s.weight_loss[m])
                    writer.writerow((*key, model, m, *("" if np.isnan(v) else f"{v:.4f}"
                                                       for v in values)))


def main():
    runs = run_all()
    points = points_of(runs)
    TARGET.mkdir(exist_ok=True)
    write_points(TARGET / "model_comparison_points.csv", points)
    write_series(TARGET / "model_comparison_series.csv", runs)

    print("MODEL COMPARISON, adult men: TIRIG and JOS-3 against the same measurements")
    print("Not a validation: Inoue 2006 and 2009 guided TIRIG's resting heat distribution.\n")
    print("Compared positions, TIRIG region = JOS-3 segment:\n" + mapping_text())
    print("JOS-3: sitting, nude, PAR = heat production / its own basal heat, 1 in the breaks.")
    print("Each model starts from its own neutral state.\n\n" + SWEAT_NOTE + "\n")
    print(f"{'experiment':<22}{'case':<13}{'m/s':>4}  {'quantity':<15}{'detail':<25}"
          f"{'measured':>9}{'TIRIG':>9}{'JOS-3':>9}")
    for p in points:
        digits = 2 if p.unit == "°C" else 0
        print(f"{p.experiment:<22}{p.case:<13}{p.velocity:>4}  {p.quantity:<15}{p.detail:<25}"
              + "".join(f"{x:>9.{digits}f}" for x in (p.measured, p.tirig, p.jos3)) + f" {p.unit}")

    print(f"\n{'':<43}{'TIRIG':^32}{'JOS-3':^32}")
    print(f"{'quantity':<24}{'':<8}{'unit':<7}{'n':>2}  " + f"{'RMSE':>8}{'MAE':>8}{'bias':>8}{'max':>8}" * 2)
    for name, unit, condition, n, *both in summary(points):
        digits = 2 if unit == "°C" else 0
        print(f"{name:<24}{condition:<8}{unit:<7}{n:>2}  " + "".join(
            f"{r:>8.{digits}f}{a:>8.{digits}f}{b:>+8.{digits}f}{m:>8.{digits}f}"
            for r, a, b, m in both))
    print("bias = mean of model minus measured, max = largest absolute error of one point")

    print(f"\nComputing time, s, fastest of {REPEATS}, including building the person")
    for (experiment, case, v), pair in runs.items():
        print(f"{experiment:<22}{case:<13}{v:>4}  " + "  ".join(
            f"{m} {s.seconds:.2f}" for m, s in zip(MODELS, pair)))


if __name__ == "__main__":
    main()
