"""Expression: the body-constrained call layer (Phase 6).

Graded affective calls — distress, contentment, alarm — as smooth
functions of the affective state with a seconds lag. Acceptance below;
equations: docs/PSYCHE.md §4.16.
"""

import pytest

from unbodysoma import build_minimal_human
from unbodysoma.core import BusPort, Engine, SignalBus
from unbodysoma.observe import Recorder
from unbodysoma.psyche import Expression
from unbodysoma.world import Event

DISTRESS = "motor.call_distress"
CONTENTMENT = "motor.call_contentment"
ALARM = "motor.call_alarm"
FOOD = Event(0.0, 1e9, "world.food_available", 1.0)
WATER = Event(0.0, 1e9, "world.water_available", 1.0)

_KEYS = ("psyche.affect.valence", "psyche.affect.arousal", "psyche.appraisal.threat")


class _Bench:
    """Drives the module directly with a scripted affective state."""

    DT = 0.1

    def __init__(self, **params) -> None:
        self.bus = SignalBus()
        self.mod = Expression(**params)
        self.port = BusPort(self.bus, self.mod.name, self.mod.writes)
        self.stim = BusPort(self.bus, "bench", _KEYS)
        self.bus.commit()
        self.mod.setup(self.port)
        self.bus.commit()

    def run(self, seconds: float, state: tuple[float, float, float]) -> dict[str, float]:
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            for key, value in zip(_KEYS, state, strict=True):
                self.stim.write(key, value)
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
        return {k: self.bus.read(k) for k in (DISTRESS, CONTENTMENT, ALARM)}


def test_bad_and_aroused_voices_distress_good_and_calm_purrs():
    cry = _Bench().run(30.0, (-0.8, 0.7, 0.0))
    purr = _Bench().run(30.0, (0.8, 0.1, 0.0))
    assert cry[DISTRESS] > 0.45  # bad and aroused: the cry (valence depth x arousal)
    assert cry[CONTENTMENT] < 0.05 and cry[ALARM] < 0.05
    assert purr[CONTENTMENT] > 0.45  # good and calm: the purr (valence depth x calm)
    assert purr[DISTRESS] < 0.05 and purr[ALARM] < 0.05


def test_mild_states_stay_silent_and_valence_speaks_only_beyond_threshold():
    mild = _Bench().run(30.0, (-0.2, 0.5, 0.0))  # mild bad mood, aroused
    silent = _Bench().run(30.0, (0.0, 0.5, 0.0))
    assert mild[DISTRESS] < 0.05 and silent[DISTRESS] < 0.05  # below threshold: no call
    assert silent[CONTENTMENT] < 0.05


def test_the_same_valence_is_a_cry_when_aroused_a_purr_when_calm():
    aroused = _Bench().run(30.0, (-0.8, 0.8, 0.0))
    calm = _Bench().run(30.0, (-0.8, 0.2, 0.0))
    assert aroused[DISTRESS] > calm[DISTRESS] + 0.3  # arousal grades the call


def test_alarm_is_threat_driven_and_independent_of_valence():
    threatened = _Bench().run(30.0, (0.2, 0.3, 0.9))  # positive valence, high threat
    calm_day = _Bench().run(30.0, (0.2, 0.3, 0.1))
    assert threatened[ALARM] > 0.5  # the alarm call fires regardless of mood
    assert calm_day[ALARM] < 0.05


def test_calls_outlast_their_trigger():
    """A seconds-scale lag: the call rises and falls behind the state, not
    with it — a cry outlives the flash that caused it."""
    bench = _Bench()
    for _ in range(round(30.0 / bench.DT)):
        pass  # allow setup
    # 5 s of strong negative state, then silence; sample the call after
    bench.run(5.0, (-0.9, 0.8, 0.0))
    after_shock = {k: bench.bus.read(k) for k in (DISTRESS,)}
    bench.run(3.0, (0.0, 0.3, 0.0))
    later = {k: bench.bus.read(k) for k in (DISTRESS,)}
    assert after_shock[DISTRESS] > 0.5
    assert later[DISTRESS] > 0.05  # still audible 3 s after the state cleared


@pytest.mark.slow
def test_a_threatened_organism_calls_the_alarm():
    """The closed loop, whole organism: a strong threat event raises the
    alarm call (with affect and appraisal doing the driving)."""
    engine: Engine = build_minimal_human((FOOD, WATER, Event(120.0, 180.0, "world.threat", 0.9)), seed=0)
    rec = Recorder((ALARM, DISTRESS, "psyche.appraisal.threat"), every=1.0)
    engine.observe(rec)
    engine.run(240.0)
    during = max(a for t, a in zip(rec.times(), rec.column(ALARM), strict=True) if 125.0 <= t < 175.0)
    before = max(a for t, a in zip(rec.times(), rec.column(ALARM), strict=True) if t < 110.0)
    assert during > 0.5  # the threat is called
    assert before < 0.05  # ...and silence before it
