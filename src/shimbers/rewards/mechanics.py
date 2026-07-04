"""Reward terms for the advanced mechanics shimbers should learn.

These are *heuristic* shaping rewards: they detect the tell-tale physical signature of each
mechanic rather than requiring a perfect classifier. Weights live in ``configs/train.toml`` and
are meant to be tuned. Everything is written against :mod:`shimbers.rewards.state`.
"""

from __future__ import annotations

import numpy as np

from .base import RewardComponent
from .basic import BALL_RADIUS
from .state import BLUE, Car, State

CONTACT_DIST = BALL_RADIUS + 60.0  # car center within this of ball => "in contact"
DEMO_SPEED = 2200.0  # supersonic-ish, the speed at which a bump becomes a demo


def _dist(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(a - b))


def _on_offense(car: Car, state: State) -> bool:
    """Offense == ball is in the opponent's half."""
    ball_y = state.ball.position[1]
    return ball_y > 0 if car.team == BLUE else ball_y < 0


class AirDribbleReward(RewardComponent):
    """Sustained control of an airborne ball.

    Rewards each step where the car is airborne, high up, near the ball and pushing it forward.
    A running streak multiplier encourages *maintaining* the dribble rather than one tap.
    """

    name = "air_dribble"

    def __init__(self, min_height: float = 300.0, max_streak: int = 60):
        self.min_height = min_height
        self.max_streak = max_streak
        self._streak = 0

    def reset(self, initial_state: State) -> None:
        self._streak = 0

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        ball = state.ball
        controlling = (
            not car.on_ground
            and ball.position[2] > self.min_height
            and _dist(car.physics.position, ball.position) < CONTACT_DIST
        )
        if not controlling:
            self._streak = 0
            return 0.0
        self._streak = min(self._streak + 1, self.max_streak)
        # push quality: car forward aligned with ball travel
        speed = np.linalg.norm(ball.velocity)
        push = 0.0
        if speed > 1e-3:
            push = float(np.dot(car.physics.forward, ball.velocity / speed))
        return (0.5 + 0.5 * max(push, 0.0)) * (self._streak / self.max_streak)


class FlipResetReward(RewardComponent):
    """"Pop reset" / flip reset.

    Fires on the frame the car *regains* its flip while airborne with the ball on its wheels
    (car up-vector pointing toward the ball and close contact). One-shot per reset event.
    """

    name = "flip_reset"

    def __init__(self) -> None:
        self._had_flip = True

    def reset(self, initial_state: State) -> None:
        self._had_flip = True

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        reward = 0.0
        regained = car.has_flip and not self._had_flip
        if regained and not car.on_ground:
            to_ball = state.ball.position - car.physics.position
            d = np.linalg.norm(to_ball)
            if d < CONTACT_DIST and d > 1e-3:
                # ball resting on the wheels => car "up" roughly points at the ball
                if float(np.dot(car.physics.up, to_ball / d)) > 0.6:
                    reward = 1.0
        self._had_flip = car.has_flip
        return reward


class BumpFlickReward(RewardComponent):
    """Air-dribble bump / flick finish.

    Rewards a sudden large increase in ball speed while airborne right after a period of contact
    (the "pop" of a flick). Uses ball speed delta between consecutive states.
    """

    name = "bump_flick"

    def __init__(self, min_delta: float = 800.0):
        self.min_delta = min_delta
        self._in_contact = 0

    def reset(self, initial_state: State) -> None:
        self._in_contact = 0

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        if prev_state is None:
            return 0.0
        near = _dist(car.physics.position, state.ball.position) < CONTACT_DIST
        self._in_contact = self._in_contact + 1 if near else 0
        if car.on_ground or self._in_contact < 3:
            return 0.0
        delta = float(
            np.linalg.norm(state.ball.velocity) - np.linalg.norm(prev_state.ball.velocity)
        )
        if delta > self.min_delta:
            return float(np.clip(delta / 2000.0, 0.0, 1.0))
        return 0.0


class WavedashReward(RewardComponent):
    """Reward a wavedash: a flip into the ground that preserves/gains ground speed on landing."""

    name = "wavedash"

    def __init__(self, min_gain: float = 200.0):
        self.min_gain = min_gain
        self._was_air = False
        self._prev_speed = 0.0

    def reset(self, initial_state: State) -> None:
        self._was_air = False
        self._prev_speed = 0.0

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        speed = float(np.linalg.norm(car.physics.velocity))
        reward = 0.0
        just_landed = car.on_ground and self._was_air
        if just_landed and (speed - self._prev_speed) > self.min_gain:
            reward = float(np.clip((speed - self._prev_speed) / 1000.0, 0.0, 1.0))
        self._was_air = not car.on_ground
        self._prev_speed = speed
        return reward


class SpeedFlipReward(RewardComponent):
    """Reward a speed-flip: reaching supersonic quickly using a flip near the ground."""

    name = "speed_flip"

    def __init__(self, target_speed: float = 2200.0):
        self.target_speed = target_speed
        self._rewarded = False

    def reset(self, initial_state: State) -> None:
        self._rewarded = False

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        if prev_state is None:
            return 0.0
        speed = float(np.linalg.norm(car.physics.velocity))
        if not self._rewarded and speed >= self.target_speed:
            self._rewarded = True
            return 1.0
        return 0.0


class DemoDodgeReward(RewardComponent):
    """Reward dodging (flipping) to avoid a demo, *only on offense* and only when threatened.

    Threat = an opponent within ``danger_dist`` closing at demo speed. If our car uses its flip
    (has_flip goes true->false while airborne) in that moment while we are on offense, reward it.
    Penalizes being demoed.
    """

    name = "demo_dodge"

    def __init__(self, danger_dist: float = 500.0):
        self.danger_dist = danger_dist
        self._had_flip = True

    def reset(self, initial_state: State) -> None:
        self._had_flip = True

    def _threatened(self, car: Car, state: State) -> bool:
        for other in state.cars:
            if other.team == car.team:
                continue
            rel = other.physics.position - car.physics.position
            d = np.linalg.norm(rel)
            if d > self.danger_dist or d < 1e-3:
                continue
            closing = -float(np.dot(other.physics.velocity, rel / d))
            if np.linalg.norm(other.physics.velocity) > DEMO_SPEED and closing > 0:
                return True
        return False

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        reward = 0.0
        if car.is_demoed:
            reward -= 1.0
        used_flip = self._had_flip and not car.has_flip
        if used_flip and self._threatened(car, state) and _on_offense(car, state):
            reward += 1.0
        self._had_flip = car.has_flip
        return reward
