import logging

import pytest

from tirig.i18n.translator import Translator, load


def keys(tree, prefix=""):
    for key, value in tree.items():
        if isinstance(value, dict):
            yield from keys(value, f"{prefix}{key}.")
        else:
            yield prefix + key


def test_both_languages_have_the_same_keys():
    assert set(keys(load("tr"))) == set(keys(load("en")))


def test_placeholders_match():
    import re
    tr, en = Translator("tr"), Translator("en")
    for key in keys(load("en")):
        assert set(re.findall(r"{\w+}", tr(key))) == set(re.findall(r"{\w+}", en(key))), key


def test_switching_notifies_listeners():
    t, seen = Translator("tr"), []
    t.changed.append(lambda: seen.append(t("person.child")))
    t.set_language("en")
    assert seen == ["Child"]


def test_missing_key_falls_back_to_english_and_is_logged(caplog):
    t = Translator("tr")
    t._texts["tr"] = {}
    with caplog.at_level(logging.WARNING):
        assert t("person.child") == "Child"
    assert "person.child" in caplog.text


@pytest.mark.parametrize("language, value, digits, sign, text", [
    ("tr", 34.25, 1, False, "34,2"), ("en", 34.25, 1, False, "34.2"),
    ("tr", -0.5, 1, True, "−0,5"), ("en", 0.5, 1, True, "+0.5"), ("tr", -0.01, 1, True, "0,0"),
])
def test_numbers(language, value, digits, sign, text):
    assert Translator(language).number(value, digits, sign) == text


@pytest.mark.parametrize("text, value", [("34,2", 34.2), ("34.2", 34.2), (" 7 ", 7), ("−3", -3)])
def test_both_decimal_marks_are_read(text, value):
    assert Translator("tr").parse(text) == value


@pytest.mark.parametrize("text", ["", "abc", "1,2,3", "nan", "inf"])
def test_bad_numbers_are_rejected(text):
    with pytest.raises(ValueError):
        Translator("tr").parse(text)
