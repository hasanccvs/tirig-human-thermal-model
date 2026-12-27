"""A finished run and the values drawn from it."""
from dataclasses import dataclass

from . import palette
from .core.body import Sex
from .core.parameters import CORE, SEGMENTS, SKIN
from .core.results import Result
from .core.scenario import ADULT_AGE, REMARKS, Scenario


@dataclass(frozen=True)
class View:
    """What a body figure shows and on which scale."""

    mode: str = "skin"             # skin, core or difference (of the skin)
    reference: str = "set_point"   # or start; for the difference only
    low: float = palette.TEMPERATURE_RANGE[0]
    high: float = palette.TEMPERATURE_RANGE[1]
    show_values: bool = True

    @property
    def signed(self):
        return self.mode == "difference"


@dataclass(frozen=True, eq=False)
class Run:
    number: int
    scenario: Scenario
    result: Result
    notices: tuple

    @property
    def figure(self):
        person = self.scenario.person
        return "child" if person.age < ADULT_AGE else person.sex.name.lower()

    @property
    def group(self):
        """Text key of the person's group; children are named girl or boy."""
        if self.figure == "child":
            return "person.girl_child" if self.scenario.person.sex is Sex.FEMALE else "person.boy_child"
        return f"person.{self.figure}"

    @property
    def warnings(self):
        return [n for n in self.notices if n not in REMARKS]

    def name(self, t):
        s = self.scenario
        return t("compare.run_name", number=self.number, group=t(self.group),
                 age=t.compact(s.person.age), clothing=t(f"clothing.{s.clothing}"),
                 air=" → ".join(t.compact(p.air) for p in s.surroundings))


def view_values(run, time, mode, reference="set_point"):
    """Segment name -> value for a view."""
    layer = CORE if mode == "core" else SKIN
    values = run.result.at(time).tissue[:, layer]
    if mode == "difference":
        base = run.result.body.set_point if reference == "set_point" else run.result.tissue[0]
        values = values - base[:, layer]
    return dict(zip(SEGMENTS, (float(v) for v in values)))
