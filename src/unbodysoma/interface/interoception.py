"""Interoception: the mind's (noisy, normalized) view of the body's internal state.

Predictive coding lives in the interface per ADR-0014, one channel at a
time. Each migrated channel publishes, alongside the felt level, a running
**prediction**, a **precision** weight, and the precision-weighted **prediction
error**; the felt level is ``prediction + precision * (sensed - prediction)``.

- **cardiac**: a predicted heart rate stops registering (the exercise
  adaptation: sustained exertion is much less arousing than the same rate
  appearing unexpectedly), while vigilance raises precision and amplifies the
  same error (the anxiety over-read of cardiac signals, Paulus & Stein 2006).
- **pain**: the same machinery — a repeated identical burst stops being news,
  and vigilance amplifies the same nociceptive input (anxiety-induced
  hyperalgesia, Rhudy & Meagher 2000). Peripheral sensitization (wind-up)
  stays in the nociception module below; this layer is the central precision
  on top of it.
- **water**: thirst adapts in salience like pain — the onset of a deficit is
  news, a standing one stops being it, while the deficit itself (and the
  drive it feeds) is fully felt at every moment.

Anchors: Seth, Suzuki & Critchley (2012), Feldman & Friston (2010).
Acceptance: tests/test_interoception.py.
"""

from __future__ import annotations

import math
import random
from typing import Any

from ..core import BusPort, Module, ParamSpec, SignalSpec, clamp

_CHANNELS = ("cardiac_arousal", "energy_deficit", "water_deficit", "thermal", "sleep_pressure", "circadian", "pain")


class Interoception(Module):
    """Maps raw physiological variables to normalized [0, 1] interoceptive signals.

    The psyche layer never reads ``soma.*`` directly; it only sees these
    signals. The cardiac channel additionally carries the value/precision
    pair of interoceptive predictive coding; the other channels migrate one
    at a time (ADR-0014).
    """

    name = "interface.interoception"
    rate_hz = 10.0
    reads = (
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
    )
    signal_specs = (
        SignalSpec("intero.cardiac_arousal", "normalized", 0.0, 1.0, "Felt cardiac activation (precision-weighted)"),
        SignalSpec("intero.cardiac_prediction", "normalized", 0.0, 1.0, "Predicted cardiac activation (learned level)"),
        SignalSpec("intero.cardiac_precision", "normalized", 0.0, 1.0, "Precision weight on cardiac prediction error"),
        SignalSpec("intero.cardiac_error", "normalized", -1.0, 1.0, "Precision-weighted cardiac prediction error"),
        SignalSpec(
            "intero.energy_deficit",
            "normalized",
            0.0,
            1.0,
            "Felt shortage of energy (store minus satiety plus glucose dip)",
        ),
        SignalSpec("intero.water_deficit", "normalized", 0.0, 1.0, "Felt shortage of water (precision-weighted)"),
        SignalSpec("intero.water_prediction", "normalized", 0.0, 1.0, "Predicted water deficit (learned level)"),
        SignalSpec("intero.water_precision", "normalized", 0.0, 1.0, "Precision weight on water prediction error"),
        SignalSpec("intero.water_error", "normalized", -1.0, 1.0, "Precision-weighted water prediction error"),
        SignalSpec("intero.thermal", "normalized", -1.0, 1.0, "Felt body temperature (- cold, + hot)"),
        SignalSpec("intero.sleep_pressure", "normalized", 0.0, 1.0, "Felt tiredness (homeostatic sleep pressure)"),
        SignalSpec("intero.circadian", "normalized", -1.0, 1.0, "Felt circadian alerting signal"),
        SignalSpec("intero.pain", "normalized", 0.0, 1.0, "Felt pain (precision-weighted)"),
        SignalSpec("intero.pain_prediction", "normalized", 0.0, 1.0, "Predicted pain (learned level)"),
        SignalSpec("intero.pain_precision", "normalized", 0.0, 1.0, "Precision weight on pain prediction error"),
        SignalSpec("intero.pain_error", "normalized", -1.0, 1.0, "Precision-weighted pain prediction error"),
    )
    writes = tuple(s.key for s in signal_specs)
    params = (
        ParamSpec("resting_bpm", 60.0, "bpm", 30.0, 120.0, "Heart rate felt as zero activation"),
        ParamSpec("bpm_span", 100.0, "bpm", 10.0, 250.0, "Heart-rate rise felt as full activation"),
        ParamSpec("comfortable_core", 37.0, "°C", 35.0, 39.0, "Core temperature felt as neither cold nor hot"),
        ParamSpec("thermal_span", 2.0, "°C", 0.1, 10.0, "Core deviation felt as extreme cold or heat"),
        ParamSpec(
            "satiety_basal",
            8.0,
            "μU/mL",
            0.0,
            60.0,
            "Insulin felt as no satiety (fasting level)",
            source="matches the metabolism module's fasting insulin",
        ),
        ParamSpec(
            "satiety_span",
            20.0,
            "μU/mL",
            1.0,
            200.0,
            "Insulin rise above fasting felt as fully fed",
            source="calibrated: a meal's incretin phase satiates within ~10–15 min",
        ),
        ParamSpec(
            "w_satiety",
            0.4,
            "",
            0.0,
            1.0,
            "Share of the store deficit suppressed while fully fed",
        ),
        ParamSpec(
            "dip_level",
            85.0,
            "mg/dL",
            40.0,
            120.0,
            "Glucose below this starts to feel acutely hungry",
            source="below the defended fasting level (90): a real dip, not just fasting",
        ),
        ParamSpec("dip_span", 20.0, "mg/dL", 5.0, 80.0, "Glucose drop below the dip level felt as maximal"),
        ParamSpec(
            "w_dip",
            0.5,
            "",
            0.0,
            2.0,
            "Extra deficit per unit glucose dip (acute hunger beyond the store deficit)",
        ),
        ParamSpec(
            "noise", 0.01, "normalized", 0.0, 1.0, "SD of interoceptive noise (inverse of interoceptive accuracy)"
        ),
        ParamSpec(
            "tau_cardiac_prediction",
            240.0,
            "s",
            30.0,
            7200.0,
            "Time constant of the learned cardiac prediction (minutes-scale: exercise adapts, a missed beat does not)",
            source="calibrated: sustained exertion stops feeling novel within a few minutes",
        ),
        ParamSpec(
            "precision_base",
            0.6,
            "",
            0.0,
            1.0,
            "Cardiac precision at rest (share of the prediction error that is felt)",
        ),
        ParamSpec(
            "w_precision_ne",
            0.8,
            "",
            0.0,
            1.0,
            "Cardiac precision gained per unit norepinephrine vigilance (anxiety over-reads the heart)",
            source="Paulus & Stein 2006: anxious states amplify interoceptive signals",
        ),
        ParamSpec(
            "tau_pain_prediction",
            300.0,
            "s",
            30.0,
            7200.0,
            "Time constant of the learned pain prediction (tonic ache stops being news in minutes)",
        ),
        ParamSpec(
            "pain_precision_base",
            0.7,
            "",
            0.0,
            1.0,
            "Pain precision at rest (pain stays vivid: the base outranks the cardiac one)",
        ),
        ParamSpec(
            "w_pain_precision_ne",
            0.5,
            "",
            0.0,
            1.0,
            "Pain precision gained per unit norepinephrine vigilance (anxiety-induced hyperalgesia)",
            source="Rhudy & Meagher 2000: fear/anxiety moderate human pain reactivity",
        ),
        ParamSpec(
            "tau_water_prediction",
            300.0,
            "s",
            30.0,
            7200.0,
            "Time constant of the learned water-deficit prediction (a standing thirst stops being news in minutes)",
        ),
        ParamSpec(
            "water_precision_base",
            0.8,
            "",
            0.0,
            1.0,
            "Water precision at rest (thirst onset registers strongly)",
        ),
        ParamSpec(
            "w_water_precision_ne",
            0.4,
            "",
            0.0,
            1.0,
            "Water precision gained per unit norepinephrine vigilance",
        ),
        ParamSpec("seed", 1, "", 0, math.inf, "Random seed of the noise", source="run setting"),
    )

    def __init__(
        self,
        resting_bpm: float = 60.0,
        bpm_span: float = 100.0,
        comfortable_core: float = 37.0,
        thermal_span: float = 2.0,
        satiety_basal: float = 8.0,
        satiety_span: float = 20.0,
        w_satiety: float = 0.4,
        dip_level: float = 85.0,
        dip_span: float = 20.0,
        w_dip: float = 0.5,
        noise: float = 0.01,
        tau_cardiac_prediction: float = 240.0,
        precision_base: float = 0.6,
        w_precision_ne: float = 0.8,
        tau_pain_prediction: float = 300.0,
        pain_precision_base: float = 0.7,
        w_pain_precision_ne: float = 0.5,
        tau_water_prediction: float = 300.0,
        water_precision_base: float = 0.8,
        w_water_precision_ne: float = 0.4,
        seed: int = 1,
    ) -> None:
        self.resting_bpm = resting_bpm
        self.bpm_span = bpm_span
        self.comfortable_core = comfortable_core
        self.thermal_span = thermal_span
        self.satiety_basal = satiety_basal
        self.satiety_span = satiety_span
        self.w_satiety = w_satiety
        self.dip_level = dip_level
        self.dip_span = dip_span
        self.w_dip = w_dip
        self.noise = noise
        self.tau_cardiac_prediction = tau_cardiac_prediction
        self.precision_base = precision_base
        self.w_precision_ne = w_precision_ne
        self.tau_pain_prediction = tau_pain_prediction
        self.pain_precision_base = pain_precision_base
        self.w_pain_precision_ne = w_pain_precision_ne
        self.tau_water_prediction = tau_water_prediction
        self.water_precision_base = water_precision_base
        self.w_water_precision_ne = w_water_precision_ne
        self.seed = seed
        self.cardiac_prediction = 0.0
        self.pain_prediction = 0.0
        self.water_prediction = 0.0
        # One random stream per channel, so adding a channel never changes the noise of the others.
        self._rngs = {c: random.Random(seed if c == "cardiac_arousal" else f"{seed}:{c}") for c in _CHANNELS}

    def get_state(self) -> dict[str, Any]:
        return {
            "rngs": {channel: rng.getstate() for channel, rng in self._rngs.items()},
            "cardiac_prediction": self.cardiac_prediction,
            "pain_prediction": self.pain_prediction,
            "water_prediction": self.water_prediction,
        }

    def set_state(self, state: dict[str, Any]) -> None:
        for channel, rng_state in state["rngs"].items():
            self._rngs[channel].setstate(rng_state)
        self.cardiac_prediction = state.get("cardiac_prediction", 0.0)
        self.pain_prediction = state.get("pain_prediction", 0.0)
        self.water_prediction = state.get("water_prediction", 0.0)

    def _sense(self, port: BusPort, channel: str, value: float, lo: float = 0.0, hi: float = 1.0) -> None:
        sensed = clamp(value + self._rngs[channel].gauss(0.0, self.noise), lo, hi)
        port.write(f"intero.{channel}", sensed)

    def step(self, dt: float, port: BusPort) -> None:
        heart_rate = port.read("soma.cardio.heart_rate")
        reserve = port.read("soma.metabolism.energy_reserve")
        fed = clamp((port.read("soma.metabolism.insulin") - self.satiety_basal) / self.satiety_span)
        dip = clamp((self.dip_level - port.read("soma.metabolism.glucose")) / self.dip_span)
        energy = clamp(1.0 - reserve - self.w_satiety * fed + self.w_dip * dip)
        ne = port.read("neuro.norepinephrine")
        # The cardiac channel carries the value/precision pair (ADR-0014): the
        # felt level is the prediction plus the precision-weighted error, so a
        # predicted elevation fades from awareness while vigilance amplifies
        # what remains unpredicted.
        sensed = clamp(
            (heart_rate - self.resting_bpm) / self.bpm_span + self._rngs["cardiac_arousal"].gauss(0.0, self.noise)
        )
        precision = clamp(self.precision_base + self.w_precision_ne * ne)
        error = precision * (sensed - self.cardiac_prediction)
        port.write("intero.cardiac_arousal", clamp(self.cardiac_prediction + error))
        port.write("intero.cardiac_prediction", clamp(self.cardiac_prediction))
        port.write("intero.cardiac_precision", precision)
        port.write("intero.cardiac_error", clamp(error, -1.0, 1.0))
        self.cardiac_prediction += (sensed - self.cardiac_prediction) * dt / self.tau_cardiac_prediction
        self._sense(port, "energy_deficit", energy)
        # The water channel carries the value/precision pair: a standing
        # thirst stops being news while the deficit (and its drive) is fully
        # felt at every moment.
        sensed_water = clamp(
            1.0 - port.read("soma.fluid.hydration") + self._rngs["water_deficit"].gauss(0.0, self.noise)
        )
        water_precision = clamp(self.water_precision_base + self.w_water_precision_ne * ne)
        water_error = water_precision * (sensed_water - self.water_prediction)
        port.write("intero.water_deficit", clamp(self.water_prediction + water_error))
        port.write("intero.water_prediction", clamp(self.water_prediction))
        port.write("intero.water_precision", water_precision)
        port.write("intero.water_error", clamp(water_error, -1.0, 1.0))
        self.water_prediction += (sensed_water - self.water_prediction) * dt / self.tau_water_prediction
        felt = (port.read("soma.thermo.core_temperature") - self.comfortable_core) / self.thermal_span
        self._sense(port, "thermal", felt, -1.0, 1.0)
        self._sense(port, "sleep_pressure", port.read("soma.sleep.pressure"))
        self._sense(port, "circadian", port.read("soma.circadian.drive"), -1.0, 1.0)
        # The pain channel carries the same value/precision pair: a repeated
        # burst loses its error as the prediction absorbs it, and vigilance
        # amplifies what remains unpredicted (anxiety-induced hyperalgesia).
        sensed_pain = clamp(port.read("soma.nociception.pain") + self._rngs["pain"].gauss(0.0, self.noise))
        pain_precision = clamp(self.pain_precision_base + self.w_pain_precision_ne * ne)
        pain_error = pain_precision * (sensed_pain - self.pain_prediction)
        port.write("intero.pain", clamp(self.pain_prediction + pain_error))
        port.write("intero.pain_prediction", clamp(self.pain_prediction))
        port.write("intero.pain_precision", pain_precision)
        port.write("intero.pain_error", clamp(pain_error, -1.0, 1.0))
        self.pain_prediction += (sensed_pain - self.pain_prediction) * dt / self.tau_pain_prediction
