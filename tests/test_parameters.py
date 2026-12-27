"""Test 1 of docs/MODEL.md section 9: control totals of the published tables."""
import numpy as np
import pytest

from tirig.core import parameters as p


@pytest.mark.parametrize(
    "table, total",
    [
        (p.HEAT_CAPACITY, 59.17),
        (p.BASAL_HEAT, 74.45),
        (p.BASAL_EVAPORATION, 18.00),
        (p.BASAL_BLOOD_FLOW, 285.13),
    ],
)
def test_node_table_totals(table, total):
    blood = p.BLOOD_HEAT_CAPACITY.values if table is p.HEAT_CAPACITY else 0.0
    assert table.values.sum() + blood == pytest.approx(total, abs=0.005)


def test_skin_blood_flow_total():
    assert p.BASAL_BLOOD_FLOW.values[:, p.SKIN].sum() == pytest.approx(11.89, abs=0.005)


@pytest.mark.parametrize(
    "table, total",
    [
        (p.SKIN_SENSITIVITY, 1.0),
        (p.SWEAT_DISTRIBUTION, 1.0),
        (p.DILATION_DISTRIBUTION, 1.0),
        (p.CONSTRICTION_DISTRIBUTION, 1.0),
        (p.WORK_DISTRIBUTION, 1.0),
        (p.SHIVER_DISTRIBUTION, 0.99),  # printed this way in the source
    ],
)
def test_distribution_totals(table, total):
    assert table.values.sum() == pytest.approx(total, abs=1e-9)


def test_standard_area():
    assert p.SEGMENT_AREA.values.sum() == pytest.approx(1.8877, abs=1e-4)


def test_every_coefficient_has_source_and_confidence():
    coefficients = p.all_coefficients()
    assert len(coefficients) > 20
    assert all(c.source and c.unit for c in coefficients)
    assert all(isinstance(c.confidence, p.Confidence) for c in coefficients)
    assert len({c.key for c in coefficients}) == len(coefficients)


def test_tables_are_read_only():
    with pytest.raises(ValueError):
        p.HEAT_CAPACITY.values[0, 0] = 1.0


def test_leg_fat_set_point_is_flagged_as_derived():
    assert p.SET_POINT.confidence_of((4, p.FAT)) is p.Confidence.DERIVED
    assert p.SET_POINT.confidence_of((0, p.CORE)) is p.Confidence.PUBLISHED
    assert np.isclose(p.SET_POINT.values[4, p.FAT], 34.31)
