"""shimbers reward functions."""

from .base import CombinedReward, RewardComponent
from .basic import (
    AerialBallHeightReward,
    BallToGoalVelocityReward,
    BoostEconomyReward,
    TouchBallReward,
)
from .mechanics import (
    AirDribbleReward,
    BumpFlickReward,
    DemoDodgeReward,
    FlipResetReward,
    SpeedFlipReward,
    WavedashReward,
)
from .state import Car, Physics, State

__all__ = [
    "RewardComponent",
    "CombinedReward",
    "TouchBallReward",
    "BallToGoalVelocityReward",
    "AerialBallHeightReward",
    "BoostEconomyReward",
    "AirDribbleReward",
    "FlipResetReward",
    "BumpFlickReward",
    "WavedashReward",
    "SpeedFlipReward",
    "DemoDodgeReward",
    "State",
    "Car",
    "Physics",
]


def default_reward(weights: dict[str, float] | None = None) -> CombinedReward:
    """Build the default shimbers reward stack. ``weights`` overrides per-term weights by name."""
    w = {
        "touch": 0.1,
        "ball_to_goal": 1.0,
        "aerial_height": 0.05,
        "boost": 0.02,
        "air_dribble": 2.0,
        "flip_reset": 5.0,
        "bump_flick": 3.0,
        "wavedash": 1.0,
        "speed_flip": 1.0,
        "demo_dodge": 1.5,
    }
    if weights:
        w.update(weights)
    return CombinedReward(
        (TouchBallReward(), w["touch"]),
        (BallToGoalVelocityReward(), w["ball_to_goal"]),
        (AerialBallHeightReward(), w["aerial_height"]),
        (BoostEconomyReward(), w["boost"]),
        (AirDribbleReward(), w["air_dribble"]),
        (FlipResetReward(), w["flip_reset"]),
        (BumpFlickReward(), w["bump_flick"]),
        (WavedashReward(), w["wavedash"]),
        (SpeedFlipReward(), w["speed_flip"]),
        (DemoDodgeReward(), w["demo_dodge"]),
    )
