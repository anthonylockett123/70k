"""Bridge to the RLBot v5 runtime.

Kept separate and lazily imported so importing the launcher never requires the game-only ``rlbot``
package. ``start_match`` starts a match with shimbers vs a built-in opponent using the config in
``bot.toml`` / ``configs/match.toml``.
"""

from __future__ import annotations

import threading
from pathlib import Path

from ..config import Settings

REPO_ROOT = Path(__file__).resolve().parents[3]
MATCH_CONFIG = REPO_ROOT / "configs" / "match.toml"


def start_match(settings: Settings, stop: threading.Event | None = None) -> None:
    """Start an RLBot match. Requires ``rlbot`` (install the ``live`` extra)."""
    try:
        from rlbot.managers import MatchManager
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "The live bot needs the RLBot runtime. Install it with: pip install '.[live]'"
        ) from exc

    if not MATCH_CONFIG.exists():  # pragma: no cover - config shipped in repo
        raise FileNotFoundError(f"match config not found: {MATCH_CONFIG}")

    manager = MatchManager()
    manager.start_match(str(MATCH_CONFIG))  # framework injects + hooks the game here
    try:
        while stop is None or not stop.is_set():
            if not manager.packet or manager.packet.match_info.match_phase == 0:
                break
    finally:  # pragma: no cover - runtime path
        manager.shut_down()
