"""Texts and number formats of the current language. No UI library here."""
import json
import logging
import math
from importlib.resources import files

LANGUAGES = ("tr", "en")
FALLBACK = "en"
_log = logging.getLogger(__name__)


def load(language):
    return json.loads(files(__package__).joinpath(f"{language}.json").read_text(encoding="utf-8"))


def _find(tree, key):
    for part in key.split("."):
        if not isinstance(tree, dict) or part not in tree:
            return None
        tree = tree[part]
    return tree if isinstance(tree, str) else None


class Translator:
    """Call it with a key to get text: ``t("person.age")``."""

    def __init__(self, language=FALLBACK):
        self._texts = {code: load(code) for code in LANGUAGES}
        self.language = language
        self.changed = []  # callables, run after the language changes

    def set_language(self, language):
        if language not in LANGUAGES:
            raise ValueError(f"unknown language: {language!r}")
        self.language = language
        for listener in list(self.changed):
            listener()

    def __call__(self, key, **values):
        text = _find(self._texts[self.language], key)
        if text is None:
            _log.warning("missing %s text: %s", self.language, key)
            text = _find(self._texts[FALLBACK], key) or key
        return text.format(**values) if values else text

    def number(self, value, digits=1, sign=False):
        text = f"{value:+.{digits}f}" if sign else f"{value:.{digits}f}"
        if float(text) == 0:
            text = text.lstrip("+-")
        return self._localise(text)

    def compact(self, value):
        """Shortest form that keeps every digit of a typed or tabulated value."""
        return self._localise(f"{value:.15g}")

    def _localise(self, text):
        text = text.replace("-", "−")
        return text.replace(".", ",") if self.language == "tr" else text

    @staticmethod
    def parse(text):
        """Read a number written with a decimal comma or point."""
        value = float(text.strip().replace("−", "-").replace(",", "."))
        if not math.isfinite(value):
            raise ValueError("not a finite number")
        return value
