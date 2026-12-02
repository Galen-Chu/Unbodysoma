"""Body ownership: the self-model's coherence read (Phase 6, slice 3).

The minimal honest form of the rubber-hand lineage (Botvinick & Cohen
1998; the interoceptive variant in Aspell et al. 2013): ownership of a
seen body is the running temporal coherence between the visual signal
that presents it (``world.stimulus``) and the felt signal from one's own
body (``intero.pain``). Synchronous stroking drives ownership up;
asynchrony lets it fall toward the floor (one's own felt body is always
minimally one's own). The consumer is appraisal: an environmental threat
reads as a threat to the self in proportion to ownership — the engine's
form of the physiological response to a threat aimed at the rubber hand
(Armel & Ramachandran 2003). Equations: docs/PSYCHE.md §4.15;
acceptance: tests/test_ownership.py.
"""

from __future__ import annotations

from ..core import BusPort, Module, ParamSpec, SignalSpec, clamp, relax

_EDGE = 0.1  # a stream's rising edge: crosses this from below


class Ownership(Module):
    """Ownership of the seen body: visual-felt temporal coherence."""

    name = "psyche.ownership"
    rate_hz = 10.0
    reads = (
        "world.stimulus",
        "intero.pain",
        "extero.threat",
    )
    signal_specs = (
        SignalSpec(
            "psyche.self.ownership", "normalized", 0.0, 1.0, "Ownership of the seen body (visual-felt coherence)"
        ),
        SignalSpec(
            "psyche.self.threat_to_owned",
            "normalized",
            0.0,
            1.0,
            "Exteroceptive threat appraised as a threat to the owned body",
        ),
    )
    writes = tuple(s.key for s in signal_specs)
    params = (
        ParamSpec(
            "coincidence_window",
            1.0,
            "s",
            0.1,
            10.0,
            "Lag within which a felt event counts as coincident with a seen one",
            source="the illusion breaks down beyond ~1 s of stroking asynchrony",
        ),
        ParamSpec(
            "tau_events",
            30.0,
            "s",
            2.0,
            300.0,
            "Time constant of the event-rate estimates the coherence divides",
        ),
        ParamSpec(
            "tau",
            60.0,
            "s",
            5.0,
            600.0,
            "Time constant of the ownership reading (integrates minutes of experience)",
        ),
        ParamSpec(
            "w_threat",
            0.8,
            "",
            0.0,
            2.0,
            "Share of an exteroceptive threat that reads as a threat to self at full ownership",
        ),
        ParamSpec(
            "ownership_floor",
            0.1,
            "normalized",
            0.0,
            1.0,
            "Resting ownership (absent a seen body the felt one stays minimally one's own)",
        ),
    )
    state_fields = (
        "ownership",
        "prev_seen",
        "prev_felt",
        "last_seen_t",
        "last_felt_t",
        "seen_rate",
        "felt_rate",
        "matched_rate",
    )

    def __init__(
        self,
        coincidence_window: float = 1.0,
        tau_events: float = 30.0,
        tau: float = 60.0,
        w_threat: float = 0.8,
        ownership_floor: float = 0.1,
    ) -> None:
        self.coincidence_window = coincidence_window
        self.tau_events = tau_events
        self.tau = tau
        self.w_threat = w_threat
        self.ownership_floor = ownership_floor
        self.ownership = self.ownership_floor
        self.prev_seen = 0.0
        self.prev_felt = 0.0
        self.last_seen_t = -1e9
        self.last_felt_t = -1e9
        # Relaxed event rates (events/s) and their matched subset.
        self.seen_rate = 0.0
        self.felt_rate = 0.0
        self.matched_rate = 0.0

    def setup(self, port: BusPort) -> None:
        self._publish(port)

    def step(self, dt: float, port: BusPort) -> None:
        t = port.time
        seen = port.read("world.stimulus")
        felt = port.read("intero.pain")

        seen_edge = seen > _EDGE >= self.prev_seen
        felt_edge = felt > _EDGE >= self.prev_felt
        self.prev_seen, self.prev_felt = seen, felt

        if seen_edge:
            self.last_seen_t = t
            self.seen_rate += 1.0 / self.tau_events
        if felt_edge:
            self.last_felt_t = t
            self.felt_rate += 1.0 / self.tau_events
        # A pair of edges within the window counts once: simultaneous edges
        # (the seen updated first, the felt matches it) or a short lag.
        if seen_edge or felt_edge:
            recent_seen = seen_edge or abs(t - self.last_seen_t) <= self.coincidence_window
            recent_felt = felt_edge or abs(t - self.last_felt_t) <= self.coincidence_window
            if recent_seen and recent_felt:
                self.matched_rate += 1.0 / self.tau_events

        decay = 1.0 - dt / self.tau_events
        self.seen_rate *= decay
        self.felt_rate *= decay
        self.matched_rate *= decay

        # Coherence: the matched share of the busier stream.
        busier = max(self.seen_rate, self.felt_rate)
        coherence = self.matched_rate / busier if busier > 1e-6 else 0.0
        target = clamp(self.ownership_floor + (1.0 - self.ownership_floor) * coherence)
        self.ownership = relax(self.ownership, target, dt, self.tau)
        self._publish(port)

    def _publish(self, port: BusPort) -> None:
        port.write("psyche.self.ownership", self.ownership)
        port.write("psyche.self.threat_to_owned", clamp(self.w_threat * self.ownership * port.read("extero.threat")))
