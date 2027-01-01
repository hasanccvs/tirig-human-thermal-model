"""Heat balance of all nodes and its solution in time."""
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

from . import control as ctl
from . import environment as env_
from . import parameters as p
from .environment import Environment
from .results import Result, State

RTOL = ATOL = 1e-6
ENERGY_TOLERANCE = 0.005


class Cancelled(Exception):
    """The caller asked to stop the simulation."""


@dataclass(frozen=True)
class Phase:
    """A period of constant activity in constant or linearly changing surroundings."""

    duration: float                  # s
    environment: Environment
    metabolism: float | None = None  # W, whole body; basal when omitted
    external_work: float = 0.0       # W, mechanical work leaving the body
    end_environment: Environment | None = None  # reached linearly at the end
    activity: str = "exercise"       # one of ACTIVITY_TYPES: where heat above basal goes

    def environment_at(self, time):
        if self.end_environment is None:
            return self.environment
        return self.environment.blend(self.end_environment, time / self.duration)


class Flows(NamedTuple):
    """Heat flows at one instant, W unless noted."""

    net: np.ndarray        # per tissue node
    blood_net: float
    body_net: float        # produced minus lost to the surroundings
    produced: float        # heat released in the body
    metabolism: float      # including shivering and external work
    sweat: float           # secreted, as latent heat, before the wet-skin limit
    skin_evaporation: float
    skin_blood_flow: float  # W/K


def _pack(tissue, blood):
    return np.append(np.ravel(tissue), blood)


def _heat_flows(body, phase, time, clothing, tissue, blood, control):
    env = phase.environment_at(time)
    metabolism = body.total_basal_heat if phase.metabolism is None else phase.metabolism
    work = metabolism - body.total_basal_heat - phase.external_work

    skin_temp = tissue[:, p.SKIN]
    if control:
        error = tissue - body.set_point
        signals = ctl.signals(body, error)
        evaporation = ctl.skin_evaporation_demand(body, signals, error[:, p.SKIN])
        no_sweat = ctl.skin_evaporation_demand(body, ctl.NO_SIGNALS, error[:, p.SKIN])
        secreted = evaporation.sum() - no_sweat.sum()
        skin_flow = ctl.skin_blood_flow(body, signals, error[:, p.SKIN])
    else:
        signals = ctl.NO_SIGNALS
        evaporation = body.basal_skin_evaporation
        secreted = 0.0
        skin_flow = body.basal_blood_flow[:, p.SKIN]
    evaporation = np.minimum(
        evaporation, env_.max_evaporation(body, env, skin_temp, clothing))

    # Muscle gets one litre of blood per extra kcal, i.e. 1 W/K per W.
    extra = body.extra_heat_distribution(phase.activity) * work + body.shiver_distribution * signals.shivering
    heat = body.basal_heat.copy()
    heat[:, p.MUSCLE] += extra
    flow = body.basal_blood_flow.copy()
    flow[:, p.MUSCLE] += extra
    flow[:, p.SKIN] = skin_flow

    to_blood = flow * (tissue - blood)
    outward = body.conductance * (tissue[:, :-1] - tissue[:, 1:])
    skin_loss = evaporation + env_.dry_heat_loss(body, env, skin_temp, clothing)
    # As in the source, ventilation follows basal heat and work, not shivering.
    respiration = env_.respiratory_loss(metabolism, env.vapour_pressure)

    net = heat - to_blood
    net[:, :-1] -= outward
    net[:, 1:] += outward
    net[:, p.SKIN] -= skin_loss
    net[p.TRUNK, p.CORE] -= respiration

    produced = heat.sum()
    return Flows(
        net=net,
        blood_net=to_blood.sum(),
        body_net=produced - skin_loss.sum() - respiration,
        produced=produced,
        metabolism=metabolism + signals.shivering,
        sweat=secreted,
        skin_evaporation=evaporation.sum(),
        skin_blood_flow=skin_flow.sum(),
    )


def _validate(body, phases):
    if not phases:
        raise ValueError("at least one phase is required")
    for phase in phases:
        if phase.duration <= 0:
            raise ValueError("phase duration must be positive")
        if phase.activity not in p.ACTIVITY_TYPES:
            raise ValueError(f"unknown activity: {phase.activity!r}")
        if phase.metabolism is not None:
            if phase.metabolism - phase.external_work < body.total_basal_heat - 1e-9:
                raise ValueError("metabolic heat is below the basal value of this body")


def simulate(body, phases, clothing=env_.NUDE, initial=None, control=True, output_step=60.0,
             should_stop=None):
    """Run the phases one after another, starting at the set points by default.

    ``should_stop`` is polled during the solution; when true, Cancelled is raised.
    """
    _validate(body, phases)
    shape = body.set_point.shape
    if initial is None:
        y = _pack(body.set_point, body.blood_set_point)
    else:
        y = _pack(initial.tissue, initial.blood)
    # Two extra states integrate net and produced heat for the energy check.
    y = np.append(y, [0.0, 0.0])
    times, states = [np.array([0.0])], [y[:, None]]
    start, history = 0.0, []

    # Each phase is solved on its own, so step changes never fall inside a step.
    for phase in phases:
        def flows(time, y, phase=phase):
            return _heat_flows(body, phase, time, clothing, y[:-3].reshape(shape), y[-3], control)

        def derivative(time, y):
            if should_stop is not None and should_stop():
                raise Cancelled
            f = flows(time, y)
            return np.concatenate([
                (f.net / body.heat_capacity).ravel(),
                [f.blood_net / body.blood_heat_capacity, f.body_net, f.produced],
            ])

        # Heat totals are in J: scale their tolerance to the basal production.
        atol = np.full(len(y), ATOL)
        atol[-2:] = ENERGY_TOLERANCE * 1e-3 * body.total_basal_heat * phase.duration
        grid = np.append(np.arange(output_step, phase.duration, output_step), phase.duration)
        solution = solve_ivp(derivative, (0.0, phase.duration), y, method="LSODA",
                             t_eval=grid, rtol=RTOL, atol=atol)
        if not solution.success:
            raise RuntimeError(f"solver failed: {solution.message}")
        if not history:
            history.append(flows(0.0, y))
        history.extend(flows(t, s) for t, s in zip(solution.t, solution.y.T))
        times.append(start + solution.t)
        states.append(solution.y)
        y = solution.y[:, -1]
        start += phase.duration

    y = np.concatenate(states, axis=1)
    result = Result(
        body=body,
        time=np.concatenate(times),
        tissue=y[:-3].T.reshape(-1, *shape),
        blood=y[-3],
        metabolism=np.array([f.metabolism for f in history]),
        sweat=np.array([f.sweat for f in history]),
        skin_evaporation=np.array([f.skin_evaporation for f in history]),
        skin_blood_flow=np.array([f.skin_blood_flow for f in history]) / p.W_PER_KCAL_H,
        net_heat=float(y[-2, -1]),
        produced_heat=float(y[-1, -1]),
    )
    if result.energy_balance_error > ENERGY_TOLERANCE:
        raise RuntimeError(f"energy balance error {result.energy_balance_error:.2%}")
    return result


def steady_state(body, environment, clothing=env_.NUDE, control=True):
    """Equilibrium temperatures at basal metabolism."""
    phase = Phase(1.0, environment)
    shape = body.set_point.shape

    def residual(y):
        f = _heat_flows(body, phase, 0.0, clothing, y[:-1].reshape(shape), y[-1], control)
        return _pack(f.net, f.blood_net)

    solution = root(residual, _pack(body.set_point, body.blood_set_point), tol=1e-10)
    if np.abs(solution.fun).max() > 1e-6:
        raise RuntimeError(f"no steady state found: {solution.message}")
    return State(solution.x[:-1].reshape(shape), float(solution.x[-1]), body)
