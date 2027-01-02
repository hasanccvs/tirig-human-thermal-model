"""Results must not depend on the solver tolerance."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validation"))

import convergence  # noqa: E402

from tirig.core import solver  # noqa: E402


@pytest.mark.parametrize("case", convergence.CASES)
def test_default_tolerance_is_converged(case):
    loose, default = convergence.study(case, (1e-4, solver.RTOL))
    assert default.any_node < 0.001  # °C
    assert default.any_node < loose.any_node < 0.05


def test_study_leaves_the_default_tolerance_alone():
    convergence.solve("heat, man", 1e-4)
    assert solver.RTOL == solver.ATOL == 1e-6
