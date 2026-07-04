from shimbers.config import Settings
from shimbers.launcher import Launcher


def test_settings_roundtrip():
    s = Settings()
    d = s.to_dict()
    s2 = Settings.from_dict(d)
    assert s2.bot_name == "shimbers"
    assert s2.hotkeys.run == "f1"
    assert s2.hotkeys.ball_cam == "p"


def test_prediction_num_steps():
    s = Settings()
    s.prediction.seconds = 2.0
    s.prediction.step = 1 / 60
    assert s.prediction.num_steps == 120


def test_launcher_toggles():
    lc = Launcher()
    assert lc.running is False
    assert lc.toggle_ball_cam() is False  # default True -> False
    assert lc.toggle_ball_cam() is True
    assert lc.toggle_prediction_mode() == "twitching"
    assert lc.toggle_prediction_mode() == "prediction"


def test_status_line_has_key_fields():
    lc = Launcher()
    line = lc.status_line()
    assert "shimbers" in line and "pred=" in line and "ballcam=" in line
