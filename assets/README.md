# Assets: maps & GigaVis

The two archives referenced in the task (`maps.zip`, `GigaVis.zip`) are **not** included — they
live on your local machine. Drop them into this repo like so, then commit (or keep them local):

```
assets/
  maps/       <- unzip maps.zip here  (custom .upk / RocketSim map files)
  gigavis/    <- unzip GigaVis.zip here (visualizer to attach to RocketSim / rlbotsim)
```

## Custom maps in RLBotSim / RocketSim

1. Put the map files under `assets/maps/`.
2. Point `configs/match.toml` `game_map_upk` at the map name (for live RLBot), **or** load it in the
   RocketSim state setter for training.
3. For RLBotSim specifically, custom maps must be in a format RocketSim's collision meshes support —
   confirm the archive contains RocketSim-compatible geometry, not just live-game `.upk` files.

## GigaVis

GigaVis appears to be a visualizer. Unzip it under `assets/gigavis/` and wire it to the trainer by
streaming state to it from a custom rlgym render hook. Once you attach the actual archive I can add
the integration glue (I need to see its entrypoint / protocol first).

> Tell me how you want these wired up and attach the zips, and I'll finish the integration.
