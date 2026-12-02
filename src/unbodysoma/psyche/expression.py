"""Expression: the body-constrained call layer (Phase 6, slice 4).

The minimal form of a language-expression layer that stays honest to its
literature: graded affective calls, not words. Vervet alarm calls are
semantically referential (Seyfarth, Cheney & Marler 1980) and mammalian
vocalization is driven by affective state through dedicated subcortical
pathways (Jürgens 2002); Darwin (1872) framed expression itself as the
body's direct readout. The module publishes three graded call
intensities — distress, contentment, alarm — each a smooth function of
the affective state, lagging it on a seconds scale (calls outlast the
flash that triggered them). The receiver side is future work (the
multi-organism batch): for now the layer exists, is body-constrained,
and is acceptance-tested against its mapping. Equations: docs/PSYCHE.md
§4.16; acceptance: tests/test_expression.py.
"""

from __future__ import annotations

from ..core import BusPort, Module, ParamSpec, SignalSpec, clamp, relax


class Expression(Module):
    """Graded affective calls: distress, contentment, alarm."""

    name = "psyche.expression"
    rate_hz = 10.0
    reads = (
        "psyche.affect.valence",
        "psyche.affect.arousal",
        "psyche.appraisal.threat",
    )
    signal_specs = (
        SignalSpec(
            "motor.call_distress", "normalized", 0.0, 1.0, "Distress call intensity (negative valence, aroused)"
        ),
        SignalSpec(
            "motor.call_contentment", "normalized", 0.0, 1.0, "Contentment call intensity (positive valence, calm)"
        ),
        SignalSpec("motor.call_alarm", "normalized", 0.0, 1.0, "Alarm call intensity (threat-driven)"),
    )
    writes = tuple(s.key for s in signal_specs)
    params = (
        ParamSpec(
            "valence_threshold",
            0.3,
            "normalized",
            0.0,
            1.0,
            "Valence magnitude beyond which a call is voiced (mild states stay silent)",
        ),
        ParamSpec(
            "threat_threshold",
            0.4,
            "normalized",
            0.0,
            1.0,
            "Appraised threat beyond which the alarm call is voiced",
            source="calibrated: aligned with the flee threshold — alarms accompany escape, not mild unease",
        ),
        ParamSpec(
            "tau",
            3.0,
            "s",
            0.1,
            60.0,
            "Lag of the calls behind the affective state (a call outlasts its trigger)",
        ),
    )
    state_fields = ("distress", "contentment", "alarm")

    def __init__(
        self,
        valence_threshold: float = 0.3,
        threat_threshold: float = 0.4,
        tau: float = 3.0,
    ) -> None:
        self.valence_threshold = valence_threshold
        self.threat_threshold = threat_threshold
        self.tau = tau
        self.distress = 0.0
        self.contentment = 0.0
        self.alarm = 0.0

    def setup(self, port: BusPort) -> None:
        self._publish(port)

    def step(self, dt: float, port: BusPort) -> None:
        valence = port.read("psyche.affect.valence")
        arousal = port.read("psyche.affect.arousal")
        threat = port.read("psyche.appraisal.threat")

        # Distress: bad and aroused (the cry, not the low mood).
        distress_target = clamp((-valence - self.valence_threshold) / (1.0 - self.valence_threshold)) * arousal
        # Contentment: good and calm (the purr, not the excitement).
        contentment_target = clamp((valence - self.valence_threshold) / (1.0 - self.valence_threshold)) * (
            1.0 - arousal
        )
        # Alarm: threat-driven, independent of valence (a call about the
        # world, not about the self).
        alarm_target = clamp((threat - self.threat_threshold) / (1.0 - self.threat_threshold))

        self.distress = relax(self.distress, distress_target, dt, self.tau)
        self.contentment = relax(self.contentment, contentment_target, dt, self.tau)
        self.alarm = relax(self.alarm, alarm_target, dt, self.tau)
        self._publish(port)

    def _publish(self, port: BusPort) -> None:
        port.write("motor.call_distress", self.distress)
        port.write("motor.call_contentment", self.contentment)
        port.write("motor.call_alarm", self.alarm)
