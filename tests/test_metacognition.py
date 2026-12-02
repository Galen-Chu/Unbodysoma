"""Metacognition: confidence in one's own interoceptive model (Phase 6).

The second-order read: confidence falls as the body keeps surprising its
owner (the mean of the published prediction errors), recovers as the model
catches up, and softens action selection while low. Acceptance below;
equations: docs/PSYCHE.md §4.14.
"""

import pytest

from unbodysoma import build_minimal_human
from unbodysoma.core import BusPort, Engine, SignalBus
from unbodysoma.observe import Recorder
from unbodysoma.psyche import Metacognition
from unbodysoma.world import Event

CONFIDENCE = "psyche.self.confidence"
FOOD = Event(0.0, 1e9, "world.food_available", 1.0)
WATER = Event(0.0, 1e9, "world.water_available", 1.0)

_ERRORS = (
    "intero.cardiac_error",
    "intero.pain_error",
    "intero.energy_error",
    "intero.water_error",
    "intero.thermal_error",
    "intero.sleep_error",
)


class _Bench:
    """Drives the module directly with scripted interoceptive errors."""

    DT = 0.1

    def __init__(self) -> None:
        self.bus = SignalBus()
        self.mod = Metacognition(tau=30.0)
        self.port = BusPort(self.bus, self.mod.name, self.mod.writes)
        self.stim = BusPort(self.bus, "bench", _ERRORS)
        self.bus.commit()
        self.mod.setup(self.port)
        self.bus.commit()

    def run(self, seconds: float, errors: dict[str, float]) -> list[tuple[float, float]]:
        trace = []
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            for key in _ERRORS:
                self.stim.write(key, errors.get(key, 0.0))
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
            trace.append((t, self.bus.read(CONFIDENCE)))
        return trace


def test_a_surprising_body_empties_confidence_and_recovery_follows():
    bench = _Bench()
    calm = bench.run(60.0, {})
    surprised = _Bench().run(
        60.0,
        {
            "intero.pain_error": 0.25,
            "intero.cardiac_error": -0.2,
            "intero.energy_error": 0.2,
            "intero.water_error": 0.2,
            "intero.thermal_error": -0.2,
            "intero.sleep_error": 0.2,
        },
    )
    assert calm[-1][1] > 0.9  # a well-tracked body reads as confident
    assert surprised[-1][1] < 0.25  # persistent surprise empties the reading
    # ...and it recovers once the surprises stop
    recovering = _Bench()
    for _ in range(300):  # 30 s of surprise
        recovering.run(0.1, {"intero.pain_error": 0.3})
    after = recovering.run(90.0, {})
    assert after[-1][1] > 0.8


def test_confidence_is_slow_not_spiky():
    """A single sharp surprise moves confidence a little, not to zero: the
    reading is a minutes-scale state (one shock should not collapse the
    self-model's estimate of itself)."""
    bench = _Bench()
    bench.run(60.0, {})
    spike = bench.run(0.5, {"intero.pain_error": 1.0})  # half a second of shock
    assert spike[-1][1] > 0.6  # moved, but far from empty


@pytest.mark.slow
def test_an_uncertain_body_chooses_less_decisively():
    """The closed loop, whole organism: with a well-tracked body the choice
    among actions is sharp; clamp a channel far off its prediction (the
    body-model badly wrong) and confidence falls, softening the choice -
    the action distribution flattens (higher entropy across the same
    utilities)."""
    intact: Engine = build_minimal_human((FOOD, WATER), seed=0)
    rec_intact = Recorder((CONFIDENCE, "psyche.action.p_eat", "psyche.action.p_idle"), every=1.0)
    intact.observe(rec_intact)
    intact.run(300.0)

    confused: Engine = build_minimal_human((FOOD, WATER), seed=0)
    for key in (
        "intero.cardiac_error",
        "intero.pain_error",
        "intero.energy_error",
        "intero.water_error",
        "intero.thermal_error",
        "intero.sleep_error",
    ):
        confused.clamp(key, 0.25, start=30.0)  # the body-model is wrong everywhere
    rec_confused = Recorder((CONFIDENCE, "psyche.action.p_eat", "psyche.action.p_idle"), every=1.0)
    confused.observe(rec_confused)
    confused.run(300.0)

    def mean(rec: Recorder, key: str, lo: float, hi: float) -> float:
        vals = [v for t, v in zip(rec.times(), rec.column(key), strict=True) if lo <= t < hi]
        return sum(vals) / len(vals)

    assert mean(rec_intact, CONFIDENCE, 100, 300) > mean(rec_confused, CONFIDENCE, 100, 300) + 0.3

    def entropy(rec: Recorder, lo: float, hi: float) -> float:
        from math import log

        total = 0.0
        n = 0
        for i, t in enumerate(rec.times()):
            if not (lo <= t < hi):
                continue
            ps = [rec.column(k)[i] for k in ("psyche.action.p_eat", "psyche.action.p_idle")]
            ps = [p for p in ps if p > 1e-9]
            total += -sum(p * log(p) for p in ps)
            n += 1
        return total / n

    assert entropy(rec_confused, 200, 300) > entropy(rec_intact, 200, 300)  # softer, flatter choices
