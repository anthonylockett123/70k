import numpy as np

from shimbers.ball_prediction import predict, time_to_reach_height


def test_predict_returns_requested_steps():
    slices = predict(np.array([0.0, 0.0, 500.0]), np.zeros(3), num_steps=30, dt=1 / 60)
    assert len(slices) == 30
    assert slices[-1].time > slices[0].time


def test_ball_falls_and_bounces_off_floor():
    slices = predict(np.array([0.0, 0.0, 200.0]), np.zeros(3), num_steps=240, dt=1 / 60)
    # never goes below the floor radius
    assert min(s.position[2] for s in slices) >= 91.25 - 1e-6
    # it should have bounced (some upward velocity after falling)
    assert any(s.velocity[2] > 0 for s in slices)


def test_time_to_reach_height_on_rising_ball():
    slices = predict(
        np.array([0.0, 0.0, 100.0]), np.array([0.0, 0.0, 1000.0]), num_steps=60, dt=1 / 60
    )
    t = time_to_reach_height(slices, 300.0)
    assert t is not None and t > 0
