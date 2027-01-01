"""The simulated person: every body-dependent quantity in SI units."""
from dataclasses import dataclass, replace
from enum import Enum

import numpy as np
from scipy.optimize import brentq

from . import parameters as p
from .environment import Environment
from .solver import steady_state

NEUTRAL_HUMIDITY = 30.0  # %, still air: the conditions of the set point search


CHILD_TO_ADULT = (12, 18)  # years, linear transition of the group differences


class Sex(Enum):
    """Values are the column numbers of the sex-specific tables."""

    MALE = 0
    FEMALE = 1


@dataclass(frozen=True)
class Person:
    sex: Sex
    age: float     # years
    height: float  # cm
    weight: float  # kg
    fat: float     # % of body mass

    def __post_init__(self):
        for name, low, high in (("age", 6, 90), ("height", 100, 210),
                                ("weight", 15, 150), ("fat", 5, 50)):
            if not low <= getattr(self, name) <= high:
                raise ValueError(f"{name} must be between {low} and {high}")


@dataclass(frozen=True, eq=False)
class Body:
    """Arrays are (segment, layer) or (segment,). The segment count is free."""

    mass: np.ndarray               # kg, without the central blood
    blood_mass: float              # kg
    heat_capacity: np.ndarray      # J/K
    basal_heat: np.ndarray         # W
    basal_blood_flow: np.ndarray   # W/K, heat carried by the blood
    basal_skin_evaporation: np.ndarray  # W, per segment
    conductance: np.ndarray        # W/K, between neighbouring layers
    set_point: np.ndarray          # °C
    blood_heat_capacity: float     # J/K
    blood_set_point: float         # °C
    area: np.ndarray               # m²
    hr: np.ndarray                 # W/(m²K)
    hc: np.ndarray                 # W/(m²K), still air

    skin_sensitivity: np.ndarray
    sweat_distribution: np.ndarray
    dilation_distribution: np.ndarray
    constriction_distribution: np.ndarray
    work_distribution: np.ndarray
    shiver_distribution: np.ndarray

    sweat_core_gain: float         # W/K
    sweat_skin_gain: float         # W/K
    dilation_core_gain: float      # W/K per K
    dilation_skin_gain: float      # W/K per K
    constriction_gain: float       # 1/K
    shiver_gain: float             # W/K²
    neutral_air_temp: float | None = None  # °C, found by the set point search

    @property
    def total_area(self):
        return float(self.area.sum())

    @property
    def total_basal_heat(self):
        return float(self.basal_heat.sum())

    @property
    def rest_distribution(self):
        """Where heat above basal goes at rest: the regions' shares of basal heat."""
        return self.basal_heat.sum(axis=1) / self.total_basal_heat

    def extra_heat_distribution(self, activity_type):
        return self.rest_distribution if activity_type == "rest" else self.work_distribution

    @property
    def layer_radii(self):
        """Outer radius of each layer (segment, layer) in m."""
        return np.sqrt(_cylinders(_with_blood(self.mass, self.blood_mass), self.area)[1])


def standard_male():
    """Stolwijk's standard man: 172 cm, 74.4 kg, 15 % fat."""
    w = p.W_PER_KCAL_H
    return Body(
        mass=p.MASS.values,
        blood_mass=float(p.BLOOD_MASS),
        heat_capacity=p.HEAT_CAPACITY.values * p.J_PER_KCAL,
        basal_heat=p.BASAL_HEAT.values * w,
        basal_blood_flow=p.BASAL_BLOOD_FLOW.values * w,
        basal_skin_evaporation=p.BASAL_EVAPORATION.values[:, p.SKIN] * w,
        conductance=p.CONDUCTANCE.values * w,
        set_point=p.SET_POINT.values,
        blood_heat_capacity=float(p.BLOOD_HEAT_CAPACITY) * p.J_PER_KCAL,
        blood_set_point=float(p.BLOOD_SET_POINT),
        area=p.SEGMENT_AREA.values,
        hr=p.RADIATION.values * w,
        hc=p.CONVECTION.values * w,
        skin_sensitivity=p.SKIN_SENSITIVITY.values,
        sweat_distribution=p.SWEAT_DISTRIBUTION.values,
        dilation_distribution=p.DILATION_DISTRIBUTION.values,
        constriction_distribution=p.CONSTRICTION_DISTRIBUTION.values,
        work_distribution=p.WORK_DISTRIBUTION.values,
        shiver_distribution=p.SHIVER_DISTRIBUTION.values,
        sweat_core_gain=float(p.SWEAT_CORE_GAIN) * w,
        sweat_skin_gain=float(p.SWEAT_SKIN_GAIN) * w,
        dilation_core_gain=float(p.DILATION_CORE_GAIN) * w,
        dilation_skin_gain=float(p.DILATION_SKIN_GAIN) * w,
        constriction_gain=float(p.CONSTRICTION_GAIN),
        shiver_gain=float(p.SHIVER_GAIN) * w,
    )


@dataclass(frozen=True)
class Controls:
    """Group multipliers on the standard man's controller."""

    sweat: float
    trunk_dilation: float


def group_controls(person):
    """Multipliers for a person; 12-18 years fades from child to adult."""
    child = float(p.CHILD_SWEAT_FACTOR), float(p.CHILD_TRUNK_DILATION_FACTOR)
    adult = float(p.FEMALE_SWEAT_FACTOR) if person.sex is Sex.FEMALE else 1.0, 1.0
    return Controls(*(float(np.interp(person.age, CHILD_TO_ADULT, pair))
                      for pair in zip(child, adult)))


def _surface_area(person):
    a, b, c = p.DUBOIS.values
    return a * person.height ** b * person.weight ** c


def _child_ratio(age):
    """Child-to-adult ratio of each segment's area share."""
    ages, head, legs = p.CHILD_SHARE.values
    ratio = np.ones(len(p.SEGMENTS))
    ratio[p.HEAD] = np.interp(age, ages, head) / head[-1]
    ratio[p.LEGS] = np.interp(age, ages, legs) / legs[-1]
    return ratio


def _shares(person):
    """Fractions of total area and total mass per segment."""
    if person.age < 18:
        ratio = _child_ratio(person.age)
        area = p.AREA_SHARE.values[:, Sex.MALE.value] * ratio
        mass = p.MALE_MASS_SHARE.values * ratio ** float(p.CHILD_MASS_EXPONENT)
    else:
        area = p.AREA_SHARE.values[:, person.sex.value]
        mass = p.MALE_MASS_SHARE.values
        if person.sex is Sex.FEMALE:
            mass = mass * p.FEMALE_TO_MALE_VOLUME.values
    return area / area.sum(), mass / mass.sum()


def _with_blood(mass, blood_mass):
    """Layer masses with the central blood counted in the trunk core."""
    mass = mass.copy()
    mass[p.TRUNK, p.CORE] += blood_mass
    return mass


def _layer_masses(person, segment_mass):
    """Split segments into layers; central blood is still in the trunk core."""
    standard = _with_blood(p.MASS.values, float(p.BLOOD_MASS))
    standard_fat = standard[:, p.FAT]
    fat = person.weight * person.fat / 100 * standard_fat / standard_fat.sum()
    lean_parts = standard.copy()
    lean_parts[:, p.FAT] = 0
    lean = lean_parts / lean_parts.sum(axis=1, keepdims=True)
    mass = lean * (segment_mass - fat)[:, None]
    mass[:, p.FAT] = fat
    return mass


def _cylinders(mass, area):
    """Length (m) and squared outer layer radii (m²) of the segment cylinders.

    ``mass`` includes the central blood; 1 kg is taken as 1 litre.
    """
    volume = mass / 1000
    length = area ** 2 / (4 * np.pi * volume.sum(axis=1))
    return length, np.cumsum(volume, axis=1) / (np.pi * length[:, None])


def _geometry_factor(mass, area):
    """Conductance per unit conductivity between layers of a cylinder (m)."""
    length, outer2 = _cylinders(mass, area)
    inner2 = np.hstack([np.zeros((len(area), 1)), outer2[:, :-1]])
    middle = np.sqrt((inner2 + outer2) / 2)
    a, b = middle[:, :-1], middle[:, 1:]
    return 2 * np.pi * length[:, None] * (a + b) / 2 / (b - a)


def _basal_metabolism(person):
    """Whole-body basal heat, W."""
    band = np.searchsorted(p.BASAL_METABOLISM_BAND_STARTS, person.age, side="right") - 1
    a, b = p.BASAL_METABOLISM.values[band, person.sex.value]
    return (a * person.weight + b) / 24 * p.W_PER_KCAL_H


def _head_target(person):
    adult = p.HEAD_TARGET_FEMALE if person.sex is Sex.FEMALE else p.HEAD_TARGET_MALE
    return float(np.interp(person.age, CHILD_TO_ADULT, [float(p.HEAD_TARGET_CHILD), float(adult)]))


def _with_set_points(body, head_target):
    """Find the air temperature at which the uncontrolled body is neutral."""
    def state(air):
        return steady_state(body, Environment(air, NEUTRAL_HUMIDITY, 0.1), control=False)

    air = brentq(lambda t: state(t).tissue[p.HEAD, p.CORE] - head_target, -30.0, 60.0, xtol=1e-6)
    neutral = state(air)
    return replace(body, set_point=neutral.tissue, blood_set_point=neutral.blood,
                   neutral_air_temp=air)


def build_body(person, controls=None):
    """Scale the standard man to a person (docs/MODEL.md section 6).

    ``controls`` overrides the group multipliers, for tuning and sensitivity.
    """
    controls = controls or group_controls(person)
    standard = standard_male()
    area_share, mass_share = _shares(person)
    area = area_share * _surface_area(person)
    full_mass = _layer_masses(person, mass_share * person.weight)

    standard_full = _with_blood(standard.mass, standard.blood_mass)
    blood_ratio = person.weight / float(p.STANDARD_WEIGHT)
    blood_mass = standard.blood_mass * blood_ratio
    mass = _with_blood(full_mass, -blood_mass)

    mass_ratio = mass / standard.mass
    area_ratio = area / standard.area
    basal_heat = standard.basal_heat * mass_ratio
    basal_heat *= _basal_metabolism(person) / basal_heat.sum()
    blood_flow = standard.basal_blood_flow * basal_heat / standard.basal_heat
    blood_flow[:, p.SKIN] = standard.basal_blood_flow[:, p.SKIN] * area_ratio
    geometry = (_geometry_factor(full_mass, area)
                / _geometry_factor(standard_full, standard.area))

    gain = area.sum() / standard.total_area
    sweat_gain = gain * controls.sweat
    dilation = standard.dilation_distribution.copy()
    dilation[p.TRUNK] *= controls.trunk_dilation
    body = replace(
        standard,
        mass=mass,
        blood_mass=blood_mass,
        heat_capacity=standard.heat_capacity * mass_ratio,
        blood_heat_capacity=standard.blood_heat_capacity * blood_ratio,
        basal_heat=basal_heat,
        basal_blood_flow=blood_flow,
        basal_skin_evaporation=standard.basal_skin_evaporation * area_ratio,
        conductance=standard.conductance * geometry,
        area=area,
        dilation_distribution=dilation,
        sweat_core_gain=standard.sweat_core_gain * sweat_gain,
        sweat_skin_gain=standard.sweat_skin_gain * sweat_gain,
        dilation_core_gain=standard.dilation_core_gain * gain,
        dilation_skin_gain=standard.dilation_skin_gain * gain,
        shiver_gain=standard.shiver_gain * gain,
    )
    return _with_set_points(body, _head_target(person))
