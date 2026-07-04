# shimbers

A Rocket League bot built on the **RLBot v5** framework, with a **RocketSim / RLGym** training
pipeline for learning advanced mechanics (air dribbles, pop resets, bump/flick resets, wavedashes,
speed-flips, demo-dodging) at scale.

The project has two connected halves:

| Half | What it is | Where |
| --- | --- | --- |
| **Live bot** | The agent that plays in real Rocket League via the RLBot framework. | `src/shimbers/bot.py` |
| **Trainer** | Headless RocketSim/RLGym training that produces the policy the live bot loads. | `src/shimbers/training/` |

A small **launcher** (`src/shimbers/launcher/`) provides the "Run AI Bot" menu, an **F1** hotkey to
start a match, the **P** ball-cam toggle, a **steps counter (top-right HUD)**, and a
**"twitching speed / ball prediction"** setting.

> **Heads-up on the "DLL / PID / inject" part:** the real RLBot framework already injects its core
> into Rocket League and hooks the game — you do not (and should not) write a custom injector. The
> `sdk` module here just *finds* the running Rocket League process id (PID) with `psutil` and asks
> the framework to start; the framework does the rest. See [docs/architecture.md](docs/architecture.md).

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

### Run the live bot (Windows, with Rocket League + Epic/Steam)

```bash
python -m shimbers.launcher            # opens the "Run AI Bot" menu; press F1 to start, P for ball cam
# or headless:
python -m shimbers.launcher --run
```

### Train with RocketSim (any OS, headless, "billions of steps")

```bash
python -m shimbers.training.train --config configs/train.toml
```

See [docs/architecture.md](docs/architecture.md) for how the pieces fit together and
[assets/README.md](assets/README.md) for where `maps.zip` / `GigaVis.zip` contents go.
