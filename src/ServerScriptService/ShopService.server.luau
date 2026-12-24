--!strict
-- The shop: a client only names the thing; the price, the owner and the coins are checked here.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local Upgrades = require(ReplicatedStorage.Shared.UpgradeConfig)
local Catalog = require(ReplicatedStorage.Shared.ShopCatalog)
local Coins = require(ServerScriptService.Coins)
local Combat = require(ServerScriptService.Combat)
local Remotes = ReplicatedStorage.Remotes
local ShopBuy = Remotes:WaitForChild("ShopBuy") :: RemoteFunction
local VictoryFx = Remotes:WaitForChild("VictoryFx") :: RemoteEvent

local upgrade: { [string]: boolean } = {}
for _, u in Upgrades.List do
	upgrade[u.Id] = true
end
local lastWear: { [Player]: number } = {}

-- what: "buy" | "wear" | "off"
-- answers "ok" | "poor" | "max" | "wait" | "fail"
ShopBuy.OnServerInvoke = function(player: Player, id: unknown, what: unknown): string
	if typeof(id) ~= "string" then
		return "fail"
	elseif upgrade[id] then
		return Coins.Buy(player, id, Upgrades.Prices)
	end
	local item = Catalog.Items[id]
	if not item then
		return "fail"
	end
	if what == "wear" or what == "off" then
		local now = os.clock()
		if now - (lastWear[player] or 0) < 0.1 then
			return "wait"
		end
		lastWear[player] = now
		local wear = {}
		for _, part in item.Parts or { item.Id } do
			wear[Catalog.Items[part].Slot] = if what == "wear" then part else false
		end
		return Coins.Wear(player, wear)
	end
	local missing, price = Catalog.Deal(item, function(part)
		return Coins.Owns(player, part)
	end)
	if #missing == 0 then
		return "max"
	end
	local wear = {}
	for _, part in item.Parts or { item.Id } do
		wear[Catalog.Items[part].Slot] = part -- new things are put on at once
	end
	return Coins.BuyThings(player, missing, price, wear)
end
Players.PlayerRemoving:Connect(function(player)
	lastWear[player] = nil
end)

-- the victory effect: everybody sees it where the enemy was shot down (the jet itself may be gone already)
Combat.Killed:Connect(function(_model: Model, attacker: Player?, where: Vector3)
	if attacker and Catalog.Wears(attacker, "Victory") then
		VictoryFx:FireAllClients(where)
	end
end)
