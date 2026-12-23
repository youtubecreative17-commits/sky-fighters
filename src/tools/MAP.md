# Map of objectives

New in Studio: `Shared.MapConfig`, `ServerScriptService.TargetMapService`, `StarterPlayerScripts.TargetMap`.

Small edits in existing scripts (originals: `ServerStorage.ScriptBackup.*_before_map`):
- `CombatClient`: the radar frame is bigger, without its own background and self dot (`TargetMap` draws the photo in it); no gun while the player attribute `MapOpen` is set.
- `TargetClient`: no rockets while `MapOpen`.
- `FlightClient`: the mouse is free and the wheel does not change the throttle while `MapOpen`.

After moving or adding an objective: run `gen_map_config.lua` in Studio with `map_config_head.luau` as HEAD, retake the pictures if the place looks different.
