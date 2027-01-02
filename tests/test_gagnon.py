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
    # 7 conditions: rectal, skin, sweat with and without breathing, 9 evaporation readings
    assert len(points) == 7 * (4 + 9)


@pytest.mark.parametrize("quantity, minute, rmse, tolerance", [
    ("core rise", 90, 0.09, 0.01),
    ("mean skin", 90, 0.88, 0.02),
    ("sweat, breathing included", None, 0.33, 0.01),
    ("evaporation", 0, 11, 0.5),
    ("evaporation", 10, 61, 0.5),
    ("evaporation", 30, 26, 0.5),
    ("evaporation", 60, 15, 0.5),
    ("evaporation", 90, 9, 0.5),
])
def test_errors_are_the_expected_ones(points, quantity, minute, rmse, tolerance):
    found = {(q, m): errors for q, m, _, errors in gagnon.summary(points)}
    assert found[quantity, minute][0] == pytest.approx(rmse, abs=tolerance)


def test_measured_sweat_is_the_measured_evaporation_without_breathing():
    """Why the sweat is also compared without breathing."""
    with_breathing, without = [], []
    for c in gagnon.CONDITIONS:
        late = [c.evaporation[gagnon.MINUTES.index(m)] for m in (30, 60, 90)]
        mean = np.trapezoid(late, (30, 60, 90)) / 60
        breath = gagnon.respiratory_evaporation(c.heat, c.vapour_pressure)
        with_breathing.append(gagnon.grams_per_minute(mean) - c.sweat)
        without.append(gagnon.grams_per_minute(mean - breath) - c.sweat)
    assert np.abs(without).max() < 0.3
    assert np.min(with_breathing) > 0.35


def test_stored_values_are_those_of_the_current_model(points, stored):
    assert {row["air_speed_m_s"] for row in stored} == {"0.1", "0.2", "0.3"}
    rows = [float(row["tirig"]) for row in stored if row["air_speed_m_s"] == "0.1"]
    assert rows == pytest.approx([p.tirig for p in points], abs=1e-2)
