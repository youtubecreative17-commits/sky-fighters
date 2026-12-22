--!strict
-- The button (and the key B) that calls the peaceful bot. Seen only by those whom the server allows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Toggle = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("TestBot") :: RemoteEvent
local player = Players.LocalPlayer
local jets = workspace:WaitForChild("Jets")
local parked = workspace:WaitForChild("ParkedJets")
local me = "Jet_" .. player.UserId

local gui = Instance.new("ScreenGui")
gui.Name = "TestBotHUD"
gui.ResetOnSpawn = false
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")

local button = Instance.new("TextButton")
button.Name = "TestBot"
button.Size = UDim2.fromScale(0.12, 0.09)
button.Position = UDim2.fromScale(0.015, 0.41)
button.BackgroundTransparency = 0.25
button.Font = Enum.Font.GothamBold
button.TextColor3 = Color3.new(1, 1, 1)
button.TextScaled = true
button.Parent = gui
-- the second button: the bot sends one rocket to its owner
local ask = button:Clone()
ask.Name = "TestRocket"
ask.Position = UDim2.fromScale(0.145, 0.41)
ask.BackgroundColor3 = Color3.fromRGB(170, 105, 35)
ask.Parent = gui

for _, b in { button, ask } do
local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0.3, 0)
corner.Parent = b
local pad = Instance.new("UIPadding")
pad.PaddingTop, pad.PaddingBottom = UDim.new(0.2, 0), UDim.new(0.2, 0)
pad.PaddingLeft, pad.PaddingRight = UDim.new(0.06, 0), UDim.new(0.06, 0)
pad.Parent = b
end

local function flying(): boolean
	return jets:FindFirstChild(me) ~= nil or parked:FindFirstChild(me) ~= nil
end

local function refresh()
	local on = player:GetAttribute("TestBotOn") == true
	gui.Enabled = player:GetAttribute("CanTestBot") == true and flying()
	local key = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then "" else " (B)"
	button.Text = (if on then "УБРАТЬ БОТА" else "ПОЗВАТЬ БОТА") .. key
	ask.Visible = on
	ask.Text = "РАКЕТА В МЕНЯ" .. (if key == "" then "" else " (N)")
	button.BackgroundColor3 = if on then Color3.fromRGB(150, 60, 55) else Color3.fromRGB(45, 95, 140)
end

local function press()
	if gui.Enabled then
		Toggle:FireServer()
	end
end
button.Activated:Connect(press)
local function rocket()
	if gui.Enabled and ask.Visible then
		Toggle:FireServer("rocket")
	end
end
ask.Activated:Connect(rocket)
UserInputService.InputBegan:Connect(function(input, processed)
	if not processed and input.KeyCode == Enum.KeyCode.B then
		press()
	elseif not processed and input.KeyCode == Enum.KeyCode.N then
		rocket()
	end
end)

for _, name in { "TestBotOn", "CanTestBot" } do
	player:GetAttributeChangedSignal(name):Connect(refresh)
end
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refresh)
for _, folder in { jets, parked } do
	folder.ChildAdded:Connect(refresh)
	folder.ChildRemoved:Connect(refresh)
end
refresh()
