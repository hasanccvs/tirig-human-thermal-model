"""Where the heat above basal goes at rest and in exercise (docs/MODEL.md section 2)."""
import numpy as np
import pytest

from tirig.core import parameters as p
from tirig.core.body import Person, Sex, build_body, standard_male
from tirig.core.environment import NUDE, Environment
from tirig.core.solver import Phase, _heat_flows, simulate

ROOM = Environment(29, 40, 0.1)
MAN = Person(Sex.MALE, 25, 172, 74.4, 15)
WOMAN = Person(Sex.FEMALE, 25, 163, 60, 25)
BOY = Person(Sex.MALE, 10, 138, 32, 15)


def expected_shares(basal_heat):
    """Basal heat of each region, without the head, as fractions of their sum."""
    regions = basal_heat.sum(axis=1)
    regions[p.HEAD] = 0
    return regions / regions.sum()


def test_the_shares_are_the_basal_heat_of_each_region_below_the_head():
    assert p.REST_DISTRIBUTION.values == pytest.approx(expected_shares(p.BASAL_HEAT.values))
    assert p.REST_DISTRIBUTION.values[p.HEAD] == 0
    assert p.REST_DISTRIBUTION.values.sum() == pytest.approx(1)
    assert p.REST_DISTRIBUTION.confidence is p.Confidence.ASSUMED
    assert standard_male().rest_distribution == pytest.approx(p.REST_DISTRIBUTION.values)


@pytest.mark.parametrize("person", [MAN, WOMAN, BOY])
def test_each_person_uses_the_shares_of_their_own_body(person):
    body = build_body(person)
    assert body.rest_distribution == pytest.approx(expected_shares(body.basal_heat))
    assert body.rest_distribution[p.HEAD] == 0
    assert body.rest_distribution.sum() == pytest.approx(1)


@pytest.mark.parametrize("activity, shares", [
    ("exercise", lambda b: b.work_distribution), ("rest", lambda b: b.rest_distribution)])
def test_extra_heat_and_its_blood_flow_go_to_the_muscle_layer(activity, shares):
    """At blood temperature blood flow carries nothing; one degree above, flow shows itself."""
    body, extra = build_body(MAN), 50.0
    basal = Phase(60.0, ROOM)
    busy = Phase(60.0, ROOM, body.total_basal_heat + extra, activity=activity)
    blood = 36.0
    for offset, factor in ((0.0, 1.0), (1.0, 0.0)):  # heat in, minus flow x offset
        tissue = np.full(body.set_point.shape, blood + offset)
        gain = (_heat_flows(body, busy, 0.0, NUDE, tissue, blood, False).net
                - _heat_flows(body, basal, 0.0, NUDE, tissue, blood, False).net)
        assert gain[:, p.MUSCLE] == pytest.approx(extra * factor * shares(body))
        assert gain[:, [p.FAT, p.SKIN]] == pytest.approx(0)


def test_exercise_is_the_default_of_the_core():
    body = build_body(MAN)
    plain = simulate(body, [Phase(1800.0, ROOM, 150.0)])
    named = simulate(body, [Phase(1800.0, ROOM, 150.0, activity="exercise")])
    rest = simulate(body, [Phase(1800.0, ROOM, 150.0, activity="rest")])
    assert (plain.tissue == named.tissue).all()
    assert rest.tissue[-1, p.LEGS, p.MUSCLE] < plain.tissue[-1, p.LEGS, p.MUSCLE] - 0.1


def test_basal_heat_alone_does_not_depend_on_the_activity():
    body = build_body(MAN)
    runs = [simulate(body, [Phase(1800.0, ROOM, activity=a)]) for a in ("rest", "exercise")]
    assert (runs[0].tissue == runs[1].tissue).all()


def test_unknown_activity_is_rejected():
    with pytest.raises(ValueError):
        simulate(standard_male(), [Phase(60.0, ROOM, activity="swimming")])


@pytest.mark.parametrize("person", [MAN, WOMAN, BOY])
@pytest.mark.parametrize("air", [17, 48])
def test_energy_is_conserved_at_rest(person, air):
    body = build_body(person)
    watts = 65 * body.total_area
    run = simulate(body, [Phase(3600.0, ROOM, watts, activity="rest"),
                          Phase(3600.0, Environment(air, 40, 0.1), watts, activity="rest")])
    assert run.energy_balance_error < 0.005


def test_activities_can_change_between_phases():
    body = build_body(MAN)
    both = simulate(body, [Phase(600.0, ROOM, 150.0, activity="rest"), Phase(600.0, ROOM, 150.0)])
    first = simulate(body, [Phase(600.0, ROOM, 150.0, activity="rest")])
    second = simulate(body, [Phase(600.0, ROOM, 150.0)], initial=first.at(600.0))
    assert both.at(1200.0).tissue == pytest.approx(second.at(600.0).tissue, abs=1e-3)
