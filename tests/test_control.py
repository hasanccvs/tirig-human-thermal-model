import numpy as np
import pytest

from tirig.core import control
from tirig.core.body import standard_male

W = 1.163  # W per kcal/h


def errors(head_core=0.0, skin=0.0):
    e = np.zeros((6, 4))
    e[0, 0] = head_core
    e[:, 3] = skin
    return e


def test_no_signal_at_set_point():
    s = control.signals(standard_male(), errors())
    assert (s.sweat, s.dilation, s.constriction, s.shivering) == (0, 0, 0, 0)


def test_warm_signals():
    s = control.signals(standard_male(), errors(head_core=0.5, skin=1.0))
    assert s.sweat == pytest.approx((320 * 0.5 + 29) * W)
    assert s.dilation == pytest.approx((117 * 0.5 + 7.5) * W)
    assert s.constriction == 0
    assert s.shivering == 0


def test_cold_signals():
    s = control.signals(standard_male(), errors(head_core=-0.5, skin=-2.0))
    assert s.sweat == 0
    assert s.dilation == 0
    assert s.constriction == pytest.approx(5 * 2.5)
    assert s.shivering == pytest.approx(21 * 0.5 * 2.0 * W)


def test_shivering_needs_both_cold_core_and_cold_skin():
    assert control.signals(standard_male(), errors(head_core=-0.5, skin=1.0)).shivering == 0
    assert control.signals(standard_male(), errors(head_core=0.5, skin=-1.0)).shivering == 0


def test_local_skin_temperature_scales_effectors():
    body = standard_male()
    s = control.Signals(sweat=100.0, dilation=0.0, constriction=0.0, shivering=0.0)
    base = control.skin_evaporation_demand(body, s, np.zeros(6))
    assert control.skin_evaporation_demand(body, s, np.full(6, 10.0)) == pytest.approx(2 * base)
    flow = control.skin_blood_flow(body, s, np.zeros(6))
    assert control.skin_blood_flow(body, s, np.full(6, 10.0)) == pytest.approx(2 * flow)
