"""Everything a user chooses for one simulation, and what to tell them about it."""
import json
from dataclasses import dataclass
from functools import cached_property

from .. import __version__
from . import environment as env
from . import parameters as p
from .body import CHILD_TO_ADULT, Person, Sex, build_body
from .solver import Phase, simulate

ADULT_AGE = CHILD_TO_ADULT[1]
VALID_AIR = (17.0, 48.0)  # °C, the range the tests cover; docs/MODEL.md section 7
ELDERLY_AGE = 60
STUDY_FORMAT = "tirig/study"
# Notices that inform; all others are warnings about validity.
REMARKS = frozenset({"female_shivering", "activity_below_basal"})


@dataclass(frozen=True)
class Surroundings:
    """One row of the environment table."""

    minutes: float
    air: float              # °C
    humidity: float         # %
    velocity: float         # m/s
    radiant: float | None = None  # °C, same as air when omitted


@dataclass(frozen=True)
class Scenario:
    person: Person
    clothing: str
    surroundings: tuple[Surroundings, ...]
    activity: float  # metabolic heat, W/m²
    activity_type: str = "exercise"  # one of ACTIVITY_TYPES: where heat above basal goes

    @cached_property
    def body(self):
        return build_body(self.person)

    @property
    def metabolism(self):
        """Whole-body heat production in W, never below basal."""
        return max(self.activity * self.body.total_area, self.body.total_basal_heat)

    def run(self, should_stop=None):
        phases = [
            Phase(s.minutes * 60, env.Environment(s.air, s.humidity, s.velocity, s.radiant),
                  metabolism=self.metabolism, activity=self.activity_type)
            for s in self.surroundings
        ]
        return simulate(self.body, phases, clothing=env.ensemble(self.clothing),
                        should_stop=should_stop)


def notices(scenario):
    """Codes of the warnings and remarks that apply to a scenario."""
    person, found = scenario.person, []
    if CHILD_TO_ADULT[0] < person.age < ADULT_AGE:
        found.append("age_unvalidated")
    if person.sex is Sex.FEMALE and person.age < ADULT_AGE:
        found.append("girl_unvalidated")
    if person.age > ELDERLY_AGE:
        found.append("age_elderly")
    if any(not VALID_AIR[0] <= s.air <= VALID_AIR[1] for s in scenario.surroundings):
        found.append("air_range")
    if scenario.activity * scenario.body.total_area < scenario.body.total_basal_heat:
        found.append("activity_below_basal")
    if person.sex is Sex.FEMALE and person.age >= ADULT_AGE:
        found.append("female_shivering")
    return found


def result_notices(result):
    """Warnings that depend on the outcome. The result itself is never changed."""
    size = result.body.total_area / p.SEGMENT_AREA.values.sum()  # limits are for the standard man
    core = result.tissue[:, [p.HEAD, p.TRUNK], p.CORE].max()
    sweat = result.sweat.max() * 3.6 / float(p.LATENT_HEAT)  # W to L/h, 1 kg = 1 L
    beyond = (core > float(p.LIMIT_CORE)
              or sweat > float(p.LIMIT_SWEAT) * size
              or result.skin_blood_flow.max() > float(p.LIMIT_SKIN_FLOW) * size)
    return ["beyond_physiology"] if beyond else []


def assumptions(scenario):
    """Keys of the assumed coefficients that affect this scenario."""
    found = []
    if scenario.activity_type == "rest" and scenario.metabolism > scenario.body.total_basal_heat:
        found.append("rest_distribution")
    child = scenario.person.age < ADULT_AGE
    if child:
        found += ["child_mass_exponent", "child_sweat_factor", "child_trunk_dilation_factor"]
    # The ensembles were measured on an adult male manikin only.
    if scenario.clothing != "nude" and (child or scenario.person.sex is Sex.FEMALE):
        found += ["clothing_insulation", "clothing_vapour_resistance"]
    return found


def write_study(path, scenario):
    """Save every input as JSON."""
    person = scenario.person
    data = {
        "format": STUDY_FORMAT,
        "program_version": __version__,
        "inputs": {
            "person": {"sex": person.sex.name.lower(), "age": person.age, "height_cm": person.height,
                       "weight_kg": person.weight, "fat_percent": person.fat},
            "clothing": scenario.clothing,
            "activity_w_m2": scenario.activity,
            "activity_type": scenario.activity_type,
            "environment": [
                {"minutes": s.minutes, "air_c": s.air, "radiant_c": s.radiant,
                 "humidity_percent": s.humidity, "velocity_m_s": s.velocity}
                for s in scenario.surroundings],
        },
    }
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, indent=2)
        file.write("\n")


def _number(value, optional=False):
    if value is None and optional:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"not a number: {value!r}")
    return value


def read_study(path):
    """Load a saved study. Raises ValueError when the file is not usable."""
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        if data["format"] != STUDY_FORMAT:
            raise ValueError("not a study file")
        inputs = data["inputs"]
        person = inputs["person"]
        scenario = Scenario(
            Person(Sex[person["sex"].upper()], *(_number(person[k]) for k in (
                "age", "height_cm", "weight_kg", "fat_percent"))),
            inputs["clothing"],
            tuple(Surroundings(_number(s["minutes"]), _number(s["air_c"]),
                               _number(s["humidity_percent"]), _number(s["velocity_m_s"]),
                               _number(s["radiant_c"], optional=True)) for s in inputs["environment"]),
            _number(inputs["activity_w_m2"]),
            inputs.get("activity_type", "exercise"),  # absent from studies saved before it existed
        )
        if scenario.activity_type not in p.ACTIVITY_TYPES:
            raise ValueError(f"unknown activity type: {scenario.activity_type!r}")
        env.ensemble(scenario.clothing)
        if not scenario.surroundings or any(s.minutes <= 0 for s in scenario.surroundings):
            raise ValueError("no usable environment")
        for s in scenario.surroundings:
            env.Environment(s.air, s.humidity, s.velocity, s.radiant)
    except (KeyError, TypeError, AttributeError, UnicodeDecodeError) as error:
        raise ValueError(f"damaged study file: {error!r}") from error
    return scenario
