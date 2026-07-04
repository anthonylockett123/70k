# shimbers architecture

```
                    ┌──────────────────────────┐
   RocketSim/RLGym  │  training/train.py        │   billions of steps, headless
   (headless sim)   │  + rewards/*              │   -> checkpoints/shimbers/*.pt
                    └────────────┬─────────────┘
                                 │ trained policy (optional)
                                 ▼
   ┌───────────┐   F1    ┌──────────────┐   controls   ┌───────────────────┐
   │ launcher  │───────▶ │  bot.py       │────────────▶ │ RLBot framework    │──▶ Rocket League
   │ (menu,P,  │  start  │ (Shimbers)    │   + HUD       │ (injects & hooks) │
   │  hotkeys) │◀─────── │               │◀──────────── │  game state       │
   └─────┬─────┘  status └──────────────┘   packet      └───────────────────┘
         │ psutil
         ▼
   sdk.find_rocket_league_pid()  -> the "PID / DLL" piece
```

## The "DLL / SDK / PID" request, honestly

The RLBot framework is the thing that injects into Rocket League and hooks it — that is its whole
job, and it is allowed/sanctioned for bot play. You should **not** hand-roll a DLL injector:

- `sdk.find_rocket_league_pid()` finds the game process so the launcher can show the PID and refuse
  to start when the game isn't open.
- Pressing **F1** in the launcher calls `MatchManager.start_match(...)`, and the framework does the
  injection + hooking.

If you specifically need a native module for something the Python API can't do, tell me the exact
capability and I'll scope it — but for "run my bot in-game", the framework already covers it.

## HUD

`hud.py` draws via the RLBot renderer: a **steps counter anchored top-right**, the current
prediction mode, and the ball-cam indicator. The **P** key toggles ball cam state in the launcher
(ball cam itself is a client camera setting, so the bot tracks/reflects it rather than forcing it).

## "Twitching speed / ball prediction" setting

`config.PredictionSettings.mode` switches between:
- `prediction` — draw the full predicted trajectory (`prediction.seconds` ahead).
- `twitching` — short-horizon, high-frequency re-plan (`twitch_hz`) for reactive play; the HUD shows
  how far ahead the current prediction reaches.

## Rewards

Each mechanic is a `RewardComponent` (see `rewards/mechanics.py`) combined by `CombinedReward` with
tunable weights in `configs/train.toml`:
air dribble, flip reset ("pop reset"), bump/flick, wavedash, speed-flip, and demo-dodge
(only credited on offense when actually threatened).
