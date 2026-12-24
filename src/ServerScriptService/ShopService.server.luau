--!strict
-- The shop: a client only names the upgrade; the price, the level and the coins are checked here.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Upgrades = require(ReplicatedStorage.Shared.UpgradeConfig)
local Coins = require(ServerScriptService.Coins)
local ShopBuy = ReplicatedStorage.Remotes:WaitForChild("ShopBuy") :: RemoteFunction

local known: { [string]: boolean } = {}
for _, upgrade in Upgrades.List do
	known[upgrade.Id] = true
end

-- answers "ok" | "poor" | "max" | "wait" | "fail"
ShopBuy.OnServerInvoke = function(player: Player, id: unknown): string
	if typeof(id) ~= "string" or not known[id] then
		return "fail"
	end
	return Coins.Buy(player, id, Upgrades.Prices)
end
