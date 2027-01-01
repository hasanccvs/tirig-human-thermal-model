"""Published coefficient tables, each with its source and confidence level.

Values keep the units of the source (mostly kcal, h) so they can be compared
with it directly. Conversion to SI happens once, in ``body.py``.
Rows are segments, columns are layers. See docs/MODEL.md sections 3 and 4.
"""
from dataclasses import dataclass, field
from enum import Enum

import numpy as np

W_PER_KCAL_H = 1.163
J_PER_KCAL = 4186.8
KPA_PER_MMHG = 0.1333224

SEGMENTS = ("head", "trunk", "arms", "hands", "legs", "feet")
LAYERS = ("core", "muscle", "fat", "skin")
CORE, MUSCLE, FAT, SKIN = range(4)
HEAD, TRUNK, LEGS = 0, 1, 4
ENSEMBLES = ("nude", "A", "C", "E", "G", "H")
ACTIVITY_TYPES = ("rest", "exercise")  # exercise is cycling
BASAL_METABOLISM_BANDS = ("3-10", "10-18", "18-30", "30-60", "60+")

# Names of table rows and columns, in order.
AXES = {
    "segment": SEGMENTS,
    "layer": LAYERS,
    "boundary": ("core_muscle", "muscle_fat", "fat_skin"),
    "ensemble": ENSEMBLES,
    "sex": ("male", "female"),
    "age_band": BASAL_METABOLISM_BANDS,
    "line": ("a", "b"),
    "power_law": ("a", "b", "c"),
    "antoine": ("a", "b", "c"),
    "child_share": ("age", "head_neck", "legs"),
    "child_age": ("age_1", "age_2", "age_3", "age_4"),
}


class Confidence(Enum):
    PUBLISHED = "published"
    DERIVED = "derived"
    READ_FROM_GRAPH = "read_from_graph"
    ASSUMED = "assumed"


STOLWIJK_1971 = "Stolwijk 1971, NASA CR-1855"
GORDON_1976 = "Gordon et al. 1976, IEEE Trans Biomed Eng 23(6):434-444"
NOMOTO_2020 = "Nomoto et al. 2020, Jpn Archit Rev 3(1), Eq. 9"

_REGISTRY = []


@dataclass(frozen=True, eq=False)
class Coefficient:
    """A scalar or table, with provenance. Registers itself for display."""

    key: str
    values: np.ndarray
    unit: str
    source: str = STOLWIJK_1971
    confidence: Confidence = Confidence.PUBLISHED
    # Index -> confidence, for single entries that differ from the table.
    exceptions: dict = field(default_factory=dict)
    # Names of the dimensions, keys of AXES, for display.
    axes: tuple = ()

    def __post_init__(self):
        values = np.array(self.values, dtype=float)
        values.setflags(write=False)
        object.__setattr__(self, "values", values)
        _REGISTRY.append(self)

    def __float__(self):
        return float(self.values)

    def confidence_of(self, index):
        return self.exceptions.get(index, self.confidence)


def all_coefficients():
    return tuple(_REGISTRY)


# --- Table 3.1: nodes (columns: core, muscle, fat, skin) ---------------------

MASS = Coefficient("mass", [
    [3.01, 0.37, 0.37, 0.27],
    [12.18, 17.90, 7.07, 1.35],
    [2.25, 3.37, 0.97, 0.48],
    [0.26, 0.07, 0.15, 0.19],
    [6.94, 10.19, 2.38, 1.20],
    [0.43, 0.07, 0.22, 0.24],
], "kg",
    axes=("segment", "layer"))

HEAT_CAPACITY = Coefficient("heat_capacity", [
    [2.22, 0.33, 0.22, 0.24],
    [9.82, 16.15, 4.25, 1.21],
    [1.41, 3.04, 0.58, 0.43],
    [0.14, 0.06, 0.09, 0.17],
    [4.24, 9.17, 1.43, 1.08],
    [0.23, 0.06, 0.13, 0.22],
], "kcal/°C",
    axes=("segment", "layer"))

BASAL_HEAT = Coefficient("basal_heat", [
    [12.84, 0.10, 0.11, 0.08],
    [45.38, 5.00, 2.13, 0.40],
    [0.70, 0.95, 0.17, 0.13],
    [0.08, 0.20, 0.03, 0.05],
    [2.23, 2.86, 0.43, 0.32],
    [0.13, 0.02, 0.04, 0.07],
], "kcal/h",
    axes=("segment", "layer"))

# The trunk core entry is respiratory loss. The solver replaces it with the
# respiration formula, so it must never be added on top of that.
BASAL_EVAPORATION = Coefficient("basal_evaporation", [
    [0, 0, 0, 0.63],
    [9.00, 0, 0, 3.25],
    [0, 0, 0, 1.20],
    [0, 0, 0, 0.45],
    [0, 0, 0, 2.85],
    [0, 0, 0, 0.62],
], "kcal/h",
    axes=("segment", "layer"))

BASAL_BLOOD_FLOW = Coefficient("basal_blood_flow", [
    [45.00, 0.12, 0.13, 1.44],
    [210.00, 6.00, 2.56, 2.10],
    [0.84, 1.14, 0.20, 0.50],
    [0.10, 0.24, 0.04, 2.00],
    [2.69, 3.43, 0.52, 2.85],
    [0.16, 0.02, 0.05, 3.00],
], "L/h",
    axes=("segment", "layer"))

# Leg fat is printed as 35.31 in the source; the heat balance gives 34.3.
SET_POINT = Coefficient("set_point", [
    [36.96, 35.07, 34.81, 34.58],
    [36.89, 36.28, 34.53, 33.62],
    [35.53, 34.12, 33.59, 33.25],
    [35.41, 35.38, 35.30, 35.22],
    [35.81, 35.30, 34.31, 34.10],
    [35.14, 35.03, 35.11, 35.04],
], "°C", exceptions={(4, FAT): Confidence.DERIVED},
    axes=("segment", "layer"))

BLOOD_MASS = Coefficient("blood_mass", 2.50, "kg")
BLOOD_HEAT_CAPACITY = Coefficient("blood_heat_capacity", 2.25, "kcal/°C")
BLOOD_SET_POINT = Coefficient("blood_set_point", 36.71, "°C")

# --- Table 3.2: segments -----------------------------------------------------

# Columns: core-muscle, muscle-fat, fat-skin.
CONDUCTANCE = Coefficient("conductance", [
    [1.38, 11.40, 13.80],
    [1.37, 4.75, 19.80],
    [1.20, 8.90, 26.20],
    [5.50, 9.65, 9.90],
    [9.00, 12.40, 64.00],
    [14.00, 17.70, 14.10],
], "kcal/(h·°C)",
    axes=("segment", "boundary"))

SEGMENT_AREA = Coefficient(
    "segment_area", [0.1326, 0.6804, 0.2536, 0.0946, 0.5966, 0.1299], "m²",
    axes=("segment",))
RADIATION = Coefficient(
    "radiation", [5.50, 4.50, 4.30, 3.00, 4.00, 4.00], "kcal/(m²·h·°C)",
    axes=("segment",))
CONVECTION = Coefficient(
    "convection", [2.75, 2.15, 3.00, 3.35, 2.75, 3.00], "kcal/(m²·h·°C)",
    axes=("segment",))

# --- Table 3.3: control distributions ----------------------------------------

SKIN_SENSITIVITY = Coefficient(
    "skin_sensitivity", [0.0695, 0.4935, 0.0686, 0.1845, 0.1505, 0.0334], "-",
    axes=("segment",))
SWEAT_DISTRIBUTION = Coefficient(
    "sweat_distribution", [0.081, 0.481, 0.154, 0.031, 0.218, 0.035], "-",
    axes=("segment",))
DILATION_DISTRIBUTION = Coefficient(
    "dilation_distribution", [0.132, 0.322, 0.095, 0.121, 0.230, 0.100], "-",
    axes=("segment",))
CONSTRICTION_DISTRIBUTION = Coefficient(
    "constriction_distribution", [0.05, 0.15, 0.05, 0.35, 0.05, 0.35], "-",
    axes=("segment",))
WORK_DISTRIBUTION = Coefficient(
    "work_distribution", [0.00, 0.30, 0.08, 0.01, 0.60, 0.01], "-",
    axes=("segment",))
def rest_shares(basal_heat):
    """Where heat above basal goes at rest, from basal heat by (segment, layer).

    Proportional to the basal heat of each region except the head: its basal heat
    comes from the brain, which does not produce the extra heat of sitting.
    """
    regions = np.array(basal_heat).sum(axis=1)
    regions[HEAD] = 0
    return regions / regions.sum()


# Shown for the standard man; the model takes the shares of the person's own body.
REST_DISTRIBUTION = Coefficient(
    "rest_distribution", rest_shares(BASAL_HEAT.values), "-",
    source="-", confidence=Confidence.ASSUMED,
    axes=("segment",))
SHIVER_DISTRIBUTION = Coefficient(  # sums to 0.99 in the source; keep as is
    "shiver_distribution", [0.02, 0.85, 0.05, 0.00, 0.07, 0.00], "-",
    axes=("segment",))

# --- Section 4: controller gains ---------------------------------------------

SWEAT_CORE_GAIN = Coefficient("sweat_core_gain", 320.0, "kcal/(h·°C)")
SWEAT_SKIN_GAIN = Coefficient("sweat_skin_gain", 29.0, "kcal/(h·°C)")
DILATION_CORE_GAIN = Coefficient("dilation_core_gain", 117.0, "L/(h·°C)")
DILATION_SKIN_GAIN = Coefficient("dilation_skin_gain", 7.5, "L/(h·°C)")
CONSTRICTION_GAIN = Coefficient("constriction_gain", 5.0, "1/°C")
SHIVER_GAIN = Coefficient("shiver_gain", 21.0, "kcal/(h·°C²)")
LOCAL_SWEAT_Q10 = Coefficient("local_sweat_doubling", 10.0, "°C")
# The source gives 10 in one place and 6 in another; see MODEL.md section 4.
LOCAL_FLOW_Q10 = Coefficient("local_blood_flow_doubling", 10.0, "°C")

# --- Sections 2 and 5: exchange with the environment -------------------------

RESPIRATION = Coefficient("respiration", 0.0023, "1/mmHg", source=GORDON_1976)
EXPIRED_VAPOUR_PRESSURE = Coefficient("expired_vapour_pressure", 44.0, "mmHg")
LEWIS = Coefficient("lewis", 2.2, "°C/mmHg")
CLOTHING_AREA_SLOPE = Coefficient(
    "clothing_area_slope", 0.31, "1/clo", source="Nomoto et al. 2020, Jpn Archit Rev 3(1), Eq. 4")
STILL_AIR = Coefficient("still_air_velocity", 0.1, "m/s")
VELOCITY_EXPONENT = Coefficient("velocity_exponent", 0.5, "-")
# p = exp(A - B / (T + C)) in kPa
SATURATION_PRESSURE = Coefficient(
    "saturation_pressure", [16.653, 4030.18, 235.0], "kPa, °C", source=NOMOTO_2020,
    axes=("antoine",))

# --- Table 5.1: clothing ensembles (rows) by segment (columns) ---------------

NOMOTO_CLOTHING = "Nomoto et al. 2020, Jpn Archit Rev 3(1), Table 6"

CLOTHING_INSULATION = Coefficient("clothing_insulation", [
    [0, 0, 0, 0, 0, 0],
    [0.00, 1.10, 0.21, 0.00, 0.24, 0.62],
    [0.01, 0.93, 0.18, 0.00, 0.49, 0.65],
    [0.01, 1.23, 0.29, 0.00, 0.59, 0.99],
    [0.02, 2.38, 1.68, 0.15, 0.78, 0.97],
    [0.00, 1.29, 0.78, 0.08, 0.53, 1.12],
], "clo", source=NOMOTO_CLOTHING, confidence=Confidence.DERIVED,
    axes=("ensemble", "segment"))

CLOTHING_VAPOUR_RESISTANCE = Coefficient("clothing_vapour_resistance", [
    [0, 0, 0, 0, 0, 0],
    [0.0, 29.3, 3.9, 1.7, 4.2, 18.2],
    [0.0, 21.4, 1.8, 0.0, 6.7, 25.0],
    [0.0, 24.8, 5.2, 0.9, 11.5, 47.3],
    [0.0, 45.3, 33.0, 4.5, 13.7, 59.3],
    [0.0, 32.5, 17.4, 2.9, 8.3, 58.5],
], "m²·Pa/W", source=NOMOTO_CLOTHING, confidence=Confidence.DERIVED,
    axes=("ensemble", "segment"))

CLO = 0.155  # m²K/W, definition of the unit

# --- Section 6: from a person to a body --------------------------------------

STANDARD_WEIGHT = Coefficient(  # used to scale the central blood
    "standard_weight", 74.45, "kg")
DUBOIS = Coefficient(  # area = a * height[cm]^b * weight[kg]^c
    "dubois", [0.007184, 0.725, 0.425], "m², cm, kg", source="DuBois & DuBois 1916",
    axes=("power_law",))

# Columns: male, female. Percent of the whole body, before normalisation.
AREA_SHARE = Coefficient("area_share", [
    [7.00, 6.49], [36.02, 36.07], [13.41, 12.70], [5.00, 4.50], [31.74, 33.92], [6.86, 6.32],
], "%",
    axes=("segment", "sex"))
MALE_MASS_SHARE = Coefficient(
    "male_mass_share", [5.40, 55.10, 9.50, 0.90, 27.80, 1.30], "%",
    axes=("segment",))
FEMALE_TO_MALE_VOLUME = Coefficient(
    "female_to_male_volume",
    np.divide([5.58, 57.00, 6.52, 0.90, 28.70, 1.34], [5.34, 56.70, 7.78, 0.88, 27.90, 1.43]),
    "-", confidence=Confidence.DERIVED,
    axes=("segment",))

LUND_BROWDER = "Lund & Browder 1944, Surg Gynecol Obstet 79:352-358"
# Rows: age, head and neck share (%), thigh and lower leg share (%).
CHILD_SHARE = Coefficient("child_share", [
    [7.5, 12.5, 15.0, 18.0],
    [15.0, 13.0, 11.0, 9.0],
    [27.0, 29.0, 31.0, 33.0],
], "years, %", source=LUND_BROWDER, confidence=Confidence.DERIVED,
    axes=("child_share", "child_age"))
CHILD_MASS_EXPONENT = Coefficient(  # to be replaced by Jensen 1986 data
    "child_mass_exponent", 1.5, "-", source="-", confidence=Confidence.ASSUMED)

BASAL_METABOLISM_BAND_STARTS = (3, 10, 18, 30, 60)
# Band, sex (male, female), then a and b of kcal/day = a * weight + b.
BASAL_METABOLISM = Coefficient("basal_metabolism", [
    [[22.706, 504.3], [20.315, 485.9]],
    [[17.686, 658.2], [13.384, 692.6]],
    [[15.057, 692.2], [14.818, 486.6]],
    [[11.472, 873.1], [8.126, 845.6]],
    [[11.711, 587.7], [9.082, 658.5]],
], "kcal/(day·kg), kcal/day", source="Schofield 1985, as given in FAO/WHO/UNU 2004",
    axes=("age_band", "sex", "line"))

# --- Section 7: group differences --------------------------------------------

LI_2017 = "Li et al. 2017, Applied Ergonomics 59:387-400"
HEAD_TARGET_MALE = Coefficient("head_target_male", 36.96, "°C")
HEAD_TARGET_FEMALE = Coefficient("head_target_female", 36.7, "°C", source=LI_2017)
HEAD_TARGET_CHILD = Coefficient(
    "head_target_child", 37.26, "°C", confidence=Confidence.DERIVED,
    source=STOLWIJK_1971)
FEMALE_SWEAT_FACTOR = Coefficient("female_sweat_factor", 0.5, "-", source=LI_2017)

# Checked against Test 9, which barely constrains them; see MODEL.md, Test 9.
CHILD_SWEAT_FACTOR = Coefficient(
    "child_sweat_factor", 0.7, "-", confidence=Confidence.ASSUMED,
    source="-")
CHILD_TRUNK_DILATION_FACTOR = Coefficient(
    "child_trunk_dilation_factor", 1.5, "-", confidence=Confidence.ASSUMED,
    source="Inoue et al. 2009; Shibasaki et al. 1999")

# --- Limits of a believable result (docs/MODEL.md section 7) ------------------
# They only trigger a warning; the model itself never uses them.

LIMIT_CORE = Coefficient(
    "limit_core", 42.0, "°C", source="Bynum et al. 1978, Am J Physiol 235:R228-R236")
LIMIT_SWEAT = Coefficient(
    "limit_sweat", 3.7, "L/h", source="Armstrong et al. 1986, Phys Sportsmed 14(3):73-81")
LIMIT_SKIN_FLOW = Coefficient(
    "limit_skin_flow", 480.0, "L/h", source="Charkoudian 2010, J Appl Physiol 109:1221-1228")
LATENT_HEAT = Coefficient(  # 1048 Btu/lbm
    "latent_heat", 1048 * 2.326, "kJ/kg", source="NASA report 20150004602")
