"""Compare a built man and woman with each other in three conditions.

Run from the project root: .venv/Scripts/python validation/people.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tirig.core.body import Person, Sex, build_body  # noqa: E402
from tirig.core.environment import Environment  # noqa: E402
from tirig.core.solver import Phase, simulate  # noqa: E402

PEOPLE = {
    "male": Person(Sex.MALE, 25, 172, 74.4, 15),
    "female": Person(Sex.FEMALE, 25, 163, 60, 25),
}
print("Two hours at rest, nude, 40 % humidity, 0.1 m/s, from the set points")
print(f"{'person':<8}{'air °C':>7}{'trunk core':>12}{'change':>8}{'mean skin':>11}")
for name, person in PEOPLE.items():
    body = build_body(person)
    for air in (17, 29, 43):
        result = simulate(body, [Phase(7200.0, Environment(air, 40.0, 0.1))])
        start, end = result.at(0.0), result.at(7200.0)
        print(f"{name:<8}{air:>7}{end.tissue[1, 0]:>12.2f}"
              f"{end.tissue[1, 0] - start.tissue[1, 0]:>+8.2f}{end.mean_skin:>11.2f}")
