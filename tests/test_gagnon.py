"""Test 12: Gagnon 2013, a validation that no coefficient was tuned to."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "validation"))

import gagnon_2013 as gagnon  # noqa: E402


@pytest.fixture(scope="module")
def points():
    return gagnon.points_of(0.1)


@pytest.fixture(scope="module")
def stored():
    path = ROOT / "validation" / "results" / "gagnon_2013_points.csv"
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_room_has_the_reported_vapour_pressure():
    for condition in gagnon.CONDITIONS:
        room = gagnon.environment(condition, 0.1)
        assert room.vapour_pressure == pytest.approx(condition.vapour_pressure)
        assert room.mean_radiant_temp == condition.air


def test_breathing_follows_the_ashrae_equation():
    assert gagnon.respiratory_evaporation(292, 0.8) == pytest.approx(0.0173 * 292 * 5.07)


def test_rest_comes_first_and_only_cycling_uses_the_exercise_pattern():
    rest, cycling = gagnon.phases(gagnon.CONDITIONS[0], 0.1, area=2.0)
    assert (rest.duration, rest.metabolism, rest.activity) == (3600, 116, "rest")
    assert (cycling.duration, cycling.metabolism, cycling.activity) == (5400, 219, "exercise")
    assert rest.environment == cycling.environment


def test_every_measurement_is_compared(points):
    # 7 conditions: rectal, skin, sweat, 9 evaporation readings
    assert len(points) == 7 * (3 + 9)


@pytest.mark.parametrize("quantity, minute, rmse, tolerance", [
    ("core rise", 90, 0.09, 0.01),
    ("mean skin", 90, 0.88, 0.02),
    ("sweat", None, 0.59, 0.01),
    ("evaporation", 0, 11, 0.5),
    ("evaporation", 10, 61, 0.5),
    ("evaporation", 30, 26, 0.5),
    ("evaporation", 60, 15, 0.5),
    ("evaporation", 90, 9, 0.5),
])
def test_errors_are_the_expected_ones(points, quantity, minute, rmse, tolerance):
    found = {(q, m): errors for q, m, _, errors in gagnon.summary(points)}
    assert found[quantity, minute][0] == pytest.approx(rmse, abs=tolerance)


@pytest.mark.parametrize("velocity, expected", [
    (0.1, (0.59, 0.54, -0.54)), (0.2, (0.61, 0.55, -0.49)), (0.3, (0.77, 0.70, -0.51))])
def test_sweat_errors_at_every_air_speed(stored, velocity, expected):
    rows = [r for r in stored if r["quantity"] == "sweat" and float(r["air_speed_m_s"]) == velocity]
    assert {r["minute"] for r in rows} == {"0-90"}
    found = gagnon.errors([float(r["tirig"]) for r in rows], [float(r["measured"]) for r in rows])
    assert found == pytest.approx(expected, abs=0.006)


def test_sweat_of_the_model_covers_the_whole_ride_with_breathing(points):
    sweat = [p.tirig for p in points if p.quantity == "sweat"]
    assert sweat == pytest.approx([2.72, 6.07, 8.34, 4.32, 6.15, 7.98, 9.75], abs=0.006)


def test_measured_sweat_is_the_measured_evaporation_of_the_whole_ride():
    """Figure 2 agrees with the 0-90 min mean of Figure 1, not with 30-90 min."""
    def rmse(first):
        k = gagnon.MINUTES.index(first)
        means = [np.trapezoid(c.evaporation[k:], gagnon.MINUTES[k:]) / (90 - first)
                 for c in gagnon.CONDITIONS]
        return gagnon.errors([gagnon.grams_per_minute(m) for m in means],
                             [c.sweat for c in gagnon.CONDITIONS])[0]

    assert rmse(0) == pytest.approx(0.06, abs=0.005)
    assert rmse(30) == pytest.approx(0.56, abs=0.005)


def test_stored_values_are_those_of_the_current_model(points, stored):
    assert {row["air_speed_m_s"] for row in stored} == {"0.1", "0.2", "0.3"}
    rows = [float(row["tirig"]) for row in stored if row["air_speed_m_s"] == "0.1"]
    assert rows == pytest.approx([p.tirig for p in points], abs=1e-2)
