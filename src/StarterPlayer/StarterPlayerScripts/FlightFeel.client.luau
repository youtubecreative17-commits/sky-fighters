--!strict
-- Overload in hard turns: the edges of the screen get dark, the middle stays visible.
-- The load is measured from the own jet: acceleration along its up axis, in g.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

-- our jets pull about 3.7 g in the hardest steady turn and a little over 4 g when pulling up
local START_G = 2.6 -- from here the edges start to get dark
local FULL_G = 4.6 -- darkest
local MAX_DARK = 0.75
local IMAGE = "rbxassetid://94347600846913"

local player = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name = "GLoad"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = -5 -- under the flight HUD
local edge = Instance.new("ImageLabel")
edge.Size = UDim2.fromScale(1, 1)
edge.BackgroundTransparency = 1
edge.Image = IMAGE
edge.ImageColor3 = Color3.new(0, 0, 0)
edge.ImageTransparency = 1
edge.ScaleType = Enum.ScaleType.Stretch
edge.Parent = gui
gui.Parent = player:WaitForChild("PlayerGui")

local lastV: Vector3? = nil
local load = 1
local dark = 0

RunService.Heartbeat:Connect(function(dt)
	local jets = workspace:FindFirstChild("Jets")
	local jet = jets and jets:FindFirstChild("Jet_" .. player.UserId)
	local body = jet and (jet :: Model).PrimaryPart
	local want = 0
	if body and dt > 0 and not (jet :: Model):GetAttribute("Sinking") then
		local v = body.AssemblyLinearVelocity
		if lastV then
			local a = (v - lastV) / dt
			local g = (a + Vector3.new(0, workspace.Gravity, 0)):Dot(body.CFrame.UpVector) / workspace.Gravity
			if g == g and math.abs(g) < 40 then -- ignore teleports and crashes
				load += (g - load) * (1 - math.exp(-dt * 4))
			end
		end
		lastV = v
		want = math.clamp((load - START_G) / (FULL_G - START_G), 0, 1) * MAX_DARK
	else
		lastV = nil
		load = 1
	end
	-- the eyes get dark slowly and come back a little faster
	dark += (want - dark) * (1 - math.exp(-dt * (if want > dark then 1.6 else 2.5)))
	edge.ImageTransparency = 1 - dark
	player:SetAttribute("GLoad", math.floor(load * 10) / 10)
end)
