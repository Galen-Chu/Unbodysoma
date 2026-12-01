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

    arousal_peak_early = max(a for t, a in zip(rec.times(), arousal, strict=True) if 60.0 <= t < 240.0)
    assert arousal_peak_early > mean_arousal(1500.0, 1800.0) + 0.1
    assert rec.column(PRED)[-1] > rec.column(PRED)[0] + 0.2  # the prediction learned the exertion level


# -- the pain channel (batch 2b, second migration) -------------------------------


PAIN = "intero.pain"
PAIN_PRED = "intero.pain_prediction"
PAIN_ERR = "intero.pain_error"


class _PainBench(_Bench):
    """The same bench, recording the pain channel; the script drives pain."""

    def run_pain(self, seconds: float, pain_of_t, ne_of_t=lambda t: 0.0) -> list[tuple[float, ...]]:
        trace = []
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            self.stim.write("soma.cardio.heart_rate", 60.0)
            self.stim.write("soma.metabolism.energy_reserve", 0.8)
            self.stim.write("soma.metabolism.glucose", 90.0)
            self.stim.write("soma.metabolism.insulin", 8.0)
            self.stim.write("soma.fluid.hydration", 0.9)
            self.stim.write("soma.thermo.core_temperature", 37.0)
            self.stim.write("soma.sleep.pressure", 0.2)
            self.stim.write("soma.circadian.drive", 0.0)
            self.stim.write("soma.nociception.pain", pain_of_t(t))
            self.stim.write("neuro.norepinephrine", ne_of_t(t))
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
            trace.append((t, self.bus.read(PAIN), self.bus.read(PAIN_PRED), self.bus.read(PAIN_ERR)))
        return trace


def test_tonic_pain_stops_being_news():
    """A sustained ache: the first minute is news, the tenth is not — the
    prediction absorbed the level while the felt pain stays vivid (pain
    adapts in salience, not in intensity)."""
    bench = _PainBench()
    trace = bench.run_pain(12 * 60.0, lambda t: 0.5 if t >= 30.0 else 0.0)
    early = max(at(trace, 3, 35.0, 95.0))
    late = max(at(trace, 3, 9 * 60.0, 12 * 60.0))
    assert early > 0.25  # the onset of the ache is unpredicted news
    assert late < 0.08  # ten minutes on, it is mostly absorbed
    felt_late = at(trace, 1, 11 * 60.0, 12 * 60.0)[0]
    assert felt_late > 0.3  # ...while the ache itself is still felt
    assert at(trace, 2, 11 * 60.0, 12 * 60.0)[0] == pytest.approx(felt_late, abs=0.08)


def test_vigilance_amplifies_the_same_pain():
    """Anxiety-induced hyperalgesia (Rhudy & Meagher 2000): the identical
    nociceptive burst hurts more under vigilance."""
    calm = _PainBench().run_pain(90.0, lambda t: 0.5 if 30.0 <= t < 45.0 else 0.0)
    anxious = _PainBench().run_pain(90.0, lambda t: 0.5 if 30.0 <= t < 45.0 else 0.0, ne_of_t=lambda t: 0.8)
    calm_peak = max(at(calm, 1, 31.0, 45.0))
    anxious_peak = max(at(anxious, 1, 31.0, 45.0))
    assert anxious_peak > calm_peak + 0.1  # the same burst, felt harder


def test_novel_pain_captures_more_attention_than_expected_pain():
    """The attention consumer (module level, both saliences scripted exactly
    so the softmax is not on a cliff): the same felt pain, with a large
    prediction error versus an absorbed one, holds noticeably more of the
    broadcast against a standing hunger."""
    from unbodysoma.core import SignalBus
    from unbodysoma.psyche import Attention

    def share_with(error: float) -> float:
        bus = SignalBus()
        mod = Attention()
        port = BusPort(bus, mod.name, mod.writes)
        stim = BusPort(
            bus,
            "bench",
            (
                "psyche.appraisal.threat",
                "intero.pain",
                "intero.pain_error",
                "psyche.drive.hunger",
                "psyche.drive.thirst",
                "psyche.drive.thermal_discomfort",
                "psyche.drive.sleepiness",
            ),
        )
        bus.commit()
        mod.setup(port)
        dt = 0.1
        for _ in range(100):  # let the shares settle
            stim.write("psyche.appraisal.threat", 0.0)
            stim.write("intero.pain", 0.45)
            stim.write("intero.pain_error", error)
            stim.write("psyche.drive.hunger", 0.5)
            for key in ("psyche.drive.thirst", "psyche.drive.thermal_discomfort", "psyche.drive.sleepiness"):
                stim.write(key, 0.0)
            port.time += dt
            mod.step(dt, port)
            bus.commit()
        return bus.read("psyche.attention.share_pain")

    novel = share_with(0.35)
    expected = share_with(0.03)
    assert novel > expected + 0.2  # the same pain, novel, holds clearly more broadcast


@pytest.mark.slow
def test_a_sustained_injury_fades_from_attention_but_not_from_feeling():
    """The closed loop, whole organism: a clamped ten-minute nociceptive
    input. The error fades while the injury persists and the felt pain does
    not (the attention-level contrast is pinned deterministically above —
    the closed loop is not asked to balance a softmax on a cliff)."""
    events = [WATER]
    engine: Engine = build_minimal_human(events, seed=0, overrides={"soma.metabolism": {"initial_reserve": 0.35}})
    engine.clamp("soma.nociception.pain", 0.45, start=300.0, end=900.0)  # constant input: no wind-up confound
    rec = Recorder((PAIN, PAIN_ERR), every=1.0)
    engine.observe(rec)
    engine.run(1200.0)

    def mean_between(key: str, lo: float, hi: float) -> float:
        vals = [v for t, v in zip(rec.times(), rec.column(key), strict=True) if lo <= t < hi]
        return sum(vals) / len(vals)

    early_err, late_err = mean_between(PAIN_ERR, 320.0, 420.0), mean_between(PAIN_ERR, 780.0, 880.0)
    assert abs(early_err) > abs(late_err) + 0.15  # the injury faded from the news
    assert mean_between(PAIN, 780.0, 880.0) > 0.3  # while still being fully felt


# -- the water channel (batch 2b, third migration) -------------------------------


WATER_ERR = "intero.water_error"
WATER_FELT = "intero.water_deficit"


class _WaterBench(_Bench):
    """The same bench, recording the water channel; the script drives hydration."""

    def run_water(self, seconds: float, hydration_of_t, ne_of_t=lambda t: 0.0) -> list[tuple[float, ...]]:
        trace = []
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            self.stim.write("soma.cardio.heart_rate", 60.0)
            self.stim.write("soma.metabolism.energy_reserve", 0.8)
            self.stim.write("soma.metabolism.glucose", 90.0)
            self.stim.write("soma.metabolism.insulin", 8.0)
            self.stim.write("soma.fluid.hydration", hydration_of_t(t))
            self.stim.write("soma.thermo.core_temperature", 37.0)
            self.stim.write("soma.sleep.pressure", 0.2)
            self.stim.write("soma.circadian.drive", 0.0)
            self.stim.write("soma.nociception.pain", 0.0)
            self.stim.write("neuro.norepinephrine", ne_of_t(t))
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
            trace.append((t, self.bus.read(WATER_FELT), self.bus.read(WATER_ERR)))
        return trace


def test_a_standing_thirst_stops_being_news():
    """Dehydration held: the onset of the deficit is news, the standing
    thirst is not — while the deficit itself is fully felt throughout (the
    drive it feeds never adapts away)."""
    bench = _WaterBench()
    trace = bench.run_water(12 * 60.0, lambda t: 0.35 if t >= 30.0 else 0.9)
    early = max(at(trace, 2, 35.0, 95.0))
    late = max(at(trace, 2, 9 * 60.0, 12 * 60.0))
    assert early > 0.25  # the thirst onset is unpredicted news
    assert late < 0.12  # ten minutes on, mostly absorbed
    assert at(trace, 1, 11 * 60.0, 12 * 60.0)[0] > 0.4  # the deficit is still fully felt


def test_drinking_is_an_unexpected_relief():
    """A sudden drink flips the sign of the error: the felt deficit drops
    below the standing prediction — relief as a negative prediction error."""
    bench = _WaterBench()
    trace = bench.run_water(9 * 60.0, lambda t: 0.4 if t < 5 * 60.0 else 0.9)
    after_drink = min(at(trace, 2, 5 * 60.0 + 5.0, 5 * 60.0 + 60.0))
    assert after_drink < -0.15  # the relief reads as negative error
    felt = min(at(trace, 1, 5 * 60.0 + 5.0, 5 * 60.0 + 60.0))
    assert felt < 0.4  # and quenches faster than the prediction can follow


@pytest.mark.slow
def test_acute_dehydration_is_news_and_then_is_not():
    """The closed loop, whole organism: hydration held high for ten minutes,
    then an acute drop (a sudden loss, not the slow overnight kind the
    prediction tracks). The deficit spike is news, it fades as the
    prediction absorbs the new level, and the felt deficit (and the drive)
    stays fully felt throughout."""
    engine: Engine = build_minimal_human([FOOD], seed=0, overrides={"soma.fluid": {"initial_hydration": 0.9}})
    engine.clamp("soma.fluid.hydration", 0.45, start=600.0, end=2400.0)  # the acute loss
    rec = Recorder((WATER_FELT, WATER_ERR, "psyche.drive.thirst"), every=1.0)
    engine.observe(rec)
    engine.run(2400.0)

    def mean_between(key: str, lo: float, hi: float) -> float:
        vals = [v for t, v in zip(rec.times(), rec.column(key), strict=True) if lo <= t < hi]
        return sum(vals) / len(vals)

    early_err = max(v for t, v in zip(rec.times(), rec.column(WATER_ERR), strict=True) if 620.0 <= t < 900.0)
    late_err = mean_between(WATER_ERR, 1800.0, 2400.0)
    assert early_err > 0.3  # the drop is unpredicted news
    assert late_err < 0.1  # ...absorbed once the prediction follows
    assert mean_between(WATER_FELT, 1800.0, 2400.0) > 0.3  # the deficit is fully felt
    thirst_late = mean_between("psyche.drive.thirst", 1800.0, 2400.0)
    thirst_early = mean_between("psyche.drive.thirst", 60.0, 300.0)
    assert thirst_late > thirst_early  # the drive never adapts away


# -- the energy, thermal and sleep channels (batch 2b, completing the migration) --


class _AnyBench(_Bench):
    """The bench with every soma input scripted; records whatever channels the
    test asks for."""

    def run_any(self, seconds: float, inputs: dict[str, float], keys: tuple[str, ...]) -> list[tuple[float, ...]]:
        trace = []
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            for key, value in inputs.items():
                self.stim.write(key, value(t) if callable(value) else value)
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
            trace.append((t, *(self.bus.read(k) for k in keys)))
        return trace


ENERGY_ERR = "intero.energy_error"
THERMAL_ERR = "intero.thermal_error"
SLEEP_ERR = "intero.sleep_error"
BASE = {
    "soma.cardio.heart_rate": 60.0,
    "soma.metabolism.energy_reserve": 0.8,
    "soma.metabolism.glucose": 90.0,
    "soma.metabolism.insulin": 8.0,
    "soma.fluid.hydration": 0.9,
    "soma.thermo.core_temperature": 37.0,
    "soma.sleep.pressure": 0.2,
    "soma.circadian.drive": 0.0,
    "soma.nociception.pain": 0.0,
    "neuro.norepinephrine": 0.0,
}


def test_a_standing_hunger_stops_being_news():
    bench = _AnyBench()
    reserve = lambda t: 0.25 if t >= 30.0 else 0.8  # noqa: E731 - the hunger onset
    trace = bench.run_any(
        12 * 60.0, dict(BASE, **{"soma.metabolism.energy_reserve": reserve}), ("intero.energy_deficit", ENERGY_ERR)
    )
    early = max(at(trace, 2, 35.0, 95.0))
    late = max(at(trace, 2, 9 * 60.0, 12 * 60.0))
    assert early > 0.25  # the hunger onset is unpredicted news
    assert late < 0.12  # ten minutes on, mostly absorbed
    assert at(trace, 1, 11 * 60.0, 12 * 60.0)[0] > 0.4  # the deficit is still fully felt


def test_a_meal_is_an_unexpected_relief():
    bench = _AnyBench()
    reserve = lambda t: 0.25 if t < 5 * 60.0 else 0.75  # noqa: E731 - a meal restores the store
    trace = bench.run_any(9 * 60.0, dict(BASE, **{"soma.metabolism.energy_reserve": reserve}), (ENERGY_ERR,))
    after_meal = min(at(trace, 1, 5 * 60.0 + 5.0, 5 * 60.0 + 60.0))
    assert after_meal < -0.15  # the meal reads as negative error (relief)


def test_standing_cold_stops_being_news_but_the_defense_reads_it():
    bench = _AnyBench()
    cold = lambda t: 35.6 if t >= 30.0 else 37.0  # noqa: E731 - a 1.4-degree drop
    inputs = dict(BASE, **{"soma.thermo.core_temperature": cold})
    trace = bench.run_any(12 * 60.0, inputs, ("intero.thermal", THERMAL_ERR))
    early = max(at(trace, 2, 35.0, 95.0))
    late = max(at(trace, 2, 9 * 60.0, 12 * 60.0))
    assert early < -0.25  # the cold onset is (negative) news
    assert late > -0.12  # ten minutes on, mostly absorbed
    assert at(trace, 1, 11 * 60.0, 12 * 60.0)[0] < -0.5  # the deviation is still fully felt (the defense reads it)


def test_a_missed_night_of_sleep_outruns_its_prediction():
    """Sleep pressure accumulates over hours and the prediction tracks it on
    the same scale — so the normal two-process build-up is well predicted,
    while a forced fast accumulation (the sleep-deprivation clamp) outruns
    the prediction throughout its climb."""
    bench = _AnyBench(tau_sleep_prediction=7200.0)
    hours = 4
    fast = dict(BASE, **{"soma.sleep.pressure": lambda t: min(1.0, t / (3 * 3600.0))})
    slow = dict(BASE, **{"soma.sleep.pressure": lambda t: min(1.0, t / (24 * 3600.0))})
    fast_trace = bench.run_any(hours * 3600.0, fast, (SLEEP_ERR,))
    slow_trace = bench.run_any(hours * 3600.0, slow, (SLEEP_ERR,))

    def window_mean(trace: list[tuple[float, float]]) -> float:
        vals = [v for t, v in trace if 3600.0 <= t < 3 * 3600.0]
        return sum(vals) / len(vals)

    fast_climb = window_mean(fast_trace)
    slow_climb = window_mean(slow_trace)
    assert fast_climb > 0.15  # the forced climb outruns its prediction
    assert slow_climb < 0.4 * fast_climb  # the normal build-up is mostly predicted
