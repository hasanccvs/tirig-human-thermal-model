"""Thermoregulatory controller: sweating, skin blood flow, shivering."""
from typing import NamedTuple

import numpy as np

from . import parameters as p


class Signals(NamedTuple):
    sweat: float         # W
    dilation: float      # W/K
    constriction: float  # dimensionless
    shivering: float     # W


NO_SIGNALS = Signals(0.0, 0.0, 0.0, 0.0)


def signals(body, error):
    """Whole-body signals from temperature errors (segment, layer), in K."""
    skin_error = error[:, p.SKIN]
    warm = float(body.skin_sensitivity @ np.maximum(skin_error, 0))
    cold = float(body.skin_sensitivity @ np.maximum(-skin_error, 0))
    core = float(error[p.HEAD, p.CORE])
    skin = warm - cold
    return Signals(
        sweat=max(body.sweat_core_gain * core + body.sweat_skin_gain * skin, 0.0),
        dilation=max(body.dilation_core_gain * core + body.dilation_skin_gain * skin, 0.0),
        constriction=max(-body.constriction_gain * (core + skin), 0.0),
        shivering=body.shiver_gain * max(-core, 0.0) * cold,
    )


def skin_evaporation_demand(body, s, skin_error):
    """Evaporation per segment before the wet-skin limit, W."""
    demand = body.basal_skin_evaporation + body.sweat_distribution * s.sweat
    return demand * 2 ** (skin_error / float(p.LOCAL_SWEAT_Q10))


def skin_blood_flow(body, s, skin_error):
    """Heat carried by skin blood flow per segment, W/K."""
    flow = body.basal_blood_flow[:, p.SKIN] + body.dilation_distribution * s.dilation
    flow = flow / (1 + body.constriction_distribution * s.constriction)
    return flow * 2 ** (skin_error / float(p.LOCAL_FLOW_Q10))
