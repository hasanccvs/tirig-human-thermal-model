"""Heat and moisture exchange with the surroundings, bare or clothed."""
from dataclasses import dataclass

import numpy as np

from . import parameters as p

# Lewis relation converted from °C/mmHg to K/kPa.
LEWIS_K_PER_KPA = float(p.LEWIS) / p.KPA_PER_MMHG

ENSEMBLES = p.ENSEMBLES


def saturation_pressure(temperature):
    """Saturated water vapour pressure in kPa, temperature in °C."""
    a, b, c = p.SATURATION_PRESSURE.values
    return np.exp(a - b / (temperature + c))


@dataclass(frozen=True)
class Environment:
    air_temp: float              # °C
    humidity: float              # %
    velocity: float              # m/s
    radiant_temp: float | None = None  # °C, same as air when omitted

    def __post_init__(self):
        if not 0 <= self.humidity <= 100:
            raise ValueError("humidity must be between 0 and 100 %")
        if self.velocity < 0:
            raise ValueError("velocity must not be negative")

    @property
    def mean_radiant_temp(self):
        return self.air_temp if self.radiant_temp is None else self.radiant_temp

    def blend(self, other, fraction):
        """Conditions part of the way (0-1) towards another environment."""
        def mix(a, b):
            return (1 - fraction) * a + fraction * b

        radiant = None
        if self.radiant_temp is not None or other.radiant_temp is not None:
            radiant = mix(self.mean_radiant_temp, other.mean_radiant_temp)
        return Environment(mix(self.air_temp, other.air_temp), mix(self.humidity, other.humidity),
                           mix(self.velocity, other.velocity), radiant)

    @property
    def vapour_pressure(self):
        return self.humidity / 100 * float(saturation_pressure(self.air_temp))


@dataclass(frozen=True, eq=False)
class Clothing:
    """Intrinsic clothing properties per segment."""

    insulation: np.ndarray         # clo
    vapour_resistance: np.ndarray  # m²Pa/W

    def __post_init__(self):
        if np.min(self.insulation) < 0 or np.min(self.vapour_resistance) < 0:
            raise ValueError("clothing resistances must not be negative")

    @property
    def dry_resistance(self):
        """m²K/W"""
        return p.CLO * self.insulation

    @property
    def wet_resistance(self):
        """m²kPa/W"""
        return self.vapour_resistance / 1000

    @property
    def area_factor(self):
        """Clothed area over bare area."""
        return 1 + float(p.CLOTHING_AREA_SLOPE) * self.insulation


def ensemble(code):
    """One of the measured ensembles of Table 5.1."""
    if code not in ENSEMBLES:
        raise ValueError(f"unknown clothing ensemble: {code!r}")
    row = ENSEMBLES.index(code)
    return Clothing(p.CLOTHING_INSULATION.values[row], p.CLOTHING_VAPOUR_RESISTANCE.values[row])


NUDE = ensemble("nude")


def convection(body, env):
    """Convective coefficient per segment, W/(m²K)."""
    still = float(p.STILL_AIR)
    return body.hc * (max(env.velocity, still) / still) ** float(p.VELOCITY_EXPONENT)


def dry_heat_loss(body, env, skin_temp, clothing=NUDE):
    """Radiation plus convection per segment, W."""
    hc = convection(body, env)
    h = body.hr + hc
    operative = (body.hr * env.mean_radiant_temp + hc * env.air_temp) / h
    resistance = clothing.dry_resistance + 1 / (clothing.area_factor * h)
    return body.area * (skin_temp - operative) / resistance


def max_evaporation(body, env, skin_temp, clothing=NUDE):
    """Evaporation from fully wet skin per segment, W."""
    h_evap = LEWIS_K_PER_KPA * convection(body, env)
    resistance = clothing.wet_resistance + 1 / (clothing.area_factor * h_evap)
    return body.area * (saturation_pressure(skin_temp) - env.vapour_pressure) / resistance


def respiratory_loss(metabolism, vapour_pressure):
    """Respiratory heat loss in W; metabolism in W, vapour pressure in kPa."""
    gradient = float(p.EXPIRED_VAPOUR_PRESSURE) - vapour_pressure / p.KPA_PER_MMHG
    return float(p.RESPIRATION) * metabolism * gradient
