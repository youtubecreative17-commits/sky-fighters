--!strict
-- Start menu: choose where to take off. After a crash a small panel lets the player
-- change the choice before the automatic respawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local ReadyEvent = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("ClientReady") :: RemoteEvent
local airport = workspace:WaitForChild("World"):WaitForChild("Airport")
local RUNWAY = airport:GetAttribute("RunwayCFrame") :: CFrame

local OPTIONS = {
	{ id = "Airfield", title = "АЭРОДРОМ", text = "Взлёт с полосы", color = Color3.fromRGB(58, 120, 78) },
	{ id = "Carrier", title = "АВИАНОСЕЦ", text = "Старт с катапульты", color = Color3.fromRGB(88, 98, 116) },
	{ id = "Air", title = "В ВОЗДУХЕ", text = "Сразу в бой", color = Color3.fromRGB(52, 96, 150) },
}
local choice = "Airfield"
local started = false

local gui = Instance.new("ScreenGui")
gui.Name = "StartMenu"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 20
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")

local shade = Instance.new("Frame")
shade.Name = "Shade"
shade.Size = UDim2.fromScale(1, 1)
shade.BackgroundColor3 = Color3.fromRGB(8, 14, 22)
shade.BackgroundTransparency = 0.45
shade.BorderSizePixel = 0
shade.Parent = gui

local function text(parent: Instance, value: string, size: UDim2, pos: UDim2, maxSize: number, color: Color3?): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Size = size
	l.Position = pos
	l.Font = Enum.Font.GothamBold
	l.Text = value
	l.TextColor3 = color or Color3.new(1, 1, 1)
	l.TextScaled = true
	l.Parent = parent
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maxSize
	c.Parent = l
	return l
end

local title = text(gui, "SKY FIGHTERS", UDim2.fromScale(0.8, 0.14), UDim2.fromScale(0.1, 0.19), 72)
local subtitle = text(gui, "ОТКУДА НАЧАТЬ?", UDim2.fromScale(0.8, 0.07), UDim2.fromScale(0.1, 0.345), 30, Color3.fromRGB(190, 210, 230))

local row = Instance.new("Frame")
row.Name = "Options"
row.BackgroundTransparency = 1
row.Size = UDim2.fromScale(0.86, 0.32)
row.Position = UDim2.fromScale(0.07, 0.46)
row.Parent = gui
local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.HorizontalAlignment = Enum.HorizontalAlignment.Center
layout.VerticalAlignment = Enum.VerticalAlignment.Center
layout.Padding = UDim.new(0.025, 0)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = row

local strokes: { [string]: UIStroke } = {}
local function refresh()
	for id, s in pairs(strokes) do
		s.Transparency = if id == choice then 0 else 0.75
		s.Thickness = if id == choice then 4 else 1.5
	end
end

local function choose(id: string)
	choice = id
	refresh()
	ReadyEvent:FireServer(id)
	if not started then
		started = true
		gui.Enabled = false
		RunService:UnbindFromRenderStep("MenuCamera")
	end
end

for i, option in ipairs(OPTIONS) do
	local b = Instance.new("TextButton")
	b.Name = option.id
	b.LayoutOrder = i
	b.Size = UDim2.fromScale(0.31, 1)
	b.BackgroundColor3 = option.color
	b.BackgroundTransparency = 0.1
	b.Text = ""
	b.Parent = row
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.1, 0)
	corner.Parent = b
	local s = Instance.new("UIStroke")
	s.Color = Color3.new(1, 1, 1)
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = b
	strokes[option.id] = s
	text(b, option.title, UDim2.fromScale(0.88, 0.36), UDim2.fromScale(0.06, 0.2), 38)
	text(b, option.text, UDim2.fromScale(0.88, 0.2), UDim2.fromScale(0.06, 0.6), 22, Color3.fromRGB(225, 235, 240))
	b.Activated:Connect(function()
		choose(option.id)
	end)
end
refresh()

local function showRespawnPanel()
	title.Visible = false
	shade.BackgroundTransparency = 0.75
	subtitle.Text = "СЛЕДУЮЩИЙ СТАРТ"
	row.Size = UDim2.fromScale(0.7, 0.22)
	row.Position = UDim2.fromScale(0.15, 0.4)
	gui.Enabled = true
end

if not player:GetAttribute("ClientLoaded") then
	player:GetAttributeChangedSignal("ClientLoaded"):Wait()
end
gui.Enabled = true
-- slow flight around the base behind the menu
local t0 = os.clock()
RunService:BindToRenderStep("MenuCamera", Enum.RenderPriority.Camera.Value + 5, function()
	local camera = workspace.CurrentCamera :: Camera
	local a = (os.clock() - t0) * 0.05 + 0.9
	local centre = (RUNWAY * CFrame.new(-250, 30, -60)).Position
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(centre + Vector3.new(math.cos(a) * 620, 190, math.sin(a) * 620), centre)
end)

-- The server destroys the character after a crash; CharacterRemoving does not reach
-- the client then, so the character itself is watched.
local function watch(character: Model)
	if started then
		gui.Enabled = false
	end
	character.AncestryChanged:Connect(function()
		if started and not character:IsDescendantOf(workspace) and (player.Character == character or player.Character == nil) then
			showRespawnPanel()
		end
	end)
end
player.CharacterAdded:Connect(watch)
if player.Character then
	watch(player.Character)
end
