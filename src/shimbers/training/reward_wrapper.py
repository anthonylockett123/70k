"""rlgym ``RewardFunction`` that delegates to shimbers' :class:`CombinedReward`.

Bridges the two state representations so the same, tested reward code drives training.
"""

from __future__ import annotations

from typing import Any

from ..rewards import CombinedReward, default_reward
from ..rewards.state import State
from .adapter import to_state


class ShimbersRewardFunction:
    """Implements the rlgym RewardFunction interface (duck-typed to avoid a hard dependency)."""

    def __init__(self, weights: dict[str, float] | None = None):
        self.reward: CombinedReward = default_reward(weights)
        self._prev: State | None = None

    def reset(self, initial_state: Any) -> None:
        state = to_state(initial_state)
        self.reward.reset(state)
        self._prev = state

    def get_reward(self, player: Any, state: Any, previous_action: Any) -> float:
        cur = to_state(state)
        # locate this player's Car by matching team + position to keep it robust
        car = _match_car(cur, player)
        value = self.reward.compute(car, cur, self._prev)
        self._prev = cur
        return value

    def get_final_reward(self, player: Any, state: Any, previous_action: Any) -> float:
        return self.get_reward(player, state, previous_action)


def _match_car(state, player):
    import numpy as np

    ppos = np.asarray(player.car_data.position, dtype=float)
    best = state.cars[0]
    best_d = float("inf")
    for c in state.cars:
        d = float(np.linalg.norm(c.physics.position - ppos))
        if d < best_d:
            best, best_d = c, d
    return best
