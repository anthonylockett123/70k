"""Runtime settings for shimbers, shared by the live bot, HUD and launcher menu.

These are the knobs the in-game menu exposes. They are intentionally plain data so they can be
serialized to / from the launcher config file and tweaked without touching bot logic.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

try:  # Python 3.11+
    import tomllib as _toml
except ModuleNotFoundError:  # pragma: no cover - 3.10 fallback
    import tomli as _toml  # type: ignore[no-redef]


@dataclass
class Hotkeys:
    """Keyboard hotkeys handled by the launcher.

    ``run`` starts / stops the AI bot (default F1). ``ball_cam`` toggles the ball-cam indicator
    (default P). ``quit`` closes the launcher.
    """

    run: str = "f1"
    ball_cam: str = "p"
    quit: str = "esc"


@dataclass
class PredictionSettings:
    """"Twitching speed / ball prediction" menu setting.

    ``mode`` is either ``"prediction"`` (draw where the ball is going) or ``"twitching"``
    (fast, short-horizon reactive lookahead). ``seconds`` is how far ahead to predict and
    ``twitch_hz`` controls how fast the twitching-speed re-plan runs.
    """

    mode: str = "prediction"  # "prediction" | "twitching"
    seconds: float = 2.5
    step: float = 1.0 / 60.0
    twitch_hz: float = 120.0

    @property
    def num_steps(self) -> int:
        return max(1, int(self.seconds / self.step))


@dataclass
class HudSettings:
    """On-screen HUD. Steps counter is anchored top-right per the design."""

    show_steps: bool = True
    anchor: str = "top_right"
    draw_prediction: bool = True


@dataclass
class Settings:
    bot_name: str = "shimbers"
    hotkeys: Hotkeys = field(default_factory=Hotkeys)
    prediction: PredictionSettings = field(default_factory=PredictionSettings)
    hud: HudSettings = field(default_factory=HudSettings)
    ball_cam: bool = True

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def load(cls, path: str) -> Settings:
        with open(path, "rb") as fh:
            data = _toml.load(fh)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict) -> Settings:
        return cls(
            bot_name=data.get("bot_name", "shimbers"),
            ball_cam=data.get("ball_cam", True),
            hotkeys=Hotkeys(**data.get("hotkeys", {})),
            prediction=PredictionSettings(**data.get("prediction", {})),
            hud=HudSettings(**data.get("hud", {})),
        )
