"""Foundational reward terms (touch, ball-to-goal, boost, aerial height)."""

from __future__ import annotations

import numpy as np

from .base import RewardComponent
from .state import BLUE, Car, State

# Field constants (uu). Blue defends -Y, attacks +Y.
GOAL_Y = 5120.0
BALL_RADIUS = 91.25


def _enemy_goal(team: int) -> np.ndarray:
    return np.array([0.0, GOAL_Y if team == BLUE else -GOAL_Y, 642.0 / 2])


class TouchBallReward(RewardComponent):
    name = "touch"

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        return 1.0 if car.ball_touched else 0.0


class BallToGoalVelocityReward(RewardComponent):
    """Reward the component of ball velocity heading toward the opponent goal."""

    name = "ball_to_goal"

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        to_goal = _enemy_goal(car.team) - state.ball.position
        dist = np.linalg.norm(to_goal)
        if dist < 1e-6:
            return 0.0
        return float(np.dot(state.ball.velocity, to_goal / dist)) / 6000.0


class AerialBallHeightReward(RewardComponent):
    """Encourage keeping the ball in the air (prerequisite for air dribbles/resets)."""

    name = "aerial_height"

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        return float(np.clip(state.ball.position[2] / 2044.0, 0.0, 1.0))


class BoostEconomyReward(RewardComponent):
    """Small reward for having boost available; aerial mechanics are boost-hungry."""

    name = "boost"

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        return float(np.sqrt(np.clip(car.boost, 0.0, 1.0)))
