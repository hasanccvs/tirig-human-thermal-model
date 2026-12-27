"""Tests 2-4 of docs/MODEL.md section 9. Tolerances come from that document."""
import numpy as np
import pytest

from tirig.core.body import standard_male
from tirig.core.environment import Environment
from tirig.core.solver import Phase, simulate, steady_state

W = 1.163
MIN = 60.0
STILL = 0.1
REFERENCE_TOL = 0.05


def rest(minutes, air):
    return Phase(minutes * MIN, Environment(air, 30.0, STILL))


def exercise(minutes, air, metabolism_kcal_m2h):
    body = standard_male()
    watts = metabolism_kcal_m2h * body.total_area * W
    return Phase(minutes * MIN, Environment(air, 30.0, 0.43), metabolism=watts)


@pytest.fixture(scope="module")
def exercise_run():
    phases = [rest(30, 30)]
    for m in (124.3, 223.5, 370.2):
        phases += [exercise(30, 30, m), rest(30, 30)]
    return simulate(standard_male(), phases)


@pytest.fixture(scope="module")
def hot_run():
    return simulate(standard_male(), [rest(30, 30), rest(120, 48)])


@pytest.fixture(scope="module")
def cold_run():
    return simulate(standard_male(), [rest(60, 43), rest(120, 17)])


def trunk_core(result, minute):
    return result.at(minute * MIN).tissue[1, 0]


def mean_skin(result, minute):
    return result.at(minute * MIN).mean_skin_capacity_weighted


def test_2_set_points_are_a_steady_state_without_control():
    body = standard_male()
    state = steady_state(body, Environment(29.45, 30.0, STILL), control=False)
    difference = np.append(state.tissue - body.set_point, state.blood - body.blood_set_point)
    assert np.abs(difference).max() <= 0.15
    assert np.abs(difference).max() == pytest.approx(0.12, abs=REFERENCE_TOL)


# minute, trunk core table, trunk core reference, mean skin table, mean skin reference
EXERCISE = [
    (30, 37.08, 36.91, 34.00, 34.14),
    (60, 37.26, 37.08, 34.25, 34.35),
    (120, 37.70, 37.53, 34.81, 34.66),
    (180, 38.32, 38.11, 35.41, 35.39),
    (210, 37.20, 37.05, 34.90, 34.71),
]


@pytest.mark.parametrize("minute, core, core_ref, skin, skin_ref", EXERCISE)
def test_3_exercise_against_published_table(exercise_run, minute, core, core_ref, skin, skin_ref):
    assert trunk_core(exercise_run, minute) == pytest.approx(core, abs=0.25)
    assert mean_skin(exercise_run, minute) == pytest.approx(skin, abs=0.25)


@pytest.mark.parametrize("minute, core, core_ref, skin, skin_ref", EXERCISE)
def test_3_exercise_against_reference(exercise_run, minute, core, core_ref, skin, skin_ref):
    assert trunk_core(exercise_run, minute) == pytest.approx(core_ref, abs=REFERENCE_TOL)
    assert mean_skin(exercise_run, minute) == pytest.approx(skin_ref, abs=REFERENCE_TOL)


def test_4_heat_against_published_table(hot_run):
    assert trunk_core(hot_run, 150) == pytest.approx(37.56, abs=0.2)
    assert mean_skin(hot_run, 150) == pytest.approx(36.82, abs=0.2)


def test_4_heat_against_reference(hot_run):
    assert trunk_core(hot_run, 150) == pytest.approx(37.42, abs=REFERENCE_TOL)
    assert mean_skin(hot_run, 150) == pytest.approx(36.70, abs=REFERENCE_TOL)


def test_4_cold_against_published_table(cold_run):
    assert trunk_core(cold_run, 180) == pytest.approx(36.54, abs=0.5)
    assert mean_skin(cold_run, 180) == pytest.approx(28.78, abs=0.5)


def test_4_cold_against_reference(cold_run):
    assert trunk_core(cold_run, 180) == pytest.approx(36.37, abs=REFERENCE_TOL)
    assert mean_skin(cold_run, 180) == pytest.approx(28.33, abs=REFERENCE_TOL)


@pytest.mark.parametrize("run", ["exercise_run", "hot_run", "cold_run"])
def test_energy_balance_closes(run, request):
    assert request.getfixturevalue(run).energy_balance_error <= 0.005
