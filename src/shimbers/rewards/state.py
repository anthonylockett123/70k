"""Minimal, framework-agnostic view of game state used by reward functions.

Rewards are written against these tiny dataclasses instead of directly against rlgym's state so
they can be unit-tested without a simulator installed. ``training/adapter.py`` converts an rlgym
``GameState`` into these objects.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

BLUE = 0
ORANGE = 1


@dataclass
class Physics:
    position: np.ndarray = field(default_factory=lambda: np.zeros(3))
    velocity: np.ndarray = field(default_factory=lambda: np.zeros(3))
    angular_velocity: np.ndarray = field(default_factory=lambda: np.zeros(3))
    # forward/up unit vectors of the car (for orientation-based rewards)
    forward: np.ndarray = field(default_factory=lambda: np.array([1.0, 0.0, 0.0]))
    up: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 1.0]))


@dataclass
class Car:
    team: int = BLUE
    physics: Physics = field(default_factory=Physics)
    on_ground: bool = True
    has_flip: bool = True
    boost: float = 0.34
    is_demoed: bool = False
    ball_touched: bool = False


@dataclass
class State:
    ball: Physics = field(default_factory=Physics)
    cars: list[Car] = field(default_factory=list)
    blue_score: int = 0
    orange_score: int = 0
