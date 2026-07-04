"""The live shimbers agent (RLBot v5).

Run via the launcher (``python -m shimbers.launcher``) or directly by RLBot using ``bot.toml``.
The ``rlbot`` package is only needed to actually play in-game, so it is imported lazily; the rest
of the module (prediction, HUD, controller) is importable and testable without it.
"""

from __future__ import annotations

import numpy as np

from .ball_prediction import predict
from .config import Settings
from .controller import Controls, air_dribble_control, drive_to
from .hud import Hud

try:  # in-game dependency only
    from rlbot.flat import ControllerState, GamePacket
    from rlbot.managers import Bot as _RLBotBase

    _HAVE_RLBOT = True
except Exception:  # pragma: no cover - trainer / CI path
    _RLBotBase = object  # type: ignore[assignment,misc]
    ControllerState = object  # type: ignore[assignment,misc]
    GamePacket = object  # type: ignore[assignment,misc]
    _HAVE_RLBOT = False


class Shimbers(_RLBotBase):
    """RLBot v5 agent. The framework handles game injection; we just produce controls + HUD."""

    def __init__(self, *args, settings: Settings | None = None, **kwargs):
        if _HAVE_RLBOT:
            super().__init__(*args, **kwargs)
        self.settings = settings or Settings()
        self.hud = Hud(self.settings)
        self._steps = 0

    # --- RLBot v5 hooks -------------------------------------------------
    def initialize(self) -> None:  # pragma: no cover - requires rlbot
        self.logger.info("shimbers initialized")

    def get_output(self, packet: GamePacket) -> ControllerState:  # pragma: no cover
        self._steps += 1
        car = packet.players[self.index]
        cp = car.physics
        car_pos = np.array([cp.location.x, cp.location.y, cp.location.z])
        car_vel = np.array([cp.velocity.x, cp.velocity.y, cp.velocity.z])
        forward, up = _orientation(cp.rotation)

        ball = packet.balls[0].physics if hasattr(packet, "balls") else packet.ball.physics
        ball_pos = np.array([ball.location.x, ball.location.y, ball.location.z])
        ball_vel = np.array([ball.velocity.x, ball.velocity.y, ball.velocity.z])

        pred = predict(
            ball_pos,
            ball_vel,
            num_steps=self.settings.prediction.num_steps,
            dt=self.settings.prediction.step,
        )
        controls = self.decide(
            car_pos, car_vel, forward, up, ball_pos, on_ground=car.has_wheel_contact
        )

        self.hud.set_steps(self._steps)
        self.hud.render(self.renderer, pred)
        return _to_controller_state(controls)

    # --- pure logic (unit-testable) ------------------------------------
    def decide(
        self,
        car_pos: np.ndarray,
        car_vel: np.ndarray,
        forward: np.ndarray,
        up: np.ndarray,
        ball_pos: np.ndarray,
        *,
        on_ground: bool,
    ) -> Controls:
        """Pick a controller. Airborne + high ball => air dribble; else drive to the ball."""
        if not on_ground and ball_pos[2] > 300.0:
            return air_dribble_control(car_pos, forward, up, ball_pos)
        return drive_to(car_pos, forward, up, ball_pos)


def _orientation(rot) -> tuple[np.ndarray, np.ndarray]:  # pragma: no cover - needs rlbot types
    pitch, yaw, roll = rot.pitch, rot.yaw, rot.roll
    cp, sp = np.cos(pitch), np.sin(pitch)
    cy, sy = np.cos(yaw), np.sin(yaw)
    cr, sr = np.cos(roll), np.sin(roll)
    forward = np.array([cp * cy, cp * sy, sp])
    up = np.array([-cr * sp * cy + sr * sy, -cr * sp * sy - sr * cy, cr * cp])
    return forward, up


def _to_controller_state(c: Controls) -> ControllerState:  # pragma: no cover - needs rlbot
    return ControllerState(
        throttle=c.throttle,
        steer=c.steer,
        pitch=c.pitch,
        yaw=c.yaw,
        roll=c.roll,
        jump=c.jump,
        boost=c.boost,
        handbrake=c.handbrake,
    )
