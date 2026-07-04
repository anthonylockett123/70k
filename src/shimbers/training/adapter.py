"""Adapt an rlgym/RocketSim ``GameState`` to :mod:`shimbers.rewards.state`.

Isolating the conversion here means the reward functions never import rlgym and stay unit-testable.
The attribute names follow rlgym-sim's ``GameState`` / ``PlayerData`` / ``PhysicsObject``.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..rewards.state import Car, Physics, State


def _physics(obj: Any) -> Physics:
    fwd = np.array([1.0, 0.0, 0.0])
    up = np.array([0.0, 0.0, 1.0])
    if hasattr(obj, "forward"):
        try:
            fwd = np.asarray(obj.forward(), dtype=float)
            up = np.asarray(obj.up(), dtype=float)
        except Exception:  # pragma: no cover
            pass
    return Physics(
        position=np.asarray(obj.position, dtype=float),
        velocity=np.asarray(obj.linear_velocity, dtype=float),
        angular_velocity=np.asarray(obj.angular_velocity, dtype=float),
        forward=fwd,
        up=up,
    )


def to_state(game_state: Any) -> State:
    cars = []
    for p in game_state.players:
        cars.append(
            Car(
                team=int(p.team_num),
                physics=_physics(p.car_data),
                on_ground=bool(p.on_ground),
                has_flip=bool(p.has_flip),
                boost=float(p.boost_amount),
                is_demoed=bool(p.is_demoed),
                ball_touched=bool(p.ball_touched),
            )
        )
    return State(
        ball=_physics(game_state.ball),
        cars=cars,
        blue_score=int(getattr(game_state, "blue_score", 0)),
        orange_score=int(getattr(game_state, "orange_score", 0)),
    )
