"""Headless RocketSim training entrypoint.

Uses rlgym-sim (RocketSim backend) + rlgym-ppo to scale to billions of steps across many parallel
environment processes. Install with ``pip install '.[train]'``.

    python -m shimbers.training.train --config configs/train.toml

The heavy libraries are imported inside ``main`` so ``--help`` and unit tests work without them.
"""

from __future__ import annotations

import argparse

try:  # Python 3.11+
    import tomllib as _toml
except ModuleNotFoundError:  # pragma: no cover
    import tomli as _toml  # type: ignore[no-redef]

from .reward_wrapper import ShimbersRewardFunction


def load_config(path: str | None) -> dict:
    if not path:
        return {}
    with open(path, "rb") as fh:
        return _toml.load(fh)


def build_env_fn(cfg: dict):  # pragma: no cover - requires rlgym-sim
    """Return a zero-arg factory that builds one rlgym-sim environment."""
    import rlgym_sim
    from rlgym_sim.utils.action_parsers import DiscreteAction
    from rlgym_sim.utils.obs_builders import DefaultObs
    from rlgym_sim.utils.state_setters import RandomState
    from rlgym_sim.utils.terminal_conditions.common_conditions import (
        GoalScoredCondition,
        TimeoutCondition,
    )

    weights = cfg.get("reward_weights")
    tick_skip = cfg.get("tick_skip", 8)
    timeout_s = cfg.get("timeout_seconds", 10)

    def create() -> object:
        return rlgym_sim.make(
            tick_skip=tick_skip,
            team_size=cfg.get("team_size", 1),
            spawn_opponents=cfg.get("spawn_opponents", True),
            reward_fn=ShimbersRewardFunction(weights),
            obs_builder=DefaultObs(),
            action_parser=DiscreteAction(),
            state_setter=RandomState(True, True, False),
            terminal_conditions=[
                TimeoutCondition(round(timeout_s * 120 / tick_skip)),
                GoalScoredCondition(),
            ],
        )

    return create


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="shimbers-train", description="Train shimbers on RocketSim"
    )
    parser.add_argument("--config", default=None, help="path to train.toml")
    parser.add_argument("--processes", type=int, default=None, help="parallel env processes")
    parser.add_argument("--timesteps", type=int, default=None, help="total timesteps to train")
    args = parser.parse_args()

    cfg = load_config(args.config)
    n_proc = args.processes or cfg.get("processes", 32)
    total = args.timesteps or int(cfg.get("timesteps", 5_000_000_000))  # "billions of steps"

    try:  # pragma: no cover - requires rlgym-ppo + torch
        from rlgym_ppo import Learner
    except Exception as exc:  # pragma: no cover
        raise SystemExit(
            "Training needs the RL stack. Install it with: pip install '.[train]'"
        ) from exc

    learner = Learner(  # pragma: no cover
        build_env_fn(cfg),
        n_proc=n_proc,
        ts_per_iteration=cfg.get("ts_per_iteration", 100_000),
        ppo_batch_size=cfg.get("ppo_batch_size", 100_000),
        ppo_minibatch_size=cfg.get("ppo_minibatch_size", 25_000),
        ppo_epochs=cfg.get("ppo_epochs", 3),
        policy_layer_sizes=cfg.get("policy_layers", (512, 512, 256, 256)),
        critic_layer_sizes=cfg.get("critic_layers", (512, 512, 256, 256)),
        render=False,
        checkpoints_save_folder=cfg.get("checkpoints", "checkpoints/shimbers"),
        log_to_wandb=cfg.get("wandb", False),
    )
    learner.learn(total)  # pragma: no cover


if __name__ == "__main__":
    main()
