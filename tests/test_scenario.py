import json
import re
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from tirig.core import parameters as p
from tirig.core.body import Person, Sex
from tirig.core.scenario import (VALID_AIR, Scenario, Surroundings, assumptions, notices,
                                 result_notices)
from tirig.core.solver import Cancelled

MAN = Person(Sex.MALE, 25, 172, 74.4, 15)
WOMAN = Person(Sex.FEMALE, 25, 163, 60, 25)
BOY = Person(Sex.MALE, 10, 138, 32, 15)
GIRL = Person(Sex.FEMALE, 10, 138, 32, 15)
ROOM = (Surroundings(60, 29, 40, 0.1),)


def scenario(person=MAN, clothing="nude", phases=ROOM, activity=58.0, **more):
    return Scenario(person, clothing, phases, activity, **more)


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
    (dict(phases=(Surroundings(10, 16.9, 40, 0.1),)), "air_range"),
    (dict(phases=ROOM + (Surroundings(10, 48.1, 40, 0.1),)), "air_range"),
])
def test_notices(changes, code):
    assert code in notices(scenario(**changes))


@pytest.mark.parametrize("person", [MAN, BOY, Person(Sex.MALE, 60, 172, 74, 20)])
def test_no_notice_inside_the_validated_range(person):
    assert notices(scenario(person)) == []


@pytest.mark.parametrize("air", [17, 48])
def test_the_ends_of_the_tested_air_range_give_no_warning(air):
    assert notices(scenario(phases=(Surroundings(10, air, 40, 0.1),))) == []


def test_every_document_states_the_same_air_range():
    root = Path(p.__file__).parents[3]
    low, high = (f"{v:g}" for v in VALID_AIR)
    for name in ("README.md", "README.tr.md", "docs/MODEL.md",
                 "src/tirig/i18n/tr.json", "src/tirig/i18n/en.json"):
        text = (root / name).read_text(encoding="utf-8")
        assert re.search(rf"{low}(-| to ){high} °C", text), name
        assert not re.search(r"10(-| to )50 °C", text), name


@pytest.mark.parametrize("person", [MAN, WOMAN, BOY])
def test_impossible_heat_is_reported_but_not_clipped(person):
    result = scenario(person, phases=(Surroundings(60, 50, 100, 0.1),)).run()
    assert result_notices(result) == ["beyond_physiology"]
    assert result.tissue[-1, 0, 0] > 45  # the model's own answer stays visible


def test_extreme_run_keeps_the_known_value():
    result = scenario(phases=(Surroundings(60, 50, 100, 0.1),)).run()
    assert result.tissue[:, :2, 0].max() == pytest.approx(46.39, abs=0.05)


@pytest.mark.parametrize("air, humidity", [(17, 40), (29, 40), (40, 40), (48, 30)])
@pytest.mark.parametrize("person", [MAN, WOMAN, BOY])
def test_tested_conditions_stay_inside_the_limits(person, air, humidity):
    assert result_notices(scenario(person, phases=(Surroundings(120, air, humidity, 0.1),)).run()) == []


def test_each_limit_is_checked_on_its_own_and_scales_with_area():
    result = scenario(BOY).run()
    size = result.body.total_area / 1.8877
    hot = np.array(result.tissue)
    hot[-1, 1, 0] = 42.1
    watts = 3.7 * size * 1048 * 2326 / 3600  # L/h to W
    assert result_notices(replace(result, tissue=hot)) == ["beyond_physiology"]
    for name, limit in (("sweat", watts), ("skin_blood_flow", 8 * 60 * size)):
        series = np.zeros(len(result.time))
        for factor, expected in ((0.99, []), (1.01, ["beyond_physiology"])):
            series[3] = limit * factor
            assert result_notices(replace(result, **{name: series.copy()})) == expected, name


def test_assumptions_that_affect_the_result():
    assert assumptions(scenario()) == []
    assert assumptions(scenario(clothing="E")) == []
    assert assumptions(scenario(WOMAN, "E")) == ["clothing_insulation", "clothing_vapour_resistance"]
    assert assumptions(scenario(BOY)) == [
        "child_mass_exponent", "child_sweat_factor", "child_trunk_dilation_factor"]


def test_the_rest_distribution_is_listed_when_it_matters():
    assert assumptions(scenario(activity_type="rest")) == ["rest_distribution"]
    assert assumptions(scenario(activity=40.0, activity_type="rest")) == []  # nothing above basal
    assert assumptions(scenario(BOY, activity_type="rest"))[0] == "rest_distribution"


def test_the_activity_type_reaches_every_phase():
    phases = (Surroundings(30, 29, 40, 0.1), Surroundings(30, 20, 40, 0.1))
    heat = 120.0
    rest, exercise, plain = (scenario(phases=phases, activity=heat, **kind).run().tissue for kind in (
        dict(activity_type="rest"), dict(activity_type="exercise"), {}))
    assert (plain == exercise).all()
    for minute in (30, 60):
        assert exercise[minute, 4, 1] - rest[minute, 4, 1] > 0.3


def test_unknown_activity_type_is_rejected():
    with pytest.raises(ValueError):
        scenario(activity_type="swimming").run()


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
