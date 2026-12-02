"""Place memory: where it hurt stays dangerous, steering avoids it, and the
map picks the safer route before leaving.

A coarse grid of danger over the world, deposited by felt pain at the
organism's position and decaying over days (a hippocampus-flavoured spatial
memory in its minimal form — the cognitive map is a scalar field, not a
graph; O'Keefe & Nadel, 1978, for the lineage). Three outputs:

- **danger** at the current position and an **avoid** repulsion vector —
  the danger mass within a radius, pushing away — which navigation blends
  into goal-directed movement (the reactive layer);
- a **planned** direction: before committing to the direct route, the map
  evaluates candidate detour rays against the field and publishes the
  safest one — prospective route selection, the planning half of the
  cognitive map (Pfeiffer & Foster, 2013: place-cell sequences depict
  future paths to remembered goals; Tolman, 1948). Transparent when the
  direct route is safe.

Threat perception avoids what is *seen*; this avoids what was
*experienced*, and now also what lies *ahead*. Acceptance:
tests/test_place_memory.py; equations: docs/PSYCHE.md §4.10.
"""

from __future__ import annotations

import math

from ..core import BusPort, Module, ParamSpec, SignalSpec, clamp

_ROUTE_OFFSETS = (0.0, 0.6, -0.6, 1.15, -1.15)  # radians of the candidate detour rays


class PlaceMemory(Module):
    """A pain-deposited danger field over the world, read back as repulsion
    and as a planned detour direction."""

    name = "psyche.place_memory"
    rate_hz = 10.0
    reads = (
        "world.position_x",
        "world.position_y",
        "intero.pain",
        "extero.food_dir_x",
        "extero.food_dir_y",
        "extero.water_dir_x",
        "extero.water_dir_y",
        "extero.shelter_dir_x",
        "extero.shelter_dir_y",
    )
    signal_specs = (
        SignalSpec("psyche.place_memory.danger", "normalized", 0.0, 1.0, "Learned danger at the current position"),
        SignalSpec("psyche.place_memory.avoid_x", "unit", -1.0, 1.0, "Repulsion from nearby danger (x)"),
        SignalSpec("psyche.place_memory.avoid_y", "unit", -1.0, 1.0, "Repulsion from nearby danger (y)"),
        SignalSpec(
            "psyche.place_memory.route_danger", "normalized", 0.0, 1.0, "Danger along the direct route to the goal"
        ),
        SignalSpec("psyche.place_memory.planned_x", "unit", -1.0, 1.0, "Safest candidate route direction (x)"),
        SignalSpec("psyche.place_memory.planned_y", "unit", -1.0, 1.0, "Safest candidate route direction (y)"),
    )
    writes = tuple(s.key for s in signal_specs)
    config_args = ("width", "height")
    params = (
        ParamSpec(
            "deposit_rate",
            0.02,
            "1/s",
            0.0,
            1.0,
            "Danger gained per second of unit pain at the current cell",
            source="calibrated: about a minute of strong pain marks a place for days",
        ),
        ParamSpec(
            "tau_danger",
            259200.0,
            "s",
            3600.0,
            2.6e6,
            "Time constant of danger decay",
            source="days-scale persistence, as in learned place avoidance",
        ),
        ParamSpec(
            "avoid_radius",
            4.0,
            "cells",
            0.5,
            20.0,
            "Distance over which danger repels movement",
        ),
        ParamSpec(
            "look_ahead",
            9.0,
            "cells",
            1.0,
            20.0,
            "Length of the candidate route rays the map evaluates",
        ),
        ParamSpec(
            "route_danger_threshold",
            0.05,
            "",
            0.0,
            1.0,
            "Direct-route danger above which the planned detour engages",
            source="below it the planner is transparent and navigation is unchanged",
        ),
        ParamSpec("direction_seen", 0.5, "unit", 0.0, 1.0, "Length of a sensed goal direction that counts as known"),
    )
    state_fields = ("danger",)

    def __init__(
        self,
        width: float = 20.0,
        height: float = 20.0,
        deposit_rate: float = 0.02,
        tau_danger: float = 259200.0,
        avoid_radius: float = 4.0,
        look_ahead: float = 9.0,
        route_danger_threshold: float = 0.05,
        direction_seen: float = 0.5,
    ) -> None:
        self.width = width
        self.height = height
        self.deposit_rate = deposit_rate
        self.tau_danger = tau_danger
        self.avoid_radius = avoid_radius
        self.look_ahead = look_ahead
        self.route_danger_threshold = route_danger_threshold
        self.direction_seen = direction_seen
        self.danger = [0.0] * (int(width) * int(height))

    def _cell(self, x: float, y: float) -> tuple[int, int]:
        return int(x) % int(self.width), int(y) % int(self.height)

    def setup(self, port: BusPort) -> None:
        self._publish(port, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    def _goal_direction(self, port: BusPort) -> tuple[float, float] | None:
        """The strongest currently sensed goal direction (food / water / shelter)."""
        best = None
        best_norm = self.direction_seen
        for prefix in ("food", "water", "shelter"):
            x = port.read(f"extero.{prefix}_dir_x")
            y = port.read(f"extero.{prefix}_dir_y")
            norm = math.hypot(x, y)
            if norm >= best_norm:
                best, best_norm = (x / norm, y / norm), norm
        return best

    def _route_danger(self, x: float, y: float, theta: float) -> float:
        """Mean danger per cell along a straight ray from here toward ``theta``
        (normalized to the signal's declared range)."""
        total = 0.0
        px, py = float(x), float(y)
        w, h = int(self.width), int(self.height)
        cells = 0
        for _ in range(int(self.look_ahead)):
            px = (px + math.cos(theta)) % w
            py = (py + math.sin(theta)) % h
            total += self.danger[int(px) * h + int(py) % h]
            cells += 1
        return total / cells if cells else 0.0

    def step(self, dt: float, port: BusPort) -> None:
        x, y = port.read("world.position_x"), port.read("world.position_y")
        pain = port.read("intero.pain")

        decay = 1.0 - dt / self.tau_danger
        for i in range(len(self.danger)):
            self.danger[i] *= decay
        # The deposit is proportional to felt pain at the organism's cell
        # (nociception's own persistence limits how far a wound is carried).
        # A spatial kernel was tried and reverted 2026-12-01: with
        # sensitized pain it paints the whole map and the organism starves
        # (grid_72h, measured).
        i, j = self._cell(x, y)
        self.danger[i * int(self.height) + j] = clamp(
            self.danger[i * int(self.height) + j] + self.deposit_rate * pain * dt
        )

        # Repulsion: danger mass within the radius pushes away, nearer and
        # stronger cells more.
        ax = ay = 0.0
        radius = self.avoid_radius
        for ci in range(int(x - radius), int(x + radius) + 1):
            for cj in range(int(y - radius), int(y + radius) + 1):
                wi, wj = ci % int(self.width), cj % int(self.height)
                d = self.danger[wi * int(self.height) + wj]
                if d <= 0.0:
                    continue
                # Torus-aware offset from the organism to the danger cell.
                ox = (ci + 0.5 - x + self.width / 2) % self.width - self.width / 2
                oy = (cj + 0.5 - y + self.height / 2) % self.height - self.height / 2
                dist = math.hypot(ox, oy)
                if dist < 0.5 or dist > radius:
                    continue
                weight = d / (dist * dist)
                ax -= weight * ox / dist
                ay -= weight * oy / dist
        here = self.danger[i * int(self.height) + j]

        # Prospective routing: evaluate candidate rays toward the goal and
        # publish the safest one. Transparent when no goal is sensed or the
        # direct route is clean (navigation is then byte-for-byte unchanged).
        goal = self._goal_direction(port)
        if goal is None:
            px, py, route_danger = 0.0, 0.0, 0.0
        else:
            theta = math.atan2(goal[1], goal[0])
            integrals = [(offset, self._route_danger(x, y, theta + offset)) for offset in _ROUTE_OFFSETS]
            direct = integrals[0][1]
            route_danger = direct
            if direct > self.route_danger_threshold:
                best_offset, best_danger = min(integrals, key=lambda pair: pair[1])
                theta += best_offset * (1.0 if best_danger < direct else 0.0)
                px, py = math.cos(theta), math.sin(theta)
            else:
                px, py = goal

        self._publish(port, here, clamp(ax, -1.0, 1.0), clamp(ay, -1.0, 1.0), route_danger, px, py)

    def _publish(
        self, port: BusPort, danger: float, ax: float, ay: float, route_danger: float, px: float, py: float
    ) -> None:
        port.write("psyche.place_memory.danger", danger)
        port.write("psyche.place_memory.avoid_x", ax)
        port.write("psyche.place_memory.avoid_y", ay)
        port.write("psyche.place_memory.route_danger", route_danger)
        port.write("psyche.place_memory.planned_x", px)
        port.write("psyche.place_memory.planned_y", py)
