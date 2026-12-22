--!strict
-- Far jets are not streamed to a client, so the server sends the places of all flying players
-- a few times a second. One record is 15 bytes: user id, x, y, z, protected or not.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.CombatConfig)
local Combat = require(ServerScriptService.Combat)
local RadarData = ReplicatedStorage.Remotes:WaitForChild("RadarData") :: UnreliableRemoteEvent
local jets = workspace:WaitForChild("Jets")

local RECORD = 15
local MOST = 60 -- an unreliable event carries up to 1000 bytes

local function short(x: number): number
	return math.clamp(math.round(x), -32000, 32000)
end

while true do
	task.wait(Config.RadarInterval)
	local list: { Model } = {}
	for _, jet in jets:GetChildren() do
		if jet:IsA("Model") and jet.PrimaryPart and jet:GetAttribute("OwnerUserId") and ((jet:GetAttribute("Health") or 0) :: number) > 0 and #list < MOST then
			table.insert(list, jet)
		end
	end
	local data = buffer.create(#list * RECORD)
	for i, jet in list do
		local at = (i - 1) * RECORD
		local p = (jet.PrimaryPart :: BasePart).Position
		buffer.writef64(data, at, jet:GetAttribute("OwnerUserId") :: number)
		buffer.writei16(data, at + 8, short(p.X))
		buffer.writei16(data, at + 10, short(p.Y))
		buffer.writei16(data, at + 12, short(p.Z))
		buffer.writeu8(data, at + 14, if Combat.IsProtected(jet) then 1 else 0)
	end
	RadarData:FireAllClients(data)
end
