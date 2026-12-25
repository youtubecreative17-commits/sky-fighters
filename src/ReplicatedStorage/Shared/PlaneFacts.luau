--!strict
-- The characteristics of a plane for the hangar, worked out from the numbers the game really flies and
-- fights with, so the panel cannot say something else. Upgrades of the player are counted in.
-- Today all planes fly alike; when a plane gets flight numbers of its own, take them here too.
local Flight = require(script.Parent:WaitForChild("FlightConfig"))
local Combat = require(script.Parent:WaitForChild("CombatConfig"))
local Upgrades = require(script.Parent:WaitForChild("UpgradeConfig"))
local PlaneFacts = {}

-- Full = the value of a full bar, a little over the best that is planned
export type Fact = { Word: string, Value: number, Full: number, Suffix: string }

-- model = the plane in the hangar: its attributes Rockets and Bombs are those of the template
function PlaneFacts.Of(model: Instance, player: Player): { Fact }
	local function own(name: string): number
		return model:GetAttribute(name) or 0
	end
	local levels = 0
	for _, upgrade in Upgrades.List do
		levels += Upgrades.Level(player, upgrade.Id)
	end
	-- level flight with the afterburner: the speed at which the drag equals the thrust
	local thrust = Flight.MaxThrustAccel * Flight.AfterburnerMult * Upgrades.Factor(player, "Engine")
	local speed = math.sqrt(thrust / (Flight.DragK * Flight.CD0)) * Flight.SpeedDisplayFactor
	return {
		{ Word = "Скорость", Value = math.round(speed / 10) * 10, Full = 2500, Suffix = " км/ч" },
		{ Word = "Манёвренность", Value = math.round(math.deg(Flight.MaxPitchRate * Upgrades.Factor(player, "Turn"))), Full = 100, Suffix = " °/с" },
		{ Word = "Прочность", Value = Combat.PlayerMaxHealth, Full = 150, Suffix = "" },
		{ Word = "Ракеты", Value = own("Rockets"), Full = 12, Suffix = "" },
		{ Word = "Бомбы", Value = own("Bombs"), Full = 4, Suffix = "" },
		{ Word = "Улучшения", Value = levels, Full = #Upgrades.List * #Upgrades.Prices, Suffix = ` из {#Upgrades.List * #Upgrades.Prices}` },
	}
end

return PlaneFacts
