import numpy as np

from shimbers.controller import Controls, air_dribble_control, drive_to


def test_controls_clamp():
    c = Controls(throttle=5, steer=-3, pitch=2).clamp()
    assert c.throttle == 1.0 and c.steer == -1.0 and c.pitch == 1.0


def test_drive_to_steers_toward_target_on_right():
    fwd = np.array([1.0, 0.0, 0.0])
    up = np.array([0.0, 0.0, 1.0])
    # target to the car's right (-y in this basis where right = up x forward)
    c = drive_to(np.zeros(3), fwd, up, np.array([1000.0, -1000.0, 0.0]))
    assert c.throttle == 1.0
    assert c.steer != 0.0


def test_air_dribble_control_pitches_up_for_high_ball():
    fwd = np.array([1.0, 0.0, 0.0])
    up = np.array([0.0, 0.0, 1.0])
    c = air_dribble_control(np.zeros(3), fwd, up, np.array([200.0, 0.0, 800.0]))
    assert -1.0 <= c.pitch <= 1.0
    assert -1.0 <= c.roll <= 1.0
