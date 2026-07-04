"""`python -m shimbers.launcher` - the interactive "Run AI Bot" menu."""

from __future__ import annotations

import argparse
import time

from ..config import Settings
from . import _HAVE_KEYBOARD, Launcher

MENU = """
==============================
        shimbers launcher
==============================
  [F1] Run AI Bot (start/stop)
  [P]  Ball cam on/off
  [1]  Toggle prediction mode (twitching speed / ball prediction)
  [S]  Show status
  [Q]  Quit
==============================
"""


def main() -> None:
    parser = argparse.ArgumentParser(prog="shimbers", description="shimbers RLBot launcher")
    parser.add_argument("--config", help="path to a launcher settings .toml")
    parser.add_argument("--run", action="store_true", help="start the bot immediately and exit")
    args = parser.parse_args()

    settings = Settings.load(args.config) if args.config else Settings()
    launcher = Launcher(settings)

    if args.run:
        launcher.run_bot()
        try:
            while launcher.running:
                time.sleep(0.5)
        except KeyboardInterrupt:
            launcher.stop_bot()
        return

    print(MENU)
    print(launcher.status_line())

    if launcher.bind_hotkeys(on_change=lambda: print(launcher.status_line())):
        print("[shimbers] global hotkeys active: F1=run, P=ball cam")
    elif not _HAVE_KEYBOARD:
        print(
            "[shimbers] `keyboard` not installed - use the text menu below "
            "(pip install '.[live]')."
        )

    while True:
        try:
            choice = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            choice = "q"
        if choice in ("q", "quit", "exit"):
            launcher.stop_bot()
            break
        elif choice in ("f1", "run"):
            launcher.toggle_run()
        elif choice in ("p", "ballcam"):
            print(f"[shimbers] ball cam {'ON' if launcher.toggle_ball_cam() else 'OFF'}")
        elif choice == "1":
            print(f"[shimbers] prediction mode -> {launcher.toggle_prediction_mode()}")
        elif choice in ("s", "status"):
            print(launcher.status_line())


if __name__ == "__main__":
    main()
