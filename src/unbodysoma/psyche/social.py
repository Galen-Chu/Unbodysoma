"""Social cognition: hearing another's calls (Phase 6, slice 5).

The receiver half of the expression layer: a conspecific's alarm call is
evidence of danger (the vervet semantics — Seyfarth, Cheney & Marler 1980;
the signaler-receiver framing in Seyfarth & Cheney 2003). The module relays
the heard-alarm input into a published social-alarm signal with a seconds
lag; appraisal consumes it as an additive threat term. In a single-organism
build the input is always silent (the module owns the signal and publishes
zero), so the layer is present but mute. The bridging itself — reading one
organism's ``motor.call_alarm`` and writing another's ``social.heard_alarm``
— lives in the population coordinator (``population.Population``), the only
place that can see two buses. Equations: docs/PSYCHE.md §4.17; acceptance:
tests/test_social.py.
"""

from __future__ import annotations

from ..core import BusPort, Module, ParamSpec, SignalSpec, relax


class SocialCognition(Module):
    """Relays heard conspecific calls into social signals."""

    name = "psyche.social"
    rate_hz = 10.0
    reads = ("social.heard_alarm",)
    signal_specs = (
        # The module owns the inbound signal so a strict engine sees it wired
        # even with no coordinator bridging anything into it.
        SignalSpec(
            "social.heard_alarm", "normalized", 0.0, 1.0, "Heard conspecific alarm call (bridged by the population)"
        ),
        SignalSpec("psyche.social.alarm", "normalized", 0.0, 1.0, "Relayed social alarm from a conspecific's call"),
    )
    writes = tuple(s.key for s in signal_specs)
    params = (
        ParamSpec(
            "tau",
            1.0,
            "s",
            0.05,
            60.0,
            "Relay lag of the social alarm behind the heard call",
        ),
    )
    state_fields = ("alarm",)

    def __init__(self, tau: float = 1.0) -> None:
        self.tau = tau
        self.alarm = 0.0

    def setup(self, port: BusPort) -> None:
        port.write("social.heard_alarm", 0.0)
        self._publish(port)

    def step(self, dt: float, port: BusPort) -> None:
        heard = port.read("social.heard_alarm")
        self.alarm = relax(self.alarm, heard, dt, self.tau)
        self._publish(port)

    def _publish(self, port: BusPort) -> None:
        port.write("psyche.social.alarm", self.alarm)
