"""The JOS-3 comparison script and its stored results. JOS-3 itself is not needed."""
import csv
import sys
import tomllib
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "validation"))

import jos3_comparison as comparison  # noqa: E402


@pytest.fixture(scope="module")
def stored():
    path = ROOT / "validation" / "results" / "model_comparison_points.csv"
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_errors_are_model_minus_measured():
    rmse, mae, bias = comparison.errors([1, 2, 6], [2, 2, 2])
    assert (rmse, mae, bias) == pytest.approx((np.sqrt(17 / 3), 5 / 3, 1.0))


def test_largest_error_ignores_the_direction():
    assert comparison.largest_error([1, 2, 6], [2, 7, 4]) == 5


def test_summary_gives_the_largest_error_of_both_models():
    def point(measured, tirig, jos3):
        return comparison.Point("cold", "man", 0.1, "local skin", "", "°C", measured, tirig, jos3)

    (*_, n, tirig, jos3), = comparison.summary([point(30, 31, 30), point(30, 28, 33)])
    assert n == 2 and (tirig[3], jos3[3]) == (2, 3)


def test_a_ramp_is_followed_minute_by_minute():
    plan = comparison.minute_plan([comparison.Stage(2, 28, 28, 90), comparison.Stage(50, 28, 40)])
    assert len(plan) == 52
    assert plan[:2] == [(28, 90), (28, 90)]
    assert plan[2][1] is None
    assert [plan[i][0] for i in (2, 51)] == pytest.approx([28.12, 39.88])


def test_positions_are_the_agreed_ones():
    assert comparison.MAPPING == {"core": ("trunk", "Pelvis"), "arms": ("arms", "LArm"),
                                  "trunk": ("trunk", "Pelvis"), "feet": ("feet", "LFoot"),
                                  "legs": ("legs", "LThigh")}


def test_whole_weight_loss_is_never_less_than_the_sweat_that_evaporates(stored):
    def of(name):
        return {(r["case"], r["air_speed_m_s"]): float(r["jos3"]) for r in stored
                if r["detail"].endswith(name)}

    sweat, total = of("Esweat"), of("Wle")
    assert len(sweat) == len(total) == 6
    assert all(total[k] > sweat[k] for k in sweat)


def test_stored_tirig_values_are_those_of_the_current_model(stored):
    rows = {(r["experiment"], r["detail"]): float(r["tirig"]) for r in stored
            if r["quantity"] == "core"}
    heat, cold = comparison.heat_run("man"), comparison.cold_run("man")
    assert rows["Inoue 2009, heat", "end of heating"] == pytest.approx(
        heat.at(7200).tissue[1, 0], abs=1e-3)
    assert rows["Inoue 2006, cold", "end of cooling"] == pytest.approx(
        cold.at(7800).tissue[1, 0], abs=1e-3)


def test_the_program_does_not_depend_on_jos3():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    groups = project["optional-dependencies"]
    assert [name for name, needs in groups.items() if "jos3" in " ".join(needs)] == ["benchmark"]
    assert not any("jos3" in d for d in project["dependencies"])
    for path in (ROOT / "src").rglob("*.py"):
        assert "jos3" not in path.read_text(encoding="utf-8").lower(), path
