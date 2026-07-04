"""Heuristic fallback controller + controls container.

When no trained policy is loaded, shimbers falls back to this hand-written aerial/ground controller
so the live bot is playable out of the box. It also implements the **air-roll for air dribbles**
behaviour the design asks for. A trained RocketSim policy, when present, overrides this.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Controls:
    throttle: float = 0.0
    steer: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0
    roll: float = 0.0
    jump: bool = False
    boost: bool = False
    handbrake: bool = False

    def clamp(self) -> Controls:
        for f in ("throttle", "steer", "pitch", "yaw", "roll"):
            setattr(self, f, float(np.clip(getattr(self, f), -1.0, 1.0)))
        return self


def _to_local(vec: np.ndarray, forward: np.ndarray, up: np.ndarray) -> np.ndarray:
    right = np.cross(up, forward)
    right /= np.linalg.norm(right) + 1e-9
    return np.array([np.dot(vec, forward), np.dot(vec, right), np.dot(vec, up)])


def drive_to(
    car_pos: np.ndarray,
    car_forward: np.ndarray,
    car_up: np.ndarray,
    target: np.ndarray,
    *,
    boost: bool = True,
) -> Controls:
    """Ground drive toward ``target``."""
    to_target = target - car_pos
    local = _to_local(to_target, car_forward, car_up)
    steer = float(np.clip(local[1] / 1000.0, -1.0, 1.0))
    c = Controls(throttle=1.0, steer=steer, boost=boost and abs(steer) < 0.4)
    c.handbrake = abs(steer) > 0.9
    return c.clamp()


def air_dribble_control(
    car_pos: np.ndarray,
    car_forward: np.ndarray,
    car_up: np.ndarray,
    ball_pos: np.ndarray,
) -> Controls:
    """Airborne control with **air roll** to keep the car's nose under the ball.

    Pitches toward the ball and rolls to keep the car upright relative to the ball so it can carry
    it (the core of an air dribble).
    """
    to_ball = ball_pos - car_pos
    local = _to_local(to_ball, car_forward, car_up)
    pitch = float(np.clip(local[2] / 500.0 - 0.2, -1.0, 1.0))
    yaw = float(np.clip(local[1] / 800.0, -1.0, 1.0))
    # air roll to level the car (keep 'up' pointing away from ground)
    roll = float(np.clip(-car_up[0], -1.0, 1.0))
    boost = local[0] > 0 and abs(pitch) < 0.5
    return Controls(pitch=pitch, yaw=yaw, roll=roll, boost=boost).clamp()
