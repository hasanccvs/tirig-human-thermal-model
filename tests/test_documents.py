"""The Turkish and the English model description must not drift apart."""
import re
from collections import Counter
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parents[1] / "docs"


@pytest.fixture(scope="module")
def texts():
    return [(DOCS / name).read_text(encoding="utf-8") for name in ("MODEL.md", "MODEL.en.md")]


def numbers(text):
    """Every number without its sign; decimal commas and ISO dates in the Turkish form."""
    text = re.sub(r"(20\d\d)-(\d\d)-(\d\d)", r"\3.\2.\1", text)
    return Counter(n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", text))


def tables(text):
    return re.findall(r"(?:^\|.*\n)+", text, re.MULTILINE)


def test_both_have_the_same_numbers(texts):
    turkish, english = map(numbers, texts)
    assert turkish - english == Counter() and english - turkish == Counter()


def test_every_table_has_the_same_numbers_in_the_same_order(texts):
    turkish, english = map(tables, texts)
    assert len(turkish) == len(english) > 20
    for a, b in zip(turkish, english):
        assert a.count("\n") == b.count("\n")
        for left, right in zip(a.splitlines(), b.splitlines()):
            assert left.count("|") == right.count("|")
            assert numbers(left) == numbers(right), right


def test_both_have_the_same_structure(texts):
    for pattern in (r"^#+ ", r"^```", r"^- ", r"^> ", r"^\d+\. "):
        counts = [len(re.findall(pattern, text, re.MULTILINE)) for text in texts]
        assert counts[0] == counts[1], pattern
