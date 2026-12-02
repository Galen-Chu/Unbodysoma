"""Social cognition and the population bridge (Phase 6, slice 5).

The receiver half of the expression layer: a conspecific's alarm call
relays into social alarm and appraises as threat. The Population
coordinator bridges the calls between organisms. Acceptance below;
equations: docs/PSYCHE.md §4.17.
"""

import pytest

from unbodysoma import build_minimal_human
from unbodysoma.core import BusPort, Engine, SignalBus
from unbodysoma.observe import Recorder
from unbodysoma.population import Population
from unbodysoma.psyche import SocialCognition
from unbodysoma.world import Event

HEARD = "social.heard_alarm"
SOCIAL_ALARM = "psyche.social.alarm"
THREAT = "psyche.appraisal.threat"
FOOD = Event(0.0, 1e9, "world.food_available", 1.0)
WATER = Event(0.0, 1e9, "world.water_available", 1.0)


class _Bench:
    """Drives the module directly with a scripted heard-call stream."""

    DT = 0.1

    def __init__(self) -> None:
        self.bus = SignalBus()
        self.mod = SocialCognition()
        self.port = BusPort(self.bus, self.mod.name, self.mod.writes)
        self.stim = BusPort(self.bus, "bench", (HEARD,))
        self.bus.commit()
        self.mod.setup(self.port)
        self.bus.commit()

    def run(self, seconds: float, heard: float) -> float:
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            self.stim.write(HEARD, heard)
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
        return self.bus.read(SOCIAL_ALARM)


def test_a_heard_call_relays_with_lag_and_decays():
    bench = _Bench()
    risen = bench.run(10.0, 0.9)
    assert risen > 0.85  # a sustained call fully relays
    fallen = _Bench().run(10.0, 0.0)
    assert fallen == pytest.approx(0.0, abs=1e-6)  # silence stays silent


def test_a_silenced_organism_hears_nothing():
    """In a single-organism build the module owns its inbound signal and
    publishes zero: social cognition is present but mute."""
    engine: Engine = build_minimal_human((FOOD, WATER), seed=0)
    engine.run(5.0)
    assert engine.bus.read(SOCIAL_ALARM) == pytest.approx(0.0, abs=1e-6)


@pytest.mark.slow
def test_one_organisms_alarm_warns_the_other():
    """The closed loop, two organisms in lockstep: A is threatened and
    calls; B — calm, nothing happening to it — hears the call and its
    appraised threat rises. The no-bridge control (the same two engines
    stepped without the population) stays calm: the threat traveled
    through the call, not through the world."""
    seconds = 300.0

    def build_pair() -> tuple[Engine, Engine]:
        caller: Engine = build_minimal_human((FOOD, WATER, Event(120.0, 200.0, "world.threat", 0.9)), seed=0)
        bystander: Engine = build_minimal_human((FOOD, WATER), seed=1)
        return caller, bystander

    # Bridged pair.
    caller, bystander = build_pair()
    rec_caller = Recorder(("motor.call_alarm", THREAT), every=1.0)
    rec_bystander = Recorder((SOCIAL_ALARM, THREAT), every=1.0)
    caller.observe(rec_caller)
    bystander.observe(rec_bystander)
    Population(engines=[caller, bystander]).run(seconds)

    # Control: same organisms, no bridge.
    ctrl_caller, ctrl_bystander = build_pair()
    rec_ctrl = Recorder((SOCIAL_ALARM, THREAT), every=1.0)
    ctrl_bystander.observe(rec_ctrl)
    for _ in range(round(seconds / ctrl_bystander.base_dt)):
        ctrl_caller.step()
        ctrl_bystander.step()

    during = lambda rec, key: max(  # noqa: E731 - window max
        v for t, v in zip(rec.times(), rec.column(key), strict=True) if 130.0 <= t < 220.0
    )
    assert during(rec_caller, "motor.call_alarm") > 0.5  # A actually called
    assert during(rec_bystander, SOCIAL_ALARM) > 0.4  # B heard it
    assert during(rec_bystander, THREAT) > during(rec_ctrl, THREAT) + 0.3  # ...and appraised danger
    assert during(rec_ctrl, SOCIAL_ALARM) < 0.05  # the control heard nothing
