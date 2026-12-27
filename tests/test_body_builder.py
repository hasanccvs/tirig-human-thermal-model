"""Tests 7-8 of docs/MODEL.md section 9, plus the steps of section 6."""
import itertools

import numpy as np
import pytest

from tirig.core import parameters as p
from tirig.core.body import Person, Sex, build_body, standard_male
from tirig.core.environment import Environment
from tirig.core.solver import Phase, simulate, steady_state

KCAL_H = 1.163
MALE = Person(Sex.MALE, 25, 172, 74.45, 15)
FEMALE = Person(Sex.FEMALE, 25, 163, 60, 25)
BOY = Person(Sex.MALE, 9.6, 135, 30.4, 14.9)


@pytest.fixture(scope="module")
def male():
    return build_body(MALE)


@pytest.fixture(scope="module")
def female():
    return build_body(FEMALE)


@pytest.fixture(scope="module")
def boy():
    return build_body(BOY)


def test_7_standard_person_returns_the_standard_tables(male):
    standard = standard_male()
    # Limit raised from 2 % to 3 % by the project owner; see MODEL.md, Test 7.
    assert male.conductance == pytest.approx(standard.conductance, rel=0.03)
    assert male.total_basal_heat == pytest.approx(standard.total_basal_heat, rel=0.03)


@pytest.mark.parametrize("name, area, basal, neutral", [
    ("male", 1.874, 75.5, 29.29),
    ("female", 1.644, 57.3, 30.12),
    ("boy", 1.074, 49.8, 28.65),
])
def test_8_reference_people(name, area, basal, neutral, request):
    body = request.getfixturevalue(name)
    assert body.total_area == pytest.approx(area, abs=0.001)
    assert body.total_basal_heat / KCAL_H == pytest.approx(basal, abs=0.06)
    assert body.neutral_air_temp == pytest.approx(neutral, abs=0.05)


@pytest.mark.parametrize("name, target", [("male", 36.96), ("female", 36.7), ("boy", 37.26)])
def test_set_points_are_the_neutral_steady_state(name, target, request):
    body = request.getfixturevalue(name)
    state = steady_state(body, Environment(body.neutral_air_temp, 30.0, 0.1), control=False)
    assert body.set_point[0, 0] == pytest.approx(target, abs=1e-4)
    assert state.tissue == pytest.approx(body.set_point, abs=1e-3)
    assert state.blood == pytest.approx(body.blood_set_point, abs=1e-3)


@pytest.mark.parametrize("name, person", [("male", MALE), ("female", FEMALE), ("boy", BOY)])
def test_mass_and_fat_add_up(name, person, request):
    body = request.getfixturevalue(name)
    assert body.mass.sum() + body.blood_mass == pytest.approx(person.weight)
    assert body.mass[:, p.FAT].sum() == pytest.approx(person.weight * person.fat / 100)


def test_child_has_relatively_larger_head_and_smaller_legs(male, boy):
    assert boy.area[0] / boy.total_area > male.area[0] / male.total_area
    assert boy.area[4] / boy.total_area < male.area[4] / male.total_area


def test_child_area_shares_at_7_5_years():
    body = build_body(Person(Sex.MALE, 7.5, 125, 25, 15))
    raw = np.array([7.00 * 15 / 9, 36.02, 13.41, 5.00, 31.74 * 27 / 33, 6.86])
    assert body.area / body.total_area == pytest.approx(raw / raw.sum())


def test_control_gains_scale_with_area_and_female_sweating_is_halved(male, female):
    standard = standard_male()
    scale = male.total_area / 1.8877
    assert male.sweat_core_gain == pytest.approx(standard.sweat_core_gain * scale, rel=1e-4)
    assert male.shiver_gain == pytest.approx(standard.shiver_gain * scale, rel=1e-4)
    scale = female.total_area / 1.8877
    assert female.sweat_core_gain == pytest.approx(0.5 * standard.sweat_core_gain * scale, rel=1e-4)
    assert female.sweat_skin_gain == pytest.approx(0.5 * standard.sweat_skin_gain * scale, rel=1e-4)
    assert female.dilation_core_gain == pytest.approx(standard.dilation_core_gain * scale, rel=1e-4)


def test_more_fat_lowers_fat_layer_conductance():
    lean = build_body(Person(Sex.MALE, 25, 172, 74, 10))
    fat = build_body(Person(Sex.MALE, 25, 172, 74, 35))
    assert (fat.conductance[:, 1:] < lean.conductance[:, 1:]).all()


@pytest.mark.parametrize("sex", list(Sex))
@pytest.mark.parametrize("age, lower, upper", [(30, "18-30", "30-60"), (60, "30-60", "60+")])
def test_basal_heat_uses_the_older_band_from_its_first_year(sex, age, lower, upper):
    del lower
    a, b = p.BASAL_METABOLISM.values[p.BASAL_METABOLISM_BANDS.index(upper), sex.value]
    body = build_body(Person(sex, age, 170, 70, 20))
    assert body.total_basal_heat / KCAL_H == pytest.approx((a * 70 + b) / 24)


@pytest.mark.parametrize("change", [
    dict(age=5.9), dict(age=91), dict(height=99), dict(height=211),
    dict(weight=14), dict(weight=151), dict(fat=4), dict(fat=51),
])
def test_people_outside_the_input_limits_are_rejected(change):
    values = {**dict(sex=Sex.MALE, age=25, height=172, weight=74, fat=15), **change}
    with pytest.raises(ValueError):
        Person(**values)


@pytest.mark.parametrize("sex", list(Sex))
@pytest.mark.parametrize("age", [6, 15, 25, 90])
def test_extreme_people_get_physical_bodies(sex, age):
    for h, m, f in itertools.product((100, 210), (15, 150), (5, 50)):
        body = build_body(Person(sex, age, h, m, f))
        for values in (body.mass, body.conductance, body.basal_heat, body.basal_blood_flow):
            assert (values > 0).all(), (h, m, f)


@pytest.mark.parametrize("name", ["male", "female"])
def test_built_bodies_run_and_balance(name, request):
    phases = [Phase(3600.0, Environment(43.0, 30.0, 0.1)), Phase(3600.0, Environment(17.0, 30.0, 0.1))]
    result = simulate(request.getfixturevalue(name), phases)
    assert result.energy_balance_error <= 0.005


def test_layer_radii_follow_volume_over_surface(male):
    radii = male.layer_radii
    assert (np.diff(radii, axis=1) > 0).all()
    arms = male.mass[2].sum() / 1000
    assert radii[2, -1] == pytest.approx(2 * arms / male.area[2])
