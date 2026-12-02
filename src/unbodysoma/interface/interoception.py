"""Interoception: the mind's (noisy, normalized) view of the body's internal state.

Predictive coding lives in the interface per ADR-0014. Every homeostatic
channel publishes, alongside the felt level, a running **prediction**, a
**precision** weight, and the precision-weighted **prediction error**; the felt
level is ``prediction + precision * (sensed - prediction)``.

- **cardiac**: a predicted heart rate stops registering (the exercise
  adaptation: sustained exertion is much less arousing than the same rate
  appearing unexpectedly), while vigilance raises precision and amplifies the
  same error (the anxiety over-read of cardiac signals, Paulus & Stein 2006).
- **pain**: a tonic ache adapts in salience, not in intensity, and vigilance
  amplifies the same nociceptive input (anxiety-induced hyperalgesia, Rhudy &
  Meagher 2000). Peripheral sensitization (wind-up) stays in the nociception
  module below; this layer is the central precision on top of it.
- **water / energy**: a standing need stops being news while the deficit
  itself (and the drive it feeds) is fully felt at every moment; a sudden
  drink or meal flips the sign of the error — relief as a negative
  interoceptive prediction error.
- **thermal**: the same machinery on a signed channel — a cold onset is news,
  standing cold stops being it, while the felt deviation (and the defense it
  drives) never adapts away.
- **sleep**: pressure accumulates over hours, so the prediction tracks it on
  an hours-scale time constant — the normal two-process build-up is almost
  perfectly predicted, and the error grows only on genuine surprises
  (a missed night's sleep).

The circadian channel is deliberately not migrated: it is a timing signal of
the allostatic schedule, not a homeostatic state to be predicted (the
anticipation module already learns its profile).

Anchors: Seth, Suzuki & Critchley (2012), Feldman & Friston (2010).
Acceptance: tests/test_interoception.py.
"""

from __future__ import annotations

import math
import random
from typing import Any

from ..core import BusPort, Module, ParamSpec, SignalSpec, clamp

_CHANNELS = ("cardiac_arousal", "energy_deficit", "water_deficit", "thermal", "sleep_pressure", "circadian", "pain")

# Signal-key prefixes of the predictively coded channels (intero.<prefix>_{prediction,...}).
_PREDICTED = {
    "cardiac_arousal": "cardiac",
    "energy_deficit": "energy",
    "water_deficit": "water",
    "thermal": "thermal",
    "sleep_pressure": "sleep",
    "pain": "pain",
}


class Interoception(Module):
    """Maps raw physiological variables to normalized [0, 1] interoceptive signals.

    The psyche layer never reads ``soma.*`` directly; it only sees these
    signals, with every homeostatic channel carrying the value/precision pair
    of interoceptive predictive coding (ADR-0014).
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
        "motor.exertion",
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
            "Felt shortage of energy (store minus satiety plus glucose dip; precision-weighted)",
        ),
        SignalSpec("intero.energy_prediction", "normalized", 0.0, 1.0, "Predicted energy deficit (learned level)"),
        SignalSpec("intero.energy_precision", "normalized", 0.0, 1.0, "Precision weight on energy prediction error"),
        SignalSpec("intero.energy_error", "normalized", -1.0, 1.0, "Precision-weighted energy prediction error"),
        SignalSpec("intero.water_deficit", "normalized", 0.0, 1.0, "Felt shortage of water (precision-weighted)"),
        SignalSpec("intero.water_prediction", "normalized", 0.0, 1.0, "Predicted water deficit (learned level)"),
        SignalSpec("intero.water_precision", "normalized", 0.0, 1.0, "Precision weight on water prediction error"),
        SignalSpec("intero.water_error", "normalized", -1.0, 1.0, "Precision-weighted water prediction error"),
        SignalSpec(
            "intero.thermal", "normalized", -1.0, 1.0, "Felt body temperature (- cold, + hot; precision-weighted)"
        ),
        SignalSpec("intero.thermal_prediction", "normalized", -1.0, 1.0, "Predicted body temperature (learned level)"),
        SignalSpec("intero.thermal_precision", "normalized", 0.0, 1.0, "Precision weight on thermal prediction error"),
        SignalSpec("intero.thermal_error", "normalized", -1.0, 1.0, "Precision-weighted thermal prediction error"),
        SignalSpec(
            "intero.sleep_pressure",
            "normalized",
            0.0,
            1.0,
            "Felt tiredness (homeostatic sleep pressure; precision-weighted)",
        ),
        SignalSpec("intero.sleep_prediction", "normalized", 0.0, 1.0, "Predicted sleep pressure (learned level)"),
        SignalSpec("intero.sleep_precision", "normalized", 0.0, 1.0, "Precision weight on sleep prediction error"),
        SignalSpec("intero.sleep_error", "normalized", -1.0, 1.0, "Precision-weighted sleep prediction error"),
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
            "w_efference",
            0.7,
            "",
            0.0,
            1.0,
            "Cardiac arousal predicted per unit of motor exertion (the efference copy models the plant)",
            source="matches the cardio module's k_exertion 70 bpm over the 100 bpm felt span",
        ),
        ParamSpec(
            "tau_efference",
            40.0,
            "s",
            5.0,
            300.0,
            "Rise time of the exertion-driven cardiac prediction (the plant's slow component)",
            source="matches the cardio module's exertion_tau_rise",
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
            120.0,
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
        ParamSpec(
            "tau_energy_prediction",
            120.0,
            "s",
            30.0,
            7200.0,
            "Time constant of the learned energy-deficit prediction (a standing hunger stops being news in minutes)",
        ),
        ParamSpec(
            "energy_precision_base",
            0.8,
            "",
            0.0,
            1.0,
            "Energy precision at rest (a glucose dip registers strongly)",
        ),
        ParamSpec(
            "w_energy_precision_ne",
            0.4,
            "",
            0.0,
            1.0,
            "Energy precision gained per unit norepinephrine vigilance",
        ),
        ParamSpec(
            "tau_thermal_prediction",
            300.0,
            "s",
            30.0,
            7200.0,
            "Time constant of the learned thermal prediction (a cold onset stops being news in minutes)",
        ),
        ParamSpec(
            "thermal_precision_base",
            0.8,
            "",
            0.0,
            1.0,
            "Thermal precision at rest (the defense reads the level, the news reads the error)",
        ),
        ParamSpec(
            "w_thermal_precision_ne",
            0.4,
            "",
            0.0,
            1.0,
            "Thermal precision gained per unit norepinephrine vigilance",
        ),
        ParamSpec(
            "tau_sleep_prediction",
            7200.0,
            "s",
            300.0,
            86400.0,
            "Time constant of the learned sleep prediction (hours-scale: the two-process build-up is well predicted)",
            source="sleep pressure accumulates over hours; a minutes-scale prediction would erase the signal",
        ),
        ParamSpec(
            "sleep_precision_base",
            0.8,
            "",
            0.0,
            1.0,
            "Sleep precision at rest (a missed night's sleep registers as growing error)",
        ),
        ParamSpec(
            "w_sleep_precision_ne",
            0.4,
            "",
            0.0,
            1.0,
            "Sleep precision gained per unit norepinephrine vigilance",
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
        w_efference: float = 0.7,
        tau_efference: float = 40.0,
        tau_cardiac_prediction: float = 240.0,
        precision_base: float = 0.6,
        w_precision_ne: float = 0.8,
        tau_pain_prediction: float = 300.0,
        pain_precision_base: float = 0.7,
        w_pain_precision_ne: float = 0.5,
        tau_water_prediction: float = 120.0,
        water_precision_base: float = 0.8,
        w_water_precision_ne: float = 0.4,
        tau_energy_prediction: float = 120.0,
        energy_precision_base: float = 0.8,
        w_energy_precision_ne: float = 0.4,
        tau_thermal_prediction: float = 300.0,
        thermal_precision_base: float = 0.8,
        w_thermal_precision_ne: float = 0.4,
        tau_sleep_prediction: float = 7200.0,
        sleep_precision_base: float = 0.8,
        w_sleep_precision_ne: float = 0.4,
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
        self.w_efference = w_efference
        self.tau_efference = tau_efference
        self.tau_cardiac_prediction = tau_cardiac_prediction
        self.efference = 0.0
        self.precision_base = precision_base
        self.w_precision_ne = w_precision_ne
        self.tau_pain_prediction = tau_pain_prediction
        self.pain_precision_base = pain_precision_base
        self.w_pain_precision_ne = w_pain_precision_ne
        self.tau_water_prediction = tau_water_prediction
        self.water_precision_base = water_precision_base
        self.w_water_precision_ne = w_water_precision_ne
        self.tau_energy_prediction = tau_energy_prediction
        self.energy_precision_base = energy_precision_base
        self.w_energy_precision_ne = w_energy_precision_ne
        self.tau_thermal_prediction = tau_thermal_prediction
        self.thermal_precision_base = thermal_precision_base
        self.w_thermal_precision_ne = w_thermal_precision_ne
        self.tau_sleep_prediction = tau_sleep_prediction
        self.sleep_precision_base = sleep_precision_base
        self.w_sleep_precision_ne = w_sleep_precision_ne
        self.seed = seed
        # One random stream per channel, so adding a channel never changes the noise of the others.
        self._rngs = {c: random.Random(seed if c == "cardiac_arousal" else f"{seed}:{c}") for c in _CHANNELS}
        self.predictions = {c: 0.0 for c in _PREDICTED}
        self._ticks = 0  # the first two ticks seed every prediction at its current level:
        # on tick 1 the double-buffered bus still reads all zeros (writes
        # commit at tick end), so seeding waits for the first real inputs.

    def get_state(self) -> dict[str, Any]:
        return {
            "rngs": {channel: rng.getstate() for channel, rng in self._rngs.items()},
            "predictions": dict(self.predictions),
            "ticks": self._ticks,
            "efference": self.efference,
        }

    def set_state(self, state: dict[str, Any]) -> None:
        for channel, rng_state in state["rngs"].items():
            self._rngs[channel].setstate(rng_state)
        self.predictions.update(state.get("predictions", {}))
        self._ticks = state.get("ticks", 2 if state.get("warmed", False) else 0)
        self.efference = state.get("efference", 0.0)

    def _sense(self, port: BusPort, channel: str, value: float, lo: float = 0.0, hi: float = 1.0) -> None:
        sensed = clamp(value + self._rngs[channel].gauss(0.0, self.noise), lo, hi)
        port.write(f"intero.{channel}", sensed)

    def _predictive(
        self,
        port: BusPort,
        dt: float,
        channel: str,
        raw: float,
        tau: float,
        base: float,
        w_ne: float,
        ne: float,
        lo: float = 0.0,
        hi: float = 1.0,
        offset: float = 0.0,
    ) -> None:
        """Publish the value/precision triplet of one channel and update its prediction.

        ``offset`` is a known, currently-driven component of the expected level
        (the efference copy): the learned baseline tracks the sensed value
        minus it, and the published prediction includes it."""
        sensed = clamp(raw + self._rngs[channel].gauss(0.0, self.noise), lo, hi)
        prediction = self.predictions[channel]
        if self._ticks < 2:
            self.predictions[channel] = clamp(sensed - offset, lo, hi)  # start calibrated
            return
        precision = clamp(base + w_ne * ne)
        error = precision * (sensed - prediction - offset)
        prefix = _PREDICTED[channel]
        port.write(f"intero.{channel}", clamp(prediction + offset + error, lo, hi))
        port.write(f"intero.{prefix}_prediction", clamp(prediction + offset, lo, hi))
        port.write(f"intero.{prefix}_precision", precision)
        port.write(f"intero.{prefix}_error", clamp(error, -1.0, 1.0))
        self.predictions[channel] = prediction + (sensed - offset - prediction) * dt / tau

    def step(self, dt: float, port: BusPort) -> None:
        heart_rate = port.read("soma.cardio.heart_rate")

        reserve = port.read("soma.metabolism.energy_reserve")
        fed = clamp((port.read("soma.metabolism.insulin") - self.satiety_basal) / self.satiety_span)
        dip = clamp((self.dip_level - port.read("soma.metabolism.glucose")) / self.dip_span)
        energy = clamp(1.0 - reserve - self.w_satiety * fed + self.w_dip * dip)
        ne = port.read("neuro.norepinephrine")
        # Every homeostatic channel carries the value/precision pair (ADR-0014):
        # the felt level is the prediction plus the precision-weighted error, so
        # a predicted level fades from the news while vigilance amplifies what
        # remains unpredicted — and the levels themselves never adapt away.
        # The cardiac prediction carries an efference copy (the re-afference
        # principle, von Holst & Mittelstaedt 1950; Blakemore, Wolpert & Frith
        # 1998): the body predicts its own motor-driven rise, so self-generated
        # cardiac change is absorbed immediately while an identical external
        # rise registers in full - the minimal self/other distinction.
        exertion = port.read("motor.exertion")
        self.efference += (exertion - self.efference) * dt / self.tau_efference
        efference_offset = self.w_efference * (0.25 * exertion + 0.75 * self.efference)
        self._predictive(
            port,
            dt,
            "cardiac_arousal",
            (heart_rate - self.resting_bpm) / self.bpm_span,
            self.tau_cardiac_prediction,
            self.precision_base,
            self.w_precision_ne,
            ne,
            offset=efference_offset,
        )
        self._predictive(
            port,
            dt,
            "energy_deficit",
            energy,
            self.tau_energy_prediction,
            self.energy_precision_base,
            self.w_energy_precision_ne,
            ne,
        )
        self._predictive(
            port,
            dt,
            "water_deficit",
            1.0 - port.read("soma.fluid.hydration"),
            self.tau_water_prediction,
            self.water_precision_base,
            self.w_water_precision_ne,
            ne,
        )
        self._predictive(
            port,
            dt,
            "thermal",
            (port.read("soma.thermo.core_temperature") - self.comfortable_core) / self.thermal_span,
            self.tau_thermal_prediction,
            self.thermal_precision_base,
            self.w_thermal_precision_ne,
            ne,
            lo=-1.0,
            hi=1.0,
        )
        self._predictive(
            port,
            dt,
            "sleep_pressure",
            port.read("soma.sleep.pressure"),
            self.tau_sleep_prediction,
            self.sleep_precision_base,
            self.w_sleep_precision_ne,
            ne,
        )
        self._sense(port, "circadian", port.read("soma.circadian.drive"), -1.0, 1.0)
        self._predictive(
            port,
            dt,
            "pain",
            port.read("soma.nociception.pain"),
            self.tau_pain_prediction,
            self.pain_precision_base,
            self.w_pain_precision_ne,
            ne,
        )
        self._ticks += 1
