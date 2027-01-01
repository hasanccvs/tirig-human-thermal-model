"""Protocols and measurements of Tests 9-11 (docs/MODEL.md section 9)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tirig.core.body import Person, Sex, build_body  # noqa: E402
from tirig.core.environment import NUDE, Environment  # noqa: E402
from tirig.core.solver import Phase, simulate  # noqa: E402

MIN = 60.0
BOY = Person(Sex.MALE, 9.6, 135, 30.4, 14.9)
MAN = Person(Sex.MALE, 22.1, 173, 66.7, 13.9)
# Measured resting heat production, W/m² (Inoue 2006, same subjects)
RESTING = {"boy": 65, "man": 54}

HEAT_MINUTES = (0, 20, 40, 60)
HEAT = {  # Inoue 2009: rectal start and end, mean skin at HEAT_MINUTES
    "boy": {"rectal": (37.54, 37.61), "skin": (33.95, 35.05, 36.3, 36.8)},
    "man": {"rectal": (37.11, 37.19), "skin": (33.9, 34.8, 35.8, 36.2)},
}
COLD = {  # Inoue 2006, at 60 min of cooling
    "boy": {"arms": 29.0, "trunk": 31.7, "feet": 28.3, "legs": 29.7, "rectal": 37.5,
            "metabolism": 76},
    "man": {"arms": 29.9, "trunk": 31.9, "feet": 28.0, "legs": 31.0, "rectal": 37.2,
            "metabolism": 63},
}
RIDER_BOY = Person(Sex.MALE, 11.5, 152.1, 42.3, 17.4)
RIDER_MAN = Person(Sex.MALE, 22.9, 174.5, 71.1, 16.7)
EXERCISE = {  # Leites 2016: person, heat production W, rectal rise, sweat mL
    "boy": (RIDER_BOY, 233.6, 0.6, 500),
    "man, per kg": (RIDER_MAN, 396.5, 0.7, 1122),
    "man, same W": (RIDER_MAN, 233.6, 0.3, 710),
}


def person_of(name):
    return BOY if name == "boy" else MAN


def heat_run(name, controls=None, activity="rest"):
    """Test 9, sitting; the ramp starts at 60 min."""
    body = build_body(person_of(name), controls)
    watts = RESTING[name] * body.total_area
    a, b = Environment(28, 40, 0.1), Environment(40, 40, 0.1)
    return simulate(body, [Phase(60 * MIN, a, watts, activity=activity),
                           Phase(50 * MIN, a, watts, end_environment=b, activity=activity),
                           Phase(10 * MIN, b, watts, activity=activity)])


def cold_run(name, controls=None, activity="rest"):
    """Test 10, sitting; the cooling starts at 70 min."""
    body = build_body(person_of(name), controls)
    watts = RESTING[name] * body.total_area
    a, b, c = (Environment(t, 40, 0.1) for t in (28, 30, 17))
    return simulate(body, [Phase(60 * MIN, a, watts, activity=activity),
                           Phase(10 * MIN, b, watts, activity=activity),
                           Phase(60 * MIN, b, watts, end_environment=c, activity=activity)])


def exercise_run(person, watts, velocity, controls=None, clothing=NUDE):
    """Test 11: 4 x 20 min cycling with 10 min rests between them."""
    body = build_body(person, controls)
    env = Environment(35, 35, velocity)
    phases = []
    for bout in range(4):
        if bout:
            phases.append(Phase(10 * MIN, env))
        phases.append(Phase(20 * MIN, env, watts, activity="exercise"))
    return simulate(body, phases, clothing=clothing)
