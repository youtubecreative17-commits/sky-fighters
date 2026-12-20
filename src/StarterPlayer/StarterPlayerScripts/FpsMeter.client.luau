--!strict
-- Test tool, works only in Studio: shows frames per second, and a click on it hides / shows the sea
-- so the player can see if the water is what makes the game slow. Remove before release.
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
if not RunService:IsStudio() then
	return
end

local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn, gui.DisplayOrder = "FpsMeter", false, 50
local label = Instance.new("TextButton")
label.AnchorPoint, label.Position, label.Size = Vector2.new(0.5, 0), UDim2.new(0.5, 0, 0, 4), UDim2.fromOffset(360, 26)
label.BackgroundColor3, label.BackgroundTransparency = Color3.new(0, 0, 0), 0.45
label.TextColor3, label.Font, label.TextSize = Color3.new(1, 1, 1), Enum.Font.GothamBold, 17
label.Parent = gui
gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")

local hidden: Instance? = nil
local oceanParent: Instance? = nil
local function toggle()
	if hidden then
		hidden.Parent = oceanParent
		hidden = nil
	else
		local world = workspace:FindFirstChild("World")
		local ocean = world and world:FindFirstChild("Ocean")
		if ocean then
			hidden, oceanParent = ocean, ocean.Parent
			ocean.Parent = nil
		end
	end
end
label.Activated:Connect(toggle)
UserInputService.InputBegan:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.F7 then
		toggle()
	end
end)

local frames, since = 0, os.clock()
RunService.Heartbeat:Connect(function()
	frames += 1
	local now = os.clock()
	if now - since >= 0.5 then
		local fps = frames / (now - since)
		label.Text = string.format("FPS %d  ·  вода %s (нажми)", math.floor(fps + 0.5), if hidden then "ВЫКЛ" else "вкл")
		label.TextColor3 = if fps >= 45 then Color3.fromRGB(140, 255, 150) elseif fps >= 25 then Color3.fromRGB(255, 220, 110) else Color3.fromRGB(255, 120, 110)
		frames, since = 0, now
	end
end)
