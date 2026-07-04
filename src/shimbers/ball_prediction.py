"""Lightweight physics ball prediction.

The live bot prefers the framework's own prediction when available, but this pure-numpy fallback
keeps the trainer and unit tests self-contained and powers the "twitching speed / ball prediction"
HUD overlay.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

GRAVITY = np.array([0.0, 0.0, -650.0])
BALL_RADIUS = 91.25
BALL_RESTITUTION = 0.6  # energy kept on a floor bounce
BALL_DRAG = 0.03  # per-second velocity damping
FLOOR_Z = BALL_RADIUS
CEILING_Z = 2044.0 - BALL_RADIUS


@dataclass
class PredictionSlice:
    time: float
    position: np.ndarray
    velocity: np.ndarray


def predict(
    position: np.ndarray,
    velocity: np.ndarray,
    *,
    num_steps: int,
    dt: float,
) -> list[PredictionSlice]:
    """Integrate the ball forward, bouncing off floor and ceiling.

    Returns one :class:`PredictionSlice` per step. This is deliberately simple (no wall/goal
    geometry) so it stays fast enough to run every tick at "twitching speed".
    """
    pos = np.asarray(position, dtype=float).copy()
    vel = np.asarray(velocity, dtype=float).copy()
    slices: list[PredictionSlice] = []
    t = 0.0
    for _ in range(num_steps):
        vel = vel + GRAVITY * dt
        vel *= 1.0 - BALL_DRAG * dt
        pos = pos + vel * dt
        if pos[2] < FLOOR_Z:
            pos[2] = FLOOR_Z
            vel[2] = -vel[2] * BALL_RESTITUTION
        elif pos[2] > CEILING_Z:
            pos[2] = CEILING_Z
            vel[2] = -vel[2] * BALL_RESTITUTION
        t += dt
        slices.append(PredictionSlice(time=t, position=pos.copy(), velocity=vel.copy()))
    return slices


def time_to_reach_height(slices: list[PredictionSlice], height: float) -> float | None:
    """First predicted time the ball crosses ``height`` on the way up (useful for air dribbles)."""
    for sl in slices:
        if sl.position[2] >= height and sl.velocity[2] > 0:
            return sl.time
    return None
