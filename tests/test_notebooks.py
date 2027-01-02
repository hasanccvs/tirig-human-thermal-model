"""The example notebooks are stored with their outputs. GitHub Actions runs them."""
import json
from pathlib import Path

import pytest

NOTEBOOKS = sorted((Path(__file__).resolve().parents[1] / "examples" / "notebooks").glob("*.ipynb"))


def test_both_examples_are_there():
    assert [n.stem for n in NOTEBOOKS] == ["gagnon_2013", "man_and_boy_at_40C"]


@pytest.mark.parametrize("path", NOTEBOOKS, ids=lambda p: p.stem)
def test_notebook_is_stored_as_run_from_top_to_bottom(path):
    text = path.read_text(encoding="utf-8")
    code = [c for c in json.loads(text)["cells"] if c["cell_type"] == "code"]
    assert [c["execution_count"] for c in code] == list(range(1, len(code) + 1))
    outputs = [o for c in code for o in c["outputs"]]
    assert any("image/png" in o.get("data", {}) for o in outputs)
    assert not any(o["output_type"] == "error" or o.get("name") == "stderr" for o in outputs)
    assert "Users" not in text and "/home/" not in text  # no path of the machine that ran it
