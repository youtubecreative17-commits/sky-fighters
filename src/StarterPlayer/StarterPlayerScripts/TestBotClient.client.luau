--!strict
-- The button (and the key B) that calls the peaceful bot. Seen only by those whom the server allows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Ui = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GlassUi"))
local Toggle = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("TestBot") :: RemoteEvent
local player = Players.LocalPlayer
local jets = workspace:WaitForChild("Jets")
local parked = workspace:WaitForChild("ParkedJets")
local me = "Jet_" .. player.UserId

local gui, root = Ui.Screen("TestBotHUD")
gui.Enabled = false

local function make(name: string, y: number): TextButton
	local b = Ui.Make("TextButton", { Name = name, Font = Ui.Font, TextSize = 11, TextColor3 = Ui.Color.White, AutoButtonColor = false, Position = UDim2.fromOffset(188, y), Size = UDim2.fromOffset(124, 26) }, root)
	Ui.Glass(b)
	Ui.PressLook(b)
	return b
end
local button = make("TestBot", 150)
-- the second button: the bot sends one rocket to its owner
local ask = make("TestRocket", 180)

local function flying(): boolean
	return jets:FindFirstChild(me) ~= nil or parked:FindFirstChild(me) ~= nil
end

local function refresh()
	local on = player:GetAttribute("TestBotOn") == true
	gui.Enabled = player:GetAttribute("CanTestBot") == true and flying()
	local key = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then "" else " (B)"
	button.Text = (if on then "Убрать бота" else "Позвать бота") .. key
	ask.Visible = on
	ask.Text = "Ракета в меня" .. (if key == "" then "" else " (N)")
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
