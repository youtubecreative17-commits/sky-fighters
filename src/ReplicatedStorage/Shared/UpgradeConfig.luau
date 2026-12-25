--!strict
-- Upgrades of the jet sold for coins. The level is the player attribute "Up" .. Id (set by the
-- server); the flight, the radar and the map multiply their number by Factor.
local UpgradeConfig = {}

UpgradeConfig.Step = 0.03 -- one level; five levels = 15 %
UpgradeConfig.Prices = { 2500, 5000, 10000, 17500, 30000 }

export type Upgrade = { Id: string, Title: string, Text: string, Unit: string, Base: number, Suffix: string }
UpgradeConfig.List = {
	{ Id = "Radar", Title = "Радар", Text = "Видит других игроков дальше", Unit = "Дальность", Base = 4000, Suffix = " м" },
	{ Id = "Engine", Title = "Двигатель", Text = "Быстрее набирает скорость", Unit = "Тяга", Base = 100, Suffix = " %" },
	{ Id = "Turn", Title = "Манёвренность", Text = "Быстрее поворачивает", Unit = "Скорость поворота", Base = 100, Suffix = " %" },
} :: { Upgrade }

function UpgradeConfig.Level(player: Player, id: string): number
	local level = player:GetAttribute("Up" .. id)
	return if typeof(level) == "number" then math.clamp(level, 0, #UpgradeConfig.Prices) else 0
end

function UpgradeConfig.Factor(player: Player, id: string): number
	return 1 + UpgradeConfig.Step * UpgradeConfig.Level(player, id)
end

return UpgradeConfig
