import numpy as np
import pytest

from tirig.core import environment as env
from tirig.core.body import standard_male


def test_saturation_pressure_matches_steam_table():
    # Steam table values in kPa at 20, 30 and 40 degC.
    assert env.saturation_pressure(np.array([20.0, 30.0, 40.0])) == pytest.approx(
        [2.339, 4.247, 7.385], rel=2e-3
    )


def test_velocity_below_still_air_is_treated_as_still_air():
    body = standard_male()
    still = env.convection(body, env.Environment(25.0, 30.0, 0.1))
    assert env.convection(body, env.Environment(25.0, 30.0, 0.0)) == pytest.approx(still)


def test_convection_doubles_when_velocity_quadruples():
    body = standard_male()
    still = env.convection(body, env.Environment(25.0, 30.0, 0.1))
    assert env.convection(body, env.Environment(25.0, 30.0, 0.4)) == pytest.approx(2 * still)


def test_no_dry_loss_when_everything_is_at_skin_temperature():
    body = standard_male()
    loss = env.dry_heat_loss(body, env.Environment(34.0, 30.0, 0.1), np.full(6, 34.0))
    assert loss == pytest.approx(np.zeros(6))


def test_radiant_temperature_is_separate_from_air_temperature():
    body = standard_male()
    skin = np.full(6, 34.0)
    loss = env.dry_heat_loss(body, env.Environment(34.0, 30.0, 0.1, radiant_temp=24.0), skin)
    assert loss == pytest.approx(body.area * body.hr * 10.0)


@pytest.mark.parametrize("kwargs", [dict(humidity=-1.0), dict(humidity=101.0), dict(velocity=-0.1)])
def test_invalid_environment_is_rejected(kwargs):
    with pytest.raises(ValueError):
        env.Environment(**{"air_temp": 25.0, "humidity": 40.0, "velocity": 0.1, **kwargs})


def test_respiratory_loss_formula():
    # 0.0023 * 100 kcal/h * (44 - 14 mmHg) = 6.9 kcal/h
    assert env.respiratory_loss(100 * 1.163, 14 * 0.1333224) == pytest.approx(6.9 * 1.163, rel=1e-5)
