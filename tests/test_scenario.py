import json
from pathlib import Path

import numpy as np
import pytest

from tirig.core import parameters as p
from tirig.core.body import Person, Sex
from tirig.core.scenario import Scenario, Surroundings, assumptions, notices
from tirig.core.solver import Cancelled

MAN = Person(Sex.MALE, 25, 172, 74.4, 15)
WOMAN = Person(Sex.FEMALE, 25, 163, 60, 25)
BOY = Person(Sex.MALE, 10, 138, 32, 15)
GIRL = Person(Sex.FEMALE, 10, 138, 32, 15)
ROOM = (Surroundings(60, 29, 40, 0.1),)


def scenario(person=MAN, clothing="nude", phases=ROOM, activity=58.0):
    return Scenario(person, clothing, phases, activity)


def test_run_uses_all_phases_and_the_activity():
    phases = (Surroundings(10, 29, 40, 0.1), Surroundings(20, 40, 40, 0.1, radiant=50))
    result = scenario(phases=phases).run()
    assert result.time[-1] == 30 * 60
    assert result.metabolism[0] == pytest.approx(58.0 * result.body.total_area)


def test_activity_below_basal_runs_at_basal_and_says_so():
    s = scenario(activity=40.0)
    assert s.run().metabolism[0] == pytest.approx(s.body.total_basal_heat)
    assert "activity_below_basal" in notices(s)
    assert "activity_below_basal" not in notices(scenario())


@pytest.mark.parametrize("changes, code", [
    (dict(person=Person(Sex.MALE, 15, 165, 55, 15)), "age_unvalidated"),
    (dict(person=GIRL), "girl_unvalidated"),
    (dict(person=Person(Sex.MALE, 61, 172, 74, 20)), "age_elderly"),
    (dict(person=WOMAN), "female_shivering"),
    (dict(phases=(Surroundings(10, 9.9, 40, 0.1),)), "air_range"),
    (dict(phases=ROOM + (Surroundings(10, 50.1, 40, 0.1),)), "air_range"),
])
def test_notices(changes, code):
    assert code in notices(scenario(**changes))


@pytest.mark.parametrize("person", [MAN, BOY, Person(Sex.MALE, 60, 172, 74, 20)])
def test_no_notice_inside_the_validated_range(person):
    assert notices(scenario(person)) == []


def test_assumptions_that_affect_the_result():
    assert assumptions(scenario()) == []
    assert assumptions(scenario(clothing="E")) == []
    assert assumptions(scenario(WOMAN, "E")) == ["clothing_insulation", "clothing_vapour_resistance"]
    assert assumptions(scenario(BOY)) == [
        "child_mass_exponent", "child_sweat_factor", "child_trunk_dilation_factor"]


def test_a_run_can_be_cancelled():
    with pytest.raises(Cancelled):
        scenario().run(should_stop=lambda: True)


def test_every_table_entry_can_be_named():
    for c in p.all_coefficients():
        assert tuple(len(p.AXES[a]) for a in c.axes) == np.shape(c.values), c.key


@pytest.mark.parametrize("language", ["tr", "en"])
def test_every_coefficient_is_translated(language):
    path = Path(p.__file__).parents[1] / "i18n" / f"{language}.json"
    texts = json.loads(path.read_text(encoding="utf-8"))
    for c in p.all_coefficients():
        assert texts["coefficient"].get(c.key), c.key
        if c.confidence is p.Confidence.ASSUMED:
            assert texts["coefficient_note"].get(c.key), c.key
    for axis, names in p.AXES.items():
        assert set(names) <= set(texts["axis"][axis]), axis
