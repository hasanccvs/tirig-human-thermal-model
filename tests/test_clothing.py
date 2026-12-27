"""Tests 5-6 of docs/MODEL.md section 9, plus the clothing formulas."""
import numpy as np
import pytest

from tirig.core import environment as env
from tirig.core import parameters as p
from tirig.core.body import standard_male
from tirig.core.solver import Phase, simulate

HOUR = 3600.0
SKIN_TEMP = np.array([34.6, 33.6, 33.3, 35.2, 34.1, 35.0])
CONDITIONS = [
    env.Environment(29.45, 30.0, 0.1),
    env.Environment(17.0, 40.0, 0.43),
    env.Environment(40.0, 60.0, 1.0, radiant_temp=55.0),
]


def scaled(factor, code="G"):
    c = env.ensemble(code)
    return env.Clothing(c.insulation * factor, c.vapour_resistance * factor)


def settled(environment, clothing):
    result = simulate(standard_male(), [Phase(3 * HOUR, environment)], clothing=clothing)
    return result.at(3 * HOUR)


@pytest.mark.parametrize("e", CONDITIONS)
def test_5_zero_clothing_gives_the_bare_skin_formulas(e):
    body = standard_male()
    zero = env.Clothing(np.zeros(6), np.zeros(6))
    hc = body.hc * (e.velocity / 0.1) ** 0.5
    dry = body.area * (body.hr * (SKIN_TEMP - e.mean_radiant_temp) + hc * (SKIN_TEMP - e.air_temp))
    # Bare formula in the source's units: 2.2 °C/mmHg, 1 mmHg = 0.1333224 kPa
    gradient = (env.saturation_pressure(SKIN_TEMP) - e.vapour_pressure) / 0.1333224
    wet = body.area * 2.2 * hc * gradient
    assert env.dry_heat_loss(body, e, SKIN_TEMP, zero) == pytest.approx(dry, rel=1e-12)
    assert env.max_evaporation(body, e, SKIN_TEMP, zero) == pytest.approx(wet, rel=1e-12)


def test_5_nude_ensemble_and_default_give_the_same_run():
    phases = [Phase(HOUR, env.Environment(40.0, 40.0, 0.1))]
    default = simulate(standard_male(), phases)
    nude = simulate(standard_male(), phases, clothing=env.ensemble("nude"))
    assert nude.tissue == pytest.approx(default.tissue, abs=1e-9)


def test_dry_loss_through_clothing_hand_calculation():
    body = standard_male()
    clothing = env.Clothing(np.full(6, 1.0), np.zeros(6))
    loss = env.dry_heat_loss(body, env.Environment(24.0, 40.0, 0.1), np.full(6, 34.0), clothing)
    # trunk: h = (4.50 + 2.15) * 1.163 = 7.73395; R = 0.155 + 1 / (1.31 * 7.73395)
    assert loss[1] == pytest.approx(0.6804 * 10 / (0.155 + 1 / (1.31 * 7.73395)), rel=1e-6)


def test_vapour_resistance_is_converted_from_pascal():
    body = standard_male()
    clothing = env.Clothing(np.zeros(6), np.full(6, 30.0))  # m²Pa/W = 0.030 m²kPa/W
    e = env.Environment(30.0, 0.0, 0.1)
    loss = env.max_evaporation(body, e, np.full(6, 34.0), clothing)
    resistance = 0.030 + 1 / (16.5 * 2.15 * 1.163)
    expected = 0.6804 * env.saturation_pressure(34.0) / resistance
    assert loss[1] == pytest.approx(expected, rel=1e-3)


@pytest.mark.parametrize("code", ["A", "C", "E", "G", "H"])
@pytest.mark.parametrize("air", [15.0, 20.0, 25.0, 29.0])
def test_6_dressing_does_not_lower_skin_temperature(code, air):
    e = env.Environment(air, 40.0, 0.1)
    nude, dressed = settled(e, env.ensemble("nude")), settled(e, env.ensemble(code))
    assert dressed.mean_skin >= nude.mean_skin


@pytest.mark.parametrize("air", [15.0, 20.0, 25.0, 29.0])
def test_6_skin_temperature_rises_with_thicker_clothing(air):
    e = env.Environment(air, 40.0, 0.1)
    skin = [settled(e, scaled(f)).mean_skin for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    assert (np.diff(skin) >= 0).all()


@pytest.mark.parametrize("code", env.ENSEMBLES)
def test_6_humidity_lowers_maximum_evaporation_in_heat(code):
    limits = [
        env.max_evaporation(standard_male(), env.Environment(40.0, rh, 0.1), SKIN_TEMP,
                            env.ensemble(code))
        for rh in (10, 30, 50, 70, 90)
    ]
    assert (np.diff(limits, axis=0) < 0).all()


def test_ensemble_values_match_table_5_1():
    g = env.ensemble("G")
    assert g.insulation == pytest.approx([0.02, 2.38, 1.68, 0.15, 0.78, 0.97])
    assert g.vapour_resistance == pytest.approx([0.0, 45.3, 33.0, 4.5, 13.7, 59.3])
    assert env.ENSEMBLES == ("nude", "A", "C", "E", "G", "H")
    keys = {c.key: c for c in p.all_coefficients()}
    assert keys["clothing_insulation"].confidence is p.Confidence.DERIVED


def test_invalid_clothing_is_rejected():
    with pytest.raises(ValueError):
        env.ensemble("X")
    with pytest.raises(ValueError):
        env.Clothing(np.full(6, -0.1), np.zeros(6))


@pytest.mark.parametrize("code", ["A", "G"])
def test_energy_balance_closes_when_dressed(code):
    e = env.Environment(38.0, 40.0, 0.1, radiant_temp=45.0)
    result = simulate(standard_male(), [Phase(2 * HOUR, e, metabolism=250.0)],
                      clothing=env.ensemble(code))
    assert result.energy_balance_error <= 0.005
