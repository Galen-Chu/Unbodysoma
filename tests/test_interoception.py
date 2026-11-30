"""Interoceptive predictive coding on the cardiac channel (Phase 5 batch 2b).

The first landing of the ADR-0014 infiltration route: the interface publishes
a learned prediction, a precision weight and the precision-weighted error of
cardiac arousal; the felt level is the prediction plus the weighted error.
Anchors: Seth, Suzuki & Critchley (2012) — interoceptive inference; Feldman &
Friston (2010) — precision as attention; Paulus & Stein (2006) — anxious
over-read of interoceptive signals. Acceptance below; equations: PSYCHE.md §3.
"""

import pytest

from unbodysoma import build_minimal_human
from unbodysoma.core import BusPort, Engine, SignalBus
from unbodysoma.interface import Interoception
from unbodysoma.observe import Recorder
from unbodysoma.world import Event

WATER = Event(0.0, 1e9, "world.water_available", 1.0)
FOOD = Event(0.0, 1e9, "world.food_available", 1.0)
FELT = "intero.cardiac_arousal"
PRED = "intero.cardiac_prediction"
PREC = "intero.cardiac_precision"
ERR = "intero.cardiac_error"


class _Bench:
    """Drives the interface directly with a scripted heart rate and vigilance."""

    DT = 0.1

    def __init__(self, **overrides) -> None:
        self.bus = SignalBus()
        self.mod = Interoception(noise=0.0, **overrides)
        self.port = BusPort(self.bus, self.mod.name, self.mod.writes)
        self.stim = BusPort(
            self.bus,
            "bench",
            (
                "soma.cardio.heart_rate",
                "soma.metabolism.energy_reserve",
                "soma.metabolism.glucose",
                "soma.metabolism.insulin",
                "soma.fluid.hydration",
                "soma.thermo.core_temperature",
                "soma.sleep.pressure",
                "soma.circadian.drive",
                "soma.nociception.pain",
                "neuro.norepinephrine",
            ),
        )
        self.bus.commit()
        self.mod.setup(self.port)
        self.bus.commit()

    def run(self, seconds: float, hr_of_t, ne_of_t=lambda t: 0.0) -> list[tuple[float, ...]]:
        trace = []
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            self.stim.write("soma.cardio.heart_rate", hr_of_t(t))
            self.stim.write("soma.metabolism.energy_reserve", 0.8)
            self.stim.write("soma.metabolism.glucose", 90.0)
            self.stim.write("soma.metabolism.insulin", 8.0)
            self.stim.write("soma.fluid.hydration", 0.9)
            self.stim.write("soma.thermo.core_temperature", 37.0)
            self.stim.write("soma.sleep.pressure", 0.2)
            self.stim.write("soma.circadian.drive", 0.0)
            self.stim.write("soma.nociception.pain", 0.0)
            self.stim.write("neuro.norepinephrine", ne_of_t(t))
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
            trace.append((t, self.bus.read(FELT), self.bus.read(PRED), self.bus.read(PREC), self.bus.read(ERR)))
        return trace


def at(trace, key: int, lo: float, hi: float) -> list[float]:
    return [row[key] for row in trace if lo <= row[0] < hi]


def test_a_sustained_heart_rate_stops_being_news():
    """Exercise: a held elevation spikes the error once, then the prediction
    absorbs it — the same rate, minutes later, is barely an error at all."""
    bench = _Bench()
    trace = bench.run(40 * 60.0, lambda t: 140.0 if t >= 60.0 else 60.0)
    early = max(at(trace, 4, 65.0, 95.0))  # the unexpected step
    late = max(at(trace, 4, 33 * 60.0, 36 * 60.0))  # the same rate, half an hour on
    assert early > 0.25  # an unpredicted surge is news...
    assert late < 0.05  # ...a predicted one is not
    prediction = at(trace, 2, 39 * 60.0, 40 * 60.0)[0]
    assert prediction > 0.6  # the learned level caught up with reality
    felt = at(trace, 1, 39 * 60.0, 40 * 60.0)[0]
    assert felt == pytest.approx(prediction, abs=0.08)  # and the felt level is the prediction


def test_vigilance_amplifies_the_same_cardiac_error():
    """Anxiety over-read (Paulus & Stein 2006): with the identical heart-rate
    step, a vigilant organism feels more of the same prediction error."""
    calm = _Bench().run(6 * 60.0, lambda t: 140.0 if t >= 30.0 else 60.0)
    anxious = _Bench().run(6 * 60.0, lambda t: 140.0 if t >= 30.0 else 60.0, ne_of_t=lambda t: 0.7)
    calm_peak = max(at(calm, 1, 35.0, 65.0))
    anxious_peak = max(at(anxious, 1, 35.0, 65.0))
    assert anxious_peak > calm_peak + 0.15  # the same surge, felt harder
    assert at(anxious, 3, 10.0, 20.0)[0] > at(calm, 3, 10.0, 20.0)[0] + 0.3  # precision itself rose


@pytest.mark.slow
def test_predicted_exertion_arouses_less_than_the_same_surprise():
    """The closed loop, whole organism: half an hour of clamped exertion.
    Arousal peaks when the racing heart is still unpredicted and settles as
    the prediction catches up — while the cardiac level itself stays high."""
    engine: Engine = build_minimal_human((FOOD, WATER), seed=0)
    engine.clamp("motor.exertion", 0.7, end=1800.0)
    rec = Recorder(("intero.cardiac_arousal", ERR, PRED, "psyche.affect.arousal"), every=5.0)
    engine.observe(rec)
    engine.run(2100.0)

    def mean_err(lo: float, hi: float) -> float:
        vals = [e for t, e in zip(rec.times(), rec.column(ERR), strict=True) if lo <= t < hi]
        return sum(vals) / len(vals)

    early, late = mean_err(60.0, 240.0), mean_err(1500.0, 1800.0)
    assert abs(early) > abs(late) + 0.15  # the error faded while the level held
    arousal = rec.column("psyche.affect.arousal")

    def mean_arousal(lo: float, hi: float) -> float:
        vals = [a for t, a in zip(rec.times(), arousal, strict=True) if lo <= t < hi]
        return sum(vals) / len(vals)

    assert mean_arousal(60.0, 240.0) > mean_arousal(1500.0, 1800.0) + 0.08
    assert rec.column(PRED)[-1] > rec.column(PRED)[0] + 0.2  # the prediction learned the exertion level
