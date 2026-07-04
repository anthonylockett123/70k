"""Reward-function base classes and a weighted combiner."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .state import Car, State


class RewardComponent(ABC):
    """A single named reward term.

    ``reset`` is called at the start of each episode; ``compute`` is called every step for the
    given ``car``. Components may keep per-episode memory (e.g. to detect the *moment* a mechanic
    completes) and should reset it in :meth:`reset`.
    """

    name: str = "reward"

    def reset(self, initial_state: State) -> None:  # noqa: B027 - optional override hook
        """Reset per-episode state. Override if the component is stateful."""

    @abstractmethod
    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        ...


class CombinedReward(RewardComponent):
    """Weighted sum of components, exposing per-term values for logging."""

    name = "combined"

    def __init__(self, *components: tuple[RewardComponent, float]):
        self.components = list(components)
        self.last_breakdown: dict[str, float] = {}

    def reset(self, initial_state: State) -> None:
        for comp, _ in self.components:
            comp.reset(initial_state)
        self.last_breakdown = {}

    def compute(self, car: Car, state: State, prev_state: State | None) -> float:
        total = 0.0
        breakdown: dict[str, float] = {}
        for comp, weight in self.components:
            value = comp.compute(car, state, prev_state) * weight
            breakdown[comp.name] = value
            total += value
        self.last_breakdown = breakdown
        return total
