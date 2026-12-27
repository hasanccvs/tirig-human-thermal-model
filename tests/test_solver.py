import subprocess
import sys

import numpy as np
import pytest

from tirig.core.body import standard_male
from tirig.core.environment import Environment
from tirig.core.solver import Phase, simulate

NEUTRAL = Environment(29.45, 30.0, 0.1)


def test_result_covers_whole_run_and_starts_at_set_points():
    body = standard_male()
    result = simulate(body, [Phase(90.0, NEUTRAL), Phase(120.0, NEUTRAL)])
    assert result.time[0] == 0 and result.time[-1] == 210.0
    assert (np.diff(result.time) > 0).all()
    assert 90.0 in result.time
    assert result.tissue[0] == pytest.approx(body.set_point)
    assert result.tissue.shape == (len(result.time), 6, 4)


def test_can_continue_from_a_previous_state():
    body = standard_male()
    hot = Environment(45.0, 30.0, 0.1)
    whole = simulate(body, [Phase(600.0, hot), Phase(600.0, NEUTRAL)])
    first = simulate(body, [Phase(600.0, hot)])
    second = simulate(body, [Phase(600.0, NEUTRAL)], initial=first.at(600.0))
    assert second.at(600.0).tissue == pytest.approx(whole.at(1200.0).tissue, abs=1e-3)


def test_metabolism_below_basal_is_rejected():
    with pytest.raises(ValueError):
        simulate(standard_male(), [Phase(60.0, NEUTRAL, metabolism=10.0)])


def test_external_work_does_not_heat_the_body():
    body = standard_male()
    hot = simulate(body, [Phase(1800.0, NEUTRAL, metabolism=300.0)])
    working = simulate(body, [Phase(1800.0, NEUTRAL, metabolism=300.0, external_work=60.0)])
    assert working.at(1800.0).blood < hot.at(1800.0).blood
    assert working.energy_balance_error <= 0.005


@pytest.mark.parametrize("phases", [[], [Phase(0.0, NEUTRAL)]])
def test_empty_runs_are_rejected(phases):
    with pytest.raises(ValueError):
        simulate(standard_male(), phases)


def test_core_does_not_import_any_ui_library():
    code = (
        "import sys, pkgutil, importlib, tirig.core as c\n"
        "[importlib.import_module(c.__name__ + '.' + m.name) for m in pkgutil.iter_modules(c.__path__)]\n"
        "print([m for m in ('PySide6', 'pyqtgraph', 'matplotlib') if m in sys.modules])"
    )
    env_path = {"PYTHONPATH": "src"}
    import os
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                         env={**os.environ, **env_path}, check=True)
    assert out.stdout.strip() == "[]"
