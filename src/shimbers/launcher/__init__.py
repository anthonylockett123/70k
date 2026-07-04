"""The "Run AI Bot" launcher: menu, F1 hotkey, P ball-cam toggle, prediction setting.

This is the front door the design describes ("add a menu where it says run ai bot ... F1 to run").
It locates the Rocket League process (its PID), lets you flip the "twitching speed / ball
prediction" setting, toggle ball cam with P, and starts the RLBot match when you press F1.
"""

from __future__ import annotations

import threading
from collections.abc import Callable

from ..config import Settings
from ..sdk import find_rocket_league_pid

try:
    import keyboard  # global hotkeys; needs the `keyboard` package (and root on Linux)

    _HAVE_KEYBOARD = True
except Exception:  # pragma: no cover
    keyboard = None  # type: ignore[assignment]
    _HAVE_KEYBOARD = False


class Launcher:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings()
        self._running = False
        self._match_thread: threading.Thread | None = None
        self._stop = threading.Event()

    # --- state -------------------------------------------------------------
    @property
    def running(self) -> bool:
        return self._running

    def toggle_ball_cam(self) -> bool:
        self.settings.ball_cam = not self.settings.ball_cam
        return self.settings.ball_cam

    def toggle_prediction_mode(self) -> str:
        p = self.settings.prediction
        p.mode = "twitching" if p.mode == "prediction" else "prediction"
        return p.mode

    def status_line(self) -> str:
        proc = find_rocket_league_pid()
        pid = proc.pid if proc else "not found"
        p = self.settings.prediction
        return (
            f"[shimbers] game pid={pid} | running={self.running} | "
            f"pred={p.mode} ({p.seconds:.1f}s) | "
            f"ballcam={'ON' if self.settings.ball_cam else 'OFF'}"
        )

    # --- actions -----------------------------------------------------------
    def run_bot(self) -> None:
        """Start the RLBot match with shimbers (idempotent)."""
        if self._running:
            return
        proc = find_rocket_league_pid()
        if proc is None:
            print("[shimbers] Rocket League is not running - start the game, then press F1.")
            return
        print(f"[shimbers] found Rocket League (pid={proc.pid}); starting match...")
        self._stop.clear()
        self._running = True
        self._match_thread = threading.Thread(target=self._match_loop, daemon=True)
        self._match_thread.start()

    def stop_bot(self) -> None:
        if not self._running:
            return
        print("[shimbers] stopping match...")
        self._stop.set()
        self._running = False

    def toggle_run(self) -> None:
        self.stop_bot() if self._running else self.run_bot()

    def _match_loop(self) -> None:
        """Hand off to the RLBot runtime. Lazily imported so the launcher loads without it."""
        try:
            from .runner import start_match

            start_match(self.settings, stop=self._stop)
        except Exception as exc:  # pragma: no cover - runtime/game path
            print(f"[shimbers] match ended: {exc}")
        finally:
            self._running = False

    # --- hotkeys -----------------------------------------------------------
    def bind_hotkeys(self, on_change: Callable[[], None] | None = None) -> bool:
        """Register global hotkeys (F1 run, P ball cam). Returns False if unavailable."""
        if not _HAVE_KEYBOARD:
            return False

        def _wrap(fn: Callable[[], object]) -> Callable[[], None]:
            def inner() -> None:
                fn()
                if on_change:
                    on_change()

            return inner

        keyboard.add_hotkey(self.settings.hotkeys.run, _wrap(self.toggle_run))
        keyboard.add_hotkey(self.settings.hotkeys.ball_cam, _wrap(self.toggle_ball_cam))
        return True
