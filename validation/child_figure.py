"""Draw Tests 9-11, model against measurement, into validation/figures/.

Run from the project root: .venv/Scripts/python validation/child_figure.py
"""
import locale

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from child_experiments import COLD, EXERCISE, HEAT, HEAT_MINUTES, MIN, ROOT, cold_run, heat_run
from child_report import exercise_job

from tirig.core.parameters import SEGMENTS, SKIN

MODEL, INK, MUTED, GRID = "#257de0", "#23282D", "#5F6871", "#D9DDE1"
NAMES = {"boy": "Çocuk", "man": "Yetişkin"}
SITES = {"arms": "Önkol / kollar", "legs": "Uyluk / bacaklar",
         "feet": "Ayak", "trunk": "Karın / gövde"}
GROUPS = {"boy": "Çocuk", "man, per kg": "Yetişkin,\nkiloya eşit",
          "man, same W": "Yetişkin,\nwatta eşit"}

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED, "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "axes.titlesize": 10, "axes.formatter.use_locale": True, "axes.titlelocation": "left",
})


def main():
    locale.setlocale(locale.LC_NUMERIC, "tr_TR.UTF-8")  # decimal comma on the axes
    fig, axes = plt.subplots(3, 2, figsize=(9, 10.5), layout="constrained")
    for ax, name in zip(axes[0], NAMES):
        run = heat_run(name)
        minutes = np.arange(61)
        ax.plot(minutes, [run.at((60 + m) * MIN).mean_skin for m in minutes],
                color=MODEL, lw=2, label="Model")
        ax.plot(HEAT_MINUTES, HEAT[name]["skin"], "o", color=INK, ms=7, label="Ölçüm")
        ax.set(title=f"Sıcak, ortalama deri: {NAMES[name]}", ylim=(33, 37.5),
               xlabel="Süre (dk)", ylabel="Sıcaklık (°C)")
    for ax, name in zip(axes[1], NAMES):
        end = cold_run(name).at(130 * MIN)
        for y, site in enumerate(reversed(SITES)):
            model, measured = end.tissue[SEGMENTS.index(site), SKIN], COLD[name][site]
            ax.plot([measured, model], [y, y], color=GRID, lw=2, zorder=1)
            ax.plot(model, y, "o", color=MODEL, ms=9, mec="white")
            ax.plot(measured, y, "o", color=INK, ms=7, mec="white")
            ax.annotate(f"{model - measured:+.1f}".replace(".", ",").replace("-", "−"), (max(model, measured), y), xytext=(8, 0),
                        textcoords="offset points", va="center")
        ax.set(title=f"Soğuk, 60. dakikada deri: {NAMES[name]}", xlim=(27, 34),
               ylim=(-0.5, 3.5), xlabel="Sıcaklık (°C)")
        ax.set_yticks(range(4), list(reversed(SITES.values())))
        ax.grid(axis="y", visible=False)
    jobs = [exercise_job((g, 2.5, None, False)) for g in GROUPS]
    for ax, column, title, unit, form in (
            (axes[2, 0], 0, "Egzersiz, çekirdek artışı", "Artış (°C)", "{:.2f}"),
            (axes[2, 1], 1, "Egzersiz, salgılanan ter", "Ter (mL)", "{:.0f}")):
        for x, (group, job) in enumerate(zip(GROUPS, jobs)):
            for offset, value, color in ((-0.18, job[column], MODEL),
                                         (0.18, EXERCISE[group][2 + column], INK)):
                ax.bar(x + offset, value, width=0.33, color=color)
                ax.annotate(form.format(value).replace(".", ","), (x + offset, value),
                            xytext=(0, 3), textcoords="offset points", ha="center")
        ax.set(title=title, ylabel=unit)
        ax.set_xticks(range(3), GROUPS.values())
        ax.grid(axis="x", visible=False)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper left", ncols=2, frameon=False)
    target = ROOT / "validation" / "figures"
    target.mkdir(exist_ok=True)
    fig.savefig(target / "child_validation.png", dpi=150)


if __name__ == "__main__":
    main()
