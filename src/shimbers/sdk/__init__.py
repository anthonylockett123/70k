"""A tiny "SDK" for locating and talking to the running Rocket League process.

This is the honest version of the "get the PID / make a DLL" request: the RLBot framework itself
already injects its core and hooks the game. All we need on our side is to *find* the game process
so the launcher can report it and refuse to start when the game is not running.
"""

from __future__ import annotations

from dataclasses import dataclass

try:
    import psutil
except ModuleNotFoundError:  # pragma: no cover
    psutil = None  # type: ignore[assignment]

# Rocket League's executable name across Epic / Steam launches.
_PROCESS_NAMES = ("RocketLeague.exe", "RocketLeague")


@dataclass
class GameProcess:
    pid: int
    name: str
    exe: str | None


def find_rocket_league_pid() -> GameProcess | None:
    """Return the Rocket League :class:`GameProcess` if it is running, else ``None``.

    Requires ``psutil``. Works on Windows (``RocketLeague.exe``) and, for testing, on any OS
    where a process happens to match one of the known names.
    """
    if psutil is None:  # pragma: no cover - depends on optional dep
        raise RuntimeError("psutil is required to locate Rocket League; `pip install psutil`.")

    for proc in psutil.process_iter(["pid", "name", "exe"]):
        try:
            name = proc.info.get("name") or ""
            if name in _PROCESS_NAMES:
                return GameProcess(pid=proc.info["pid"], name=name, exe=proc.info.get("exe"))
        except (psutil.NoSuchProcess, psutil.AccessDenied):  # pragma: no cover
            continue
    return None


def require_rocket_league() -> GameProcess:
    """Like :func:`find_rocket_league_pid` but raises a friendly error when not found."""
    proc = find_rocket_league_pid()
    if proc is None:
        raise RuntimeError(
            "Rocket League is not running. Launch the game first, then press F1 to run shimbers."
        )
    return proc
