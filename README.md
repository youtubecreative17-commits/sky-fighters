# Sky Fighters — скрипты игры

Резервная копия всех скриптов из Roblox Studio для плейса Sky Fighters (place id 122178358689688).
Здесь только код: модели, карта и другие объекты остаются в самом плейсе.

Снимок сделан 20 декабря 2026 года, всего 53 скрипта.

## Как устроены папки

Папки повторяют дерево Explorer в Studio (как в Rojo):

- `src/ReplicatedStorage/Shared` — общие настройки для сервера и клиента
- `src/ReplicatedFirst` — экран загрузки
- `src/ServerScriptService` — серверная логика (самолёты, бой, боты, монеты, цели)
- `src/ServerStorage/MapTools` — инструменты, которыми строилась карта в Studio (в игре сами не запускаются)
- `src/ServerStorage/ScriptBackup`, `src/ServerStorage/OldTemplates` — старые копии скриптов, которые лежат в плейсе
- `src/StarterPlayer/StarterPlayerScripts` — клиентские скрипты (полёт, HUD, эффекты)

Тип скрипта видно по окончанию файла:

- `.server.luau` — Script (сервер)
- `.client.luau` — LocalScript (клиент)
- `.luau` — ModuleScript

Выключенные в Studio скрипты: `ServerScriptService/BotService` и `ServerStorage/ScriptBackup/FlightClient_before_throttle`.

## Как вернуть скрипт в игру

Открой нужный файл, скопируй текст и вставь его в скрипт с тем же именем в Studio.

## Список скриптов

| Файл | Тип | Где в Studio |
|---|---|---|
| `src/ReplicatedStorage/Shared/FlightConfig.luau` | модуль | `ReplicatedStorage.Shared.FlightConfig` |
| `src/ReplicatedStorage/Shared/CombatConfig.luau` | модуль | `ReplicatedStorage.Shared.CombatConfig` |
| `src/ReplicatedStorage/Shared/VegetationCodec.luau` | модуль | `ReplicatedStorage.Shared.VegetationCodec` |
| `src/ReplicatedStorage/Shared/AirfieldConfig.luau` | модуль | `ReplicatedStorage.Shared.AirfieldConfig` |
| `src/ReplicatedStorage/Shared/ControlConfig.luau` | модуль | `ReplicatedStorage.Shared.ControlConfig` |
| `src/ReplicatedStorage/Shared/TargetConfig.luau` | модуль | `ReplicatedStorage.Shared.TargetConfig` |
| `src/ReplicatedFirst/LoadingScreen.client.luau` | клиентский | `ReplicatedFirst.LoadingScreen` |
| `src/ServerScriptService/JetService.server.luau` | серверный | `ServerScriptService.JetService` |
| `src/ServerScriptService/Combat.luau` | модуль | `ServerScriptService.Combat` |
| `src/ServerScriptService/CombatService.server.luau` | серверный | `ServerScriptService.CombatService` |
| `src/ServerScriptService/BotService.server.luau` | серверный (выключен) | `ServerScriptService.BotService` |
| `src/ServerScriptService/Coins.luau` | модуль | `ServerScriptService.Coins` |
| `src/ServerScriptService/TargetService.server.luau` | серверный | `ServerScriptService.TargetService` |
| `src/ServerStorage/MapTools/MapGenerator.luau` | модуль | `ServerStorage.MapTools.MapGenerator` |
| `src/ServerStorage/MapTools/Vegetation.luau` | модуль | `ServerStorage.MapTools.Vegetation` |
| `src/ServerStorage/MapTools/ForestUnpack.luau` | модуль | `ServerStorage.MapTools.ForestUnpack` |
| `src/ServerStorage/MapTools/WorldGen.luau` | модуль | `ServerStorage.MapTools.WorldGen` |
| `src/ServerStorage/MapTools/FarWorldGen.luau` | модуль | `ServerStorage.MapTools.FarWorldGen` |
| `src/ServerStorage/MapTools/RockPlacer.luau` | модуль | `ServerStorage.MapTools.RockPlacer` |
| `src/ServerStorage/MapTools/ForestPlacer.luau` | модуль | `ServerStorage.MapTools.ForestPlacer` |
| `src/ServerStorage/MapTools/AirbaseBuilder.luau` | модуль | `ServerStorage.MapTools.AirbaseBuilder` |
| `src/ServerStorage/MapTools/BigCarrierBuilder.luau` | модуль | `ServerStorage.MapTools.BigCarrierBuilder` |
| `src/ServerStorage/MapTools/PortBuilder.luau` | модуль | `ServerStorage.MapTools.PortBuilder` |
| `src/ServerStorage/MapTools/Optimizer.luau` | модуль | `ServerStorage.MapTools.Optimizer` |
| `src/ServerStorage/MapTools/LiteBuilder.luau` | модуль | `ServerStorage.MapTools.LiteBuilder` |
| `src/ServerStorage/MapTools/MapMove.luau` | модуль | `ServerStorage.MapTools.MapMove` |
| `src/ServerStorage/MapTools/FarViewBuilder.luau` | модуль | `ServerStorage.MapTools.FarViewBuilder` |
| `src/ServerStorage/MapTools/TargetBuilder.luau` | модуль | `ServerStorage.MapTools.TargetBuilder` |
| `src/ServerStorage/MapTools/SeaBuilder.luau` | модуль | `ServerStorage.MapTools.SeaBuilder` |
| `src/ServerStorage/MapTools/TerrainYardPaint.luau` | модуль | `ServerStorage.MapTools.TerrainYardPaint` |
| `src/ServerStorage/OldTemplates/CarrierBuilder.luau` | модуль | `ServerStorage.OldTemplates.CarrierBuilder` |
| `src/ServerStorage/ScriptBackup/TargetBuilder_before_airbase.luau` | модуль | `ServerStorage.ScriptBackup.TargetBuilder_before_airbase` |
| `src/ServerStorage/ScriptBackup/TargetConfig_before_airbase.luau` | модуль | `ServerStorage.ScriptBackup.TargetConfig_before_airbase` |
| `src/ServerStorage/ScriptBackup/VegetationLOD_before_farforest.client.luau` | клиентский | `ServerStorage.ScriptBackup.VegetationLOD_before_farforest` |
| `src/ServerStorage/ScriptBackup/DetailLOD_before_far.client.luau` | клиентский | `ServerStorage.ScriptBackup.DetailLOD_before_far` |
| `src/ServerStorage/ScriptBackup/FarViewBuilder_v8.luau` | модуль | `ServerStorage.ScriptBackup.FarViewBuilder_v8` |
| `src/ServerStorage/ScriptBackup/FlightClient_before_camfix.client.luau` | клиентский | `ServerStorage.ScriptBackup.FlightClient_before_camfix` |
| `src/ServerStorage/ScriptBackup/FlightClient_before_shake.client.luau` | клиентский | `ServerStorage.ScriptBackup.FlightClient_before_shake` |
| `src/ServerStorage/ScriptBackup/FlightClient_before_throttle.client.luau` | клиентский (выключен) | `ServerStorage.ScriptBackup.FlightClient_before_throttle` |
| `src/StarterPlayer/StarterPlayerScripts/FlightClient.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.FlightClient` |
| `src/StarterPlayer/StarterPlayerScripts/CombatClient.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.CombatClient` |
| `src/StarterPlayer/StarterPlayerScripts/VegetationLOD.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.VegetationLOD` |
| `src/StarterPlayer/StarterPlayerScripts/AirbaseFx.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.AirbaseFx` |
| `src/StarterPlayer/StarterPlayerScripts/StartMenu.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.StartMenu` |
| `src/StarterPlayer/StarterPlayerScripts/JetVisuals.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.JetVisuals` |
| `src/StarterPlayer/StarterPlayerScripts/DetailLOD.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.DetailLOD` |
| `src/StarterPlayer/StarterPlayerScripts/SeaFx.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.SeaFx` |
| `src/StarterPlayer/StarterPlayerScripts/TargetFx.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.TargetFx` |
| `src/StarterPlayer/StarterPlayerScripts/TargetClient.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.TargetClient` |
| `src/StarterPlayer/StarterPlayerScripts/WaterFx.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.WaterFx` |
| `src/StarterPlayer/StarterPlayerScripts/FpsMeter.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.FpsMeter` |
| `src/StarterPlayer/StarterPlayerScripts/StreamAhead.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.StreamAhead` |
| `src/StarterPlayer/StarterPlayerScripts/FlightFeel.client.luau` | клиентский | `StarterPlayer.StarterPlayerScripts.FlightFeel` |
