"""Simulation output."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from .. import __version__
from . import parameters as p

if TYPE_CHECKING:  # body.py uses the solver, which uses this module
    from .body import Body


@dataclass(frozen=True, eq=False)
class State:
    """Temperatures at one instant, °C."""

    tissue: np.ndarray  # (segment, layer)
    blood: float
    body: Body

    @property
    def mean_skin(self):
        """Area-weighted mean skin temperature (used on screen)."""
        return float(np.average(self.tissue[:, p.SKIN], weights=self.body.area))

    @property
    def mean_skin_capacity_weighted(self):
        """Heat-capacity-weighted mean, as in Stolwijk's published tables."""
        weights = self.body.heat_capacity[:, p.SKIN]
        return float(np.average(self.tissue[:, p.SKIN], weights=weights))


@dataclass(frozen=True, eq=False)
class Result:
    body: Body
    time: np.ndarray    # s
    tissue: np.ndarray  # (time, segment, layer), °C
    blood: np.ndarray   # (time,), °C
    metabolism: np.ndarray       # (time,), W, including shivering
    sweat: np.ndarray            # (time,), W, latent heat of the sweat secreted
    skin_evaporation: np.ndarray  # (time,), W, actually evaporated from the skin
    skin_blood_flow: np.ndarray  # (time,), L/h
    net_heat: float     # J, heat produced minus heat lost to the surroundings
    produced_heat: float  # J

    def at(self, time):
        """State at ``time`` seconds, interpolated between stored points."""
        if not self.time[0] <= time <= self.time[-1]:
            raise ValueError("time is outside the simulated period")
        i = min(int(np.searchsorted(self.time, time, side="right")), len(self.time) - 1)
        f = (time - self.time[i - 1]) / (self.time[i] - self.time[i - 1])
        return State(
            tissue=(1 - f) * self.tissue[i - 1] + f * self.tissue[i],
            blood=float((1 - f) * self.blood[i - 1] + f * self.blood[i]),
            body=self.body,
        )

    @property
    def stored_heat(self):
        """Heat stored in the body over the run, J."""
        tissue = (self.body.heat_capacity * (self.tissue[-1] - self.tissue[0])).sum()
        return float(tissue + self.body.blood_heat_capacity * (self.blood[-1] - self.blood[0]))

    @property
    def energy_balance_error(self):
        """Unexplained heat as a fraction of total heat production."""
        return abs(self.stored_heat - self.net_heat) / self.produced_heat


def write_csv(path, result):
    """All 25 nodes and the whole-body values at every whole minute and the end.

    Always English with decimal points, so other programs can read it.
    """
    area, end = result.body.total_area, result.time[-1]
    times = np.arange(0, end, 60.0)
    times = np.append(times, end)

    def at(series):
        return np.interp(times, result.time, series)

    columns = {"time_min": (times / 60, 4)}
    for s, segment in enumerate(p.SEGMENTS):
        for k, layer in enumerate(p.LAYERS):
            columns[f"{segment}_{layer}_C"] = (at(result.tissue[:, s, k]), 4)
    columns["central_blood_C"] = (at(result.blood), 4)
    columns["mean_skin_C"] = ([result.at(x).mean_skin for x in times], 4)
    columns["sweating_W_m2"] = (at(result.sweat) / area, 3)
    columns["skin_evaporation_W_m2"] = (at(result.skin_evaporation) / area, 3)
    columns["skin_blood_flow_L_h"] = (at(result.skin_blood_flow), 3)
    columns["metabolic_heat_W_m2"] = (at(result.metabolism) / area, 3)
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(f"# TIRIG {__version__}\n")
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(columns)
        for row in zip(*(values for values, _ in columns.values())):
            writer.writerow(f"{v:.{digits}f}".rstrip("0").rstrip(".")
                            for v, (_, digits) in zip(row, columns.values()))
