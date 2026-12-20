--!strict
-- Purely visual life of the airbase: spinning radar antennas and blinking red beacons.
-- Works through tags, so it also handles parts that stream in and out.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local SPIN = math.rad(50) -- radians per second
local BLINK_PERIOD = 1.6
local MAX_DISTANCE = 3000 -- nobody can see the rotation from farther away

RunService.Heartbeat:Connect(function()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	local now = os.clock()
	for _, inst in ipairs(CollectionService:GetTagged("SpinningRadar")) do
		if inst:IsA("Model") and inst:IsDescendantOf(workspace) then
			local pivot = inst:GetPivot()
			if (pivot.Position - eye).Magnitude < MAX_DISTANCE then
				inst:PivotTo(CFrame.new(pivot.Position) * CFrame.Angles(0, (now * SPIN) % (math.pi * 2), 0))
			end
		end
	end
	local on = now % BLINK_PERIOD < BLINK_PERIOD * 0.4
	for _, inst in ipairs(CollectionService:GetTagged("BlinkingBeacon")) do
		if inst:IsA("BasePart") then
			local t = if on then 0 else 0.85
			if inst.Transparency ~= t then
				inst.Transparency = t
			end
		end
	end
end)
