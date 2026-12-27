"""Child coefficients, ramps and the start of Test 9 (docs/MODEL.md 7 and 9)."""
import numpy as np
import pytest

from tirig.core.body import Controls, Person, Sex, build_body, group_controls
from tirig.core.environment import Environment
from tirig.core.solver import Phase, simulate

MIN = 60.0
BOY = Person(Sex.MALE, 9.6, 135, 30.4, 14.9)
MAN = Person(Sex.MALE, 22.1, 173, 66.7, 13.9)
START = Controls(sweat=0.7, trunk_dilation=1.5)  # section 7 values before tuning


def person(sex, age):
    return Person(sex, age, 150, 45, 18)


def test_adult_controls():
    assert group_controls(person(Sex.MALE, 25)) == Controls(1.0, 1.0)
    assert group_controls(person(Sex.FEMALE, 25)) == Controls(0.5, 1.0)


@pytest.mark.parametrize("sex", list(Sex))
def test_child_controls_do_not_depend_on_age_or_sex_up_to_12(sex):
    assert group_controls(person(sex, 6)) == group_controls(person(Sex.MALE, 12))
    assert group_controls(person(sex, 6)).sweat < 1 < group_controls(person(sex, 6)).trunk_dilation


@pytest.mark.parametrize("sex", list(Sex))
def test_teenager_controls_are_halfway_at_15(sex):
    child, adult = group_controls(person(sex, 12)), group_controls(person(sex, 18))
    teen = group_controls(person(sex, 15))
    assert teen.sweat == pytest.approx((child.sweat + adult.sweat) / 2)
    assert teen.trunk_dilation == pytest.approx((child.trunk_dilation + adult.trunk_dilation) / 2)


def test_trunk_factor_changes_only_the_trunk():
    plain = build_body(BOY, Controls(1.0, 1.0)).dilation_distribution
    raised = build_body(BOY, Controls(1.0, 1.5)).dilation_distribution
    assert raised / plain == pytest.approx([1, 1.5, 1, 1, 1, 1])


def test_factors_do_not_change_the_set_points():
    a, b = build_body(BOY, Controls(1.0, 1.0)), build_body(BOY, START)
    assert a.set_point == pytest.approx(b.set_point)


def test_ramp_ends_like_the_final_environment():
    a, b = Environment(28, 40, 0.1), Environment(40, 60, 0.3, radiant_temp=50)
    middle = a.blend(b, 0.5)
    assert (middle.air_temp, middle.humidity, middle.velocity) == pytest.approx((34, 50, 0.2))
    assert middle.radiant_temp == pytest.approx(39)
    assert a.blend(b, 1.0) == b


def test_ramp_equals_many_small_steps():
    body = build_body(BOY, START)
    cold, hot = Environment(28, 40, 0.1), Environment(40, 40, 0.1)
    ramp = simulate(body, [Phase(50 * MIN, cold, end_environment=hot)])
    steps = simulate(body, [Phase(15.0, cold.blend(hot, (i + 0.5) / 200)) for i in range(200)])
    assert ramp.at(50 * MIN).tissue == pytest.approx(steps.at(50 * MIN).tissue, abs=0.01)
    assert ramp.energy_balance_error <= 0.005


# Reference: result of the independent trial code with the starting coefficients.
@pytest.mark.parametrize("who, controls, metabolism, start, end", [
    (BOY, START, 65, (37.07, 34.04), (37.42, 36.40)),
    (MAN, None, 54, (36.74, 33.46), (37.04, 35.79)),
])
def test_9_reference_before_tuning(who, controls, metabolism, start, end):
    body = build_body(who, controls)
    watts = metabolism * body.total_area
    warm, hot = Environment(28, 40, 0.1), Environment(40, 40, 0.1)
    run = simulate(body, [Phase(60 * MIN, warm, watts),
                          Phase(50 * MIN, warm, watts, end_environment=hot),
                          Phase(10 * MIN, hot, watts)])
    for minute, (core, skin) in ((60, start), (120, end)):
        state = run.at(minute * MIN)
        assert state.tissue[1, 0] == pytest.approx(core, abs=0.05)
        assert state.mean_skin == pytest.approx(skin, abs=0.05)


def test_heat_flows_are_reported_over_time():
    body = build_body(MAN)
    run = simulate(body, [Phase(60 * MIN, Environment(40, 40, 0.1), metabolism=200.0)])
    assert run.metabolism == pytest.approx(np.full(len(run.time), 200.0))  # no shivering
    assert run.sweat[-1] > run.sweat[0] >= 0
    assert (run.skin_evaporation <= run.sweat + body.basal_skin_evaporation.sum() * 1.5).all()
    assert run.skin_blood_flow[0] == pytest.approx(body.basal_blood_flow[:, 3].sum() / 1.163)
    cold = simulate(body, [Phase(60 * MIN, Environment(10, 40, 0.1))])
    assert cold.metabolism[-1] > body.total_basal_heat
