"""Body ownership: visual-felt coherence and its threat consequence (Phase 6).

The rubber-hand lineage in the engine's terms: synchronous stroking of the
seen (``world.stimulus``) and the felt (``intero.pain``) streams raises
ownership of the seen body; asynchrony leaves it at the floor. Threats
appraise as threats to the self in proportion to ownership. Acceptance
below; equations: docs/PSYCHE.md §4.15.
"""

import pytest

from unbodysoma import build_minimal_human
from unbodysoma.core import BusPort, Engine, SignalBus
from unbodysoma.observe import Recorder
from unbodysoma.psyche import Ownership
from unbodysoma.world import Event

OWNERSHIP = "psyche.self.ownership"
THREAT_TO_OWNED = "psyche.self.threat_to_owned"
APPRAISED = "psyche.appraisal.threat"
WATER = Event(0.0, 1e9, "world.water_available", 1.0)
FOOD = Event(0.0, 1e9, "world.food_available", 1.0)

_KEYS = ("world.stimulus", "intero.pain", "extero.threat")


class _Bench:
    """Drives the module directly with scripted seen/felt streams."""

    DT = 0.1

    def __init__(self) -> None:
        self.bus = SignalBus()
        self.mod = Ownership(tau=20.0)
        self.port = BusPort(self.bus, self.mod.name, self.mod.writes)
        self.stim = BusPort(self.bus, "bench", _KEYS)
        self.bus.commit()
        self.mod.setup(self.port)
        self.bus.commit()

    def run(self, seconds: float, stream_of_t) -> float:
        """stream_of_t(t) -> (seen, felt). Returns final ownership."""
        for i in range(round(seconds / self.DT)):
            t = (i + 1) * self.DT
            seen, felt = stream_of_t(t)
            self.stim.write("world.stimulus", seen)
            self.stim.write("intero.pain", felt)
            self.stim.write("extero.threat", 0.0)
            self.port.time = t
            self.mod.step(self.DT, self.port)
            self.bus.commit()
        return self.bus.read(OWNERSHIP)


def _pulses(t: float, period: float, phase: float = 0.0) -> bool:
    """A 1-second pulse every ``period`` seconds, offset by ``phase``."""
    return (t + phase) % period < 1.0


def test_synchronous_stroking_builds_ownership_asynchronous_does_not():
    sync = _Bench().run(120.0, lambda t: (1.0 if _pulses(t, 5.0) else 0.0, 1.0 if _pulses(t, 5.0) else 0.0))
    async_ = _Bench().run(120.0, lambda t: (1.0 if _pulses(t, 5.0) else 0.0, 1.0 if _pulses(t, 5.0, 2.5) else 0.0))
    baseline = _Bench().run(120.0, lambda t: (0.0, 0.0))
    assert sync > 0.7  # synchronous stroking: the seen body becomes mine
    assert async_ < baseline + 0.05  # asynchrony never leaves the floor
    assert baseline < 0.15  # and the floor is low


@pytest.mark.slow
def test_a_threat_to_the_owned_body_appraises_as_a_threat_to_the_self():
    """The closed loop, whole organism: the same exteroceptive threat, with
    ownership built by synchronous stroking versus left at the floor by
    asynchrony — the owned body's threat reads clearly larger."""
    sync_events = [FOOD, WATER]
    async_events = [FOOD, WATER]
    for k in range(12):  # a stroke every 5 s for a minute
        t = 60.0 + k * 5.0
        sync_events.append(Event(t, t + 1.0, "world.stimulus", 1.0))
        sync_events.append(Event(t, t + 1.0, "world.damage", 0.8))
        async_events.append(Event(t, t + 1.0, "world.stimulus", 1.0))
        async_events.append(Event(t + 2.5, t + 3.5, "world.damage", 0.8))
    sync_events.append(Event(140.0, 145.0, "world.threat", 0.3))
    async_events.append(Event(140.0, 145.0, "world.threat", 0.3))

    def run(events: list[Event]) -> Recorder:
        engine: Engine = build_minimal_human(events, seed=0, overrides={"soma.nociception": {"injury_gain": 0.0001}})
        rec = Recorder((OWNERSHIP, APPRAISED), every=1.0)
        engine.observe(rec)
        engine.run(160.0)
        return rec

    synced, asynced = run(sync_events), run(async_events)
    own_sync = max(v for t, v in zip(synced.times(), synced.column(OWNERSHIP), strict=True) if t < 135.0)
    own_async = max(v for t, v in zip(asynced.times(), asynced.column(OWNERSHIP), strict=True) if t < 135.0)
    assert own_sync > own_async + 0.3  # the stroking built ownership only in sync

    def threat_peak(rec: Recorder) -> float:
        return max(v for t, v in zip(rec.times(), rec.column(APPRAISED), strict=True) if 140.0 <= t < 150.0)

    assert threat_peak(synced) > threat_peak(asynced) + 0.1  # ...and its threat reads larger
