"""Metacognition: confidence in one's own interoceptive model.

The second-order read the ADR-0015 route calls for: how well the mind's
model of its body is tracking, as a signal the rest of the mind can use.
Confidence is one minus the normalized mean of the published interoceptive
prediction errors - a body that keeps surprising its owner reads as low
confidence - smoothed on a minutes scale and consumed by action selection
(uncertain states soften the choice temperature: less decisive, more
exploratory; Fleming & Lau 2014 for the measurement framing, Garfinkel et
al. 2013 for the interoception-confidence link). Acceptance:
tests/test_metacognition.py; equations: docs/PSYCHE.md §4.14.
"""

from __future__ import annotations

from ..core import BusPort, Module, ParamSpec, SignalSpec, clamp, relax

_ERRORS = (
    "intero.cardiac_error",
    "intero.pain_error",
    "intero.energy_error",
    "intero.water_error",
    "intero.thermal_error",
    "intero.sleep_error",
)


class Metacognition(Module):
    """Confidence: how well the interoceptive model is tracking the body."""

    name = "psyche.metacognition"
    rate_hz = 10.0
    reads = _ERRORS
    signal_specs = (
        SignalSpec("psyche.self.confidence", "normalized", 0.0, 1.0, "Confidence in one's own interoceptive model"),
    )
    writes = tuple(s.key for s in signal_specs)
    params = (
        ParamSpec(
            "error_scale",
            0.2,
            "",
            0.01,
            1.0,
            "Mean absolute prediction error that reads as zero confidence",
            source="calibrated: a single strong surprise (error ~0.2) empties the reading",
        ),
        ParamSpec(
            "tau",
            120.0,
            "s",
            5.0,
            3600.0,
            "Smoothing of the confidence reading (a minutes-scale state, not a spike)",
        ),
    )
    state_fields = ("confidence",)

    def __init__(self, error_scale: float = 0.2, tau: float = 120.0) -> None:
        self.error_scale = error_scale
        self.tau = tau
        self.confidence = 1.0

    def setup(self, port: BusPort) -> None:
        port.write("psyche.self.confidence", self.confidence)

    def step(self, dt: float, port: BusPort) -> None:
        mean_abs_error = sum(abs(port.read(key)) for key in _ERRORS) / len(_ERRORS)
        target = clamp(1.0 - mean_abs_error / self.error_scale)
        self.confidence = relax(self.confidence, target, dt, self.tau)
        port.write("psyche.self.confidence", self.confidence)
