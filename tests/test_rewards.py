import numpy as np

from shimbers.rewards import default_reward
from shimbers.rewards.mechanics import (
    AirDribbleReward,
    BumpFlickReward,
    DemoDodgeReward,
    FlipResetReward,
    SpeedFlipReward,
    WavedashReward,
)
from shimbers.rewards.state import BLUE, ORANGE, Car, Physics, State


def _car(**kw):
    return Car(**kw)


def test_default_reward_builds_and_runs():
    reward = default_reward()
    state = State(ball=Physics(position=np.array([0.0, 1000.0, 100.0])), cars=[_car()])
    reward.reset(state)
    val = reward.compute(state.cars[0], state, None)
    assert isinstance(val, float)
    assert set(reward.last_breakdown) >= {"air_dribble", "flip_reset", "demo_dodge"}


def test_air_dribble_streak_increases_reward():
    r = AirDribbleReward(min_height=100.0, max_streak=10)
    ball = Physics(position=np.array([0.0, 0.0, 300.0]), velocity=np.array([0.0, 500.0, 0.0]))
    car = _car(on_ground=False, physics=Physics(position=np.array([0.0, 0.0, 300.0]),
                                                forward=np.array([0.0, 1.0, 0.0])))
    state = State(ball=ball, cars=[car])
    r.reset(state)
    first = r.compute(car, state, None)
    for _ in range(5):
        last = r.compute(car, state, None)
    assert last > first > 0


def test_flip_reset_fires_only_on_regain_with_ball_on_wheels():
    r = FlipResetReward()
    ball = Physics(position=np.array([0.0, 0.0, 700.0]))
    car = _car(on_ground=False, has_flip=False,
               physics=Physics(position=np.array([0.0, 0.0, 600.0]),
                               up=np.array([0.0, 0.0, 1.0])))
    state = State(ball=ball, cars=[car])
    r.reset(state)
    assert r.compute(car, state, None) == 0.0  # still no flip
    car.has_flip = True
    assert r.compute(car, state, None) == 1.0  # regained with ball above -> reset!
    assert r.compute(car, state, None) == 0.0  # not double-counted


def test_bump_flick_rewards_speed_spike():
    r = BumpFlickReward(min_delta=500.0)
    pos = np.array([0.0, 0.0, 400.0])
    car = _car(on_ground=False, physics=Physics(position=pos))
    prev = State(ball=Physics(position=pos, velocity=np.array([0.0, 0.0, 0.0])), cars=[car])
    cur = State(ball=Physics(position=pos, velocity=np.array([0.0, 0.0, 0.0])), cars=[car])
    r.reset(prev)
    for _ in range(3):
        r.compute(car, cur, prev)  # build contact
    cur.ball.velocity = np.array([1500.0, 0.0, 0.0])
    assert r.compute(car, cur, prev) > 0


def test_wavedash_rewards_speed_gain_on_landing():
    r = WavedashReward(min_gain=100.0)
    car = _car(on_ground=False, physics=Physics(velocity=np.array([500.0, 0.0, 0.0])))
    state = State(cars=[car])
    r.reset(state)
    r.compute(car, state, None)  # airborne
    car.on_ground = True
    car.physics.velocity = np.array([1200.0, 0.0, 0.0])
    assert r.compute(car, state, None) > 0


def test_speed_flip_one_shot():
    r = SpeedFlipReward(target_speed=2000.0)
    car = _car(physics=Physics(velocity=np.array([2100.0, 0.0, 0.0])))
    state = State(cars=[car])
    r.reset(state)
    assert r.compute(car, state, State(cars=[car])) == 1.0
    assert r.compute(car, state, State(cars=[car])) == 0.0


def test_demo_dodge_only_on_offense_when_threatened():
    r = DemoDodgeReward(danger_dist=600.0)
    me = _car(team=BLUE, has_flip=True,
              physics=Physics(position=np.array([0.0, 1000.0, 17.0])))
    enemy = _car(team=ORANGE,
                 physics=Physics(position=np.array([0.0, 1400.0, 17.0]),
                                 velocity=np.array([0.0, -2500.0, 0.0])))
    state = State(ball=Physics(position=np.array([0.0, 2000.0, 100.0])), cars=[me, enemy])
    r.reset(state)
    me.has_flip = False  # used flip to dodge
    assert r.compute(me, state, None) > 0

    # defense (ball in own half) -> no dodge credit
    r.reset(state)
    state.ball.position = np.array([0.0, -2000.0, 100.0])
    me.has_flip = False
    assert r.compute(me, state, None) <= 0
