"""File outputs: criteria 5 and 6 of docs/ARAYUZ.md section 8."""
import csv
import json
import re
import xml.etree.ElementTree as ET
from dataclasses import replace

import numpy as np
import pytest

pytest.importorskip("matplotlib")
from PIL import Image  # noqa: E402

from tirig import __version__, export  # noqa: E402
from tirig.core.body import Person, Sex  # noqa: E402
from tirig.core.results import write_csv  # noqa: E402
from tirig.core.scenario import (Scenario, Surroundings, notices, read_study,  # noqa: E402
                                  result_notices,
                                               write_study)
from tirig.i18n.translator import Translator  # noqa: E402
from tirig.run import Run, View  # noqa: E402

GIRL = Scenario(Person(Sex.FEMALE, 10, 138, 32.5, 15), "E",
                (Surroundings(20, 29, 40, 0.1), Surroundings(30.5, 45, 40, 0.1, radiant=55)), 58.0, "rest")


@pytest.fixture(scope="module")
def run():
    return Run(1, GIRL, GIRL.run(), tuple(notices(GIRL)))


@pytest.fixture(params=["tr", "en"])
def t(request):
    return Translator(request.param)


def svg_text(path):
    return " ".join(e.text or "" for e in ET.parse(path).iter() if e.tag.endswith("text"))


def test_study_round_trip_gives_the_same_result(tmp_path, run):
    write_study(tmp_path / "s.json", GIRL)
    loaded = read_study(tmp_path / "s.json")
    assert loaded == GIRL
    assert (loaded.run().tissue == run.result.tissue).all()
    assert json.loads((tmp_path / "s.json").read_text(encoding="utf-8"))["program_version"] == __version__


def test_a_study_from_before_the_activity_type_keeps_its_result(tmp_path):
    path = tmp_path / "s.json"
    write_study(path, GIRL)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["inputs"].pop("activity_type") == "rest"
    path.write_text(json.dumps(data), encoding="utf-8")
    old = read_study(path)
    assert old.activity_type == "exercise"
    assert old == replace(GIRL, activity_type="exercise")


@pytest.mark.parametrize("kind, tr, en", [
    ("rest", "oturma/dinlenme", "sitting/rest"), ("exercise", "egzersiz (bisiklet)", "exercise (cycling)")])
def test_figures_name_the_activity(tmp_path, run, kind, tr, en):
    shown = replace(run, scenario=replace(GIRL, activity_type=kind))
    for language, text in (("tr", tr), ("en", en)):
        export.body_image(tmp_path / "b.svg", shown, 600, View(), Translator(language))
        assert text in svg_text(tmp_path / "b.svg")


@pytest.mark.parametrize("text", [
    "", "[]", "{}", '{"format": "other"}',
    lambda d: d["inputs"]["person"].update(age=3),
    lambda d: d["inputs"]["person"].update(sex="x"),
    lambda d: d["inputs"].update(clothing="Z"),
    lambda d: d["inputs"].update(environment=[]),
    lambda d: d["inputs"].update(activity_w_m2="58"),
    lambda d: d["inputs"].update(activity_type="swimming"),
    lambda d: d["inputs"].update(activity_type=None),
    lambda d: d["inputs"]["environment"][0].pop("air_c"),
    lambda d: d["inputs"]["environment"][0].update(humidity_percent=140),
])
def test_damaged_studies_are_refused(tmp_path, text):
    path = tmp_path / "s.json"
    if callable(text):
        write_study(path, GIRL)
        data = json.loads(path.read_text(encoding="utf-8"))
        text(data)
        text = json.dumps(data)
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        read_study(path)


def test_csv_has_every_node_for_every_minute(tmp_path, run):
    path = tmp_path / "r.csv"
    write_csv(path, run.result)
    first, *lines = path.read_text(encoding="utf-8").splitlines()
    assert first.startswith("#") and __version__ in first
    rows = list(csv.DictReader(lines))
    nodes = [c for c in rows[0] if re.fullmatch(r"(?!mean)\w+_(core|muscle|fat|skin)_C", c)]
    assert len(nodes) == 24 and "central_blood_C" in rows[0]
    assert [float(r["time_min"]) for r in rows] == [*range(51), 50.5]
    state = run.result.at(30 * 60)
    assert float(rows[30]["trunk_core_C"]) == pytest.approx(state.tissue[1, 0], abs=1e-3)
    assert float(rows[30]["mean_skin_C"]) == pytest.approx(state.mean_skin, abs=1e-3)
    assert float(rows[-1]["metabolic_heat_W_m2"]) == pytest.approx(
        run.result.metabolism[-1] / run.result.body.total_area, abs=0.01)


@pytest.mark.parametrize("mode", ["skin", "core", "difference"])
def test_body_png_is_300_dpi(tmp_path, run, t, mode):
    view = View(mode, "set_point", *((-5, 5) if mode == "difference" else (20, 40)))
    export.body_image(tmp_path / "b.png", run, 1800, view, t)
    with Image.open(tmp_path / "b.png") as image:
        assert image.info["dpi"][0] == pytest.approx(300, abs=0.5)
        assert image.width > 1000


def test_body_svg_names_time_conditions_and_warning(tmp_path, run, t):
    export.body_image(tmp_path / "b.svg", run, 1800, View(), t)
    text = svg_text(tmp_path / "b.svg")
    for part in (t("figure.moment", minute="30"), t("figure.skin"), t("warning.girl_unvalidated"),
                 t("clothing.E"), t("figure.scale"), t.number(run.result.at(1800).tissue[1, 3])):
        assert part in text, part
    assert "55 °C" in text  # radiant temperature that differs from the air


def test_sequence_shows_every_chosen_moment(tmp_path, run, t):
    export.sequence(tmp_path / "s.svg", run, [0, 600, 1200, 3030], View(), t)
    text = svg_text(tmp_path / "s.svg")
    for minute in (0, 10, 20, 50.5):
        assert t("figure.moment", minute=t.compact(minute)) in text
    with pytest.raises(ValueError):
        export.sequence(tmp_path / "x.png", run, [0, 600, 1200], View(), t)


def test_animation_covers_the_chosen_period(tmp_path, run, t):
    export.animation(tmp_path / "a.gif", run, View(), t, start=600, end=3000, minutes_per_second=10)
    with Image.open(tmp_path / "a.gif") as image:
        assert image.n_frames == 4 * export.FRAMES_PER_SECOND + 1
        assert image.info["duration"] == 1000 // export.FRAMES_PER_SECOND
        frames = []
        for i in (0, image.n_frames - 1):
            image.seek(i)
            frames.append(np.asarray(image.convert("RGB")).astype(int))
    assert np.abs(frames[0] - frames[1]).max() > 20


def test_too_long_animations_are_refused(tmp_path, run, t):
    with pytest.raises(ValueError):
        export.animation(tmp_path / "a.gif", run, View(), t, 0, 3000, minutes_per_second=0.5)


def test_chart_names_axes_and_units(tmp_path, run, t):
    export.chart(tmp_path / "c.svg", run, "legs", t)
    text = svg_text(tmp_path / "c.svg")
    for key in ("result.chart_time", "result.chart_temperature", "axis.segment.legs", "axis.layer.core",
                "warning.girl_unvalidated"):
        assert t(key) in text, key
    export.chart(tmp_path / "c.png", run, "legs", t)
    with Image.open(tmp_path / "c.png") as image:
        assert image.info["dpi"][0] == pytest.approx(300, abs=0.5)


def test_impossible_result_is_marked_on_the_figure(tmp_path, t):
    s = Scenario(Person(Sex.MALE, 25, 172, 74.4, 15), "nude", (Surroundings(60, 50, 100, 0.1),), 58.0)
    result = s.run()
    hot = Run(1, s, result, (*result_notices(result), *notices(s)))
    export.body_image(tmp_path / "x.svg", hot, 3600, View(), t)
    assert t("warning.beyond_physiology") in svg_text(tmp_path / "x.svg")


@pytest.mark.parametrize("sex, tr, en", [(Sex.FEMALE, "Kız çocuk", "Girl"), (Sex.MALE, "Erkek çocuk", "Boy")])
def test_child_runs_say_girl_or_boy(tmp_path, run, sex, tr, en):
    s = replace(GIRL, person=replace(GIRL.person, sex=sex))
    child = Run(1, s, run.result, ())
    for code, word, plain in (("tr", tr, {"Kız çocuk": "kiz-cocuk", "Erkek çocuk": "erkek-cocuk"}[tr]),
                              ("en", en, en.lower())):
        t = Translator(code)
        assert word in child.name(t)
        assert f"_{plain}_" in export.file_name("body", child, t, 1800, "png")
        export.body_image(tmp_path / f"{code}.svg", child, 1800, View(), t)
        assert word in svg_text(tmp_path / f"{code}.svg")


def test_file_names_follow_the_language(run):
    tr, en = (export.file_name("body", run, Translator(c), 1800, "png") for c in ("tr", "en"))
    assert tr != en and tr.endswith(".png")
    assert re.fullmatch(r"[a-z0-9_-]+\.png", tr) and re.fullmatch(r"[a-z0-9_-]+\.png", en)
