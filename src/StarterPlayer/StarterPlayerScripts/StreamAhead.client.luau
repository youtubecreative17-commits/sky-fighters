--!strict
-- A jet flies faster than the map streams in around it. Every LOOK_EVERY seconds the place
-- where the own jet will be in a few seconds is asked for, so houses and trees are already
-- there when the jet arrives. One request at a time; a request that hangs is just left.
local Players = game:GetService("Players")

local LOOK_EVERY = 1.5
local SECONDS_AHEAD = 5
local MAX_AHEAD = 3000 -- studs
local MIN_SPEED = 120 -- slower than this the normal streaming is enough

local player = Players.LocalPlayer
local busy = false

while true do
	task.wait(LOOK_EVERY)
	local jets = workspace:FindFirstChild("Jets")
	local jet = jets and jets:FindFirstChild("Jet_" .. player.UserId)
	local body = jet and (jet :: Model).PrimaryPart
	if body and not busy and player:GetAttribute("Loaded") ~= false then
		local v = body.AssemblyLinearVelocity
		if v.Magnitude > MIN_SPEED then
			local ahead = v * SECONDS_AHEAD
			if ahead.Magnitude > MAX_AHEAD then
				ahead = ahead.Unit * MAX_AHEAD
			end
			local at = body.Position + Vector3.new(ahead.X, 0, ahead.Z)
			busy = true
			task.spawn(function()
				pcall(function()
					player:RequestStreamAroundAsync(at, 3)
				end)
				busy = false
			end)
		end
	end
end
