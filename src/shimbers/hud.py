"""On-screen overlay: step counter (top-right) + ball-prediction path + ball-cam indicator.

Drawing is delegated to whatever renderer the caller passes in (the RLBot renderer in-game). We
only touch a small, defensive subset of the renderer API so a version mismatch degrades to "no
overlay" instead of crashing the bot.
"""

from __future__ import annotations

from typing import Any

from .ball_prediction import PredictionSlice
from .config import Settings


class Hud:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.steps: int = 0

    def set_steps(self, steps: int) -> None:
        self.steps = steps

    def _text(self, renderer: Any, x: float, y: float, text: str, *, size: int = 2) -> None:
        try:
            color = renderer.white() if hasattr(renderer, "white") else None
            if hasattr(renderer, "draw_string_2d"):
                if color is not None:
                    renderer.draw_string_2d(x, y, size, size, text, color)
                else:  # pragma: no cover - alt signature
                    renderer.draw_string_2d(x, y, text)
        except Exception:  # pragma: no cover - never let the HUD kill the bot
            pass

    def render(self, renderer: Any, prediction: list[PredictionSlice] | None = None) -> None:
        if renderer is None:
            return
        try:
            renderer.begin_rendering("shimbers-hud")
        except Exception:  # pragma: no cover
            pass

        if self.settings.hud.show_steps:
            # top-right anchor; fractional coords work across RLBot renderer versions.
            self._text(renderer, 0.86, 0.03, f"steps: {self.steps:,}", size=2)

        mode = self.settings.prediction.mode
        self._text(renderer, 0.86, 0.07, f"pred: {mode}", size=1)
        self._text(
            renderer,
            0.86,
            0.10,
            f"ballcam: {'ON' if self.settings.ball_cam else 'OFF'}",
            size=1,
        )

        if self.settings.hud.draw_prediction and prediction:
            self._draw_path(renderer, prediction)

        try:
            renderer.end_rendering()
        except Exception:  # pragma: no cover
            pass

    def _draw_path(self, renderer: Any, prediction: list[PredictionSlice]) -> None:
        try:
            points = [sl.position for sl in prediction]
            color = renderer.lime() if hasattr(renderer, "lime") else None
            if hasattr(renderer, "draw_polyline_3d") and color is not None:
                renderer.draw_polyline_3d(points, color)
        except Exception:  # pragma: no cover
            pass
