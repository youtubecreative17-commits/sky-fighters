--!strict
-- Start menu: choose where to take off and press "В бой". After a crash a small panel lets the
-- player change the place before the automatic respawn.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Ui = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GlassUi"))
local Planes = require(ReplicatedStorage.Shared:WaitForChild("PlaneConfig"))
local make, C = Ui.Make, Ui.Color
local player = Players.LocalPlayer
local ReadyEvent = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("ClientReady") :: RemoteEvent

local OPTIONS = {
	{ id = "Airfield", title = "Аэродром", text = "Взлёт с полосы" },
	{ id = "Carrier", title = "Авианосец", text = "Старт с катапульты" },
	{ id = "Air", title = "В воздухе", text = "Сразу в бой" },
}
-- the jet on the airfield behind the menu
local EYE, LOOK, FOV = Vector3.new(-1806, 53, 2536), Vector3.new(-1844, 51, 2562), 38
local choice = "Airfield"
local started = false

local gui, root = Ui.Screen("StartMenu", 20)
gui.Enabled = false

-- the left side is darker, so the words are easy to read
local shade = make("Frame", {
	Name = "Shade", BackgroundColor3 = C.Glass, BorderSizePixel = 0, Position = UDim2.fromOffset(-300, -300), Size = UDim2.new(1, 600, 1, 600), ZIndex = 0,
}, root)
local fade = make("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.12), NumberSequenceKeypoint.new(0.35, 0.3), NumberSequenceKeypoint.new(0.75, 0.95), NumberSequenceKeypoint.new(1, 1) }) }, shade)

local main = make("Frame", { Name = "Main", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, root)
Ui.Text(main, { Name = "Title", Text = "SKY FIGHTERS", TextSize = 38, Position = UDim2.fromOffset(22, 52), Size = UDim2.fromOffset(340, 42) })
local function navButton(name: string, icon: string, word: string, y: number): TextButton
	local b = make("TextButton", { Name = name, Text = "", AutoButtonColor = false, Position = UDim2.fromOffset(22, y), Size = UDim2.fromOffset(176, 46) }, main)
	Ui.Glass(b, 14)
	Ui.PressLook(b)
	Ui.Icon(b, icon, 24, C.Gold, { Position = UDim2.fromOffset(13, 11) })
	Ui.Text(b, { Text = word, TextSize = 15, Position = UDim2.fromOffset(48, 0), Size = UDim2.new(1, -48, 1, 0) })
	return b
end
navButton("Shop", "plane", "Магазин", 112).Activated:Connect(function()
	local open = Ui.Hooks.OpenShop
	if open then
		open()
	end
end)
navButton("Map", "map", "Карта целей", 166).Activated:Connect(function()
	local open = Ui.Hooks.OpenMap
	if open then
		open(true)
	end
end)
Ui.Text(main, { Name = "Mine", Text = "Мой самолёт", TextSize = 12, TextColor3 = C.Soft, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -118), Size = UDim2.fromOffset(200, 16) })
local planeName = Ui.Text(main, { Name = "Plane", Text = Planes.Of(player).Title, TextSize = 22, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -91), Size = UDim2.fromOffset(240, 26) })
player:GetAttributeChangedSignal("WearPlane"):Connect(function()
	planeName.Text = Planes.Of(player).Title
end)

-- coins
local coins = make("Frame", { Name = "Coins", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 10), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 32) }, main)
Ui.Glass(coins)
make("UIPadding", { PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 14) }, coins)
Ui.Icon(coins, "coin", 20, C.Gold, { Position = UDim2.fromOffset(0, 6) })
local coinText = Ui.Text(coins, { Text = "0", TextSize = 16, Position = UDim2.fromOffset(27, 0), Size = UDim2.fromOffset(0, 32), AutomaticSize = Enum.AutomaticSize.X })
task.spawn(function()
	local stats = player:WaitForChild("leaderstats", 60)
	local value = stats and stats:WaitForChild("Монеты", 60) :: IntValue?
	if value then
		local function show()
			coinText.Text = Ui.Spaced(value.Value)
		end
		value.Changed:Connect(show)
		show()
	end
end)

-- who I am: the face, the name and the kills
local me = make("Frame", { Name = "Me", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 50), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 58) }, main)
Ui.Glass(me, 14)
make("UIPadding", { PaddingRight = UDim.new(0, 16) }, me)
local _, frame = Ui.Avatar(me, player.UserId, 58)
Ui.Text(me, { Name = "Name", Text = player.DisplayName, TextSize = 15, Position = UDim2.fromOffset(60, 11), Size = UDim2.fromOffset(0, 18), AutomaticSize = Enum.AutomaticSize.X })
local killText = Ui.Text(me, { Name = "Kills", Text = "Сбито: 0", TextSize = 12, TextColor3 = C.Soft, Position = UDim2.fromOffset(60, 31), Size = UDim2.fromOffset(0, 15), AutomaticSize = Enum.AutomaticSize.X })
local function showFrame()
	frame.Visible = player:GetAttribute("WearFrame") ~= nil
end
player:GetAttributeChangedSignal("WearFrame"):Connect(showFrame)
showFrame()
task.spawn(function()
	local stats = player:WaitForChild("leaderstats", 60)
	local kills = stats and stats:WaitForChild("Сбито", 60) :: IntValue?
	if kills then
		local function show()
			killText.Text = "Сбито: " .. Ui.Spaced(kills.Value)
		end
		kills.Changed:Connect(show)
		show()
	end
end)

local nextTitle = Ui.Text(root, {
	Name = "Next", Text = "Откуда взлетать в следующий раз", TextSize = 18, TextXAlignment = Enum.TextXAlignment.Center, AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 0.5, -44), Size = UDim2.fromOffset(460, 26), Visible = false,
})

local row = make("Frame", { Name = "Options", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 22, 1, -18), Size = UDim2.fromOffset(466, 54) }, root)
make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 8), SortOrder = Enum.SortOrder.LayoutOrder }, row)

local buttons: { [string]: TextButton } = {}
local function refresh()
	for id, b in buttons do
		local line = b:FindFirstChild("Line") :: UIStroke
		local mine = id == choice
		line.Color, line.Thickness, line.Transparency = if mine then C.Gold else C.White, if mine then 2.5 else 1, if mine then 0 else 0.8
	end
end

local function start()
	ReadyEvent:FireServer(choice)
	if not started then
		started = true
		gui.Enabled = false
		RunService:UnbindFromRenderStep("MenuCamera");
		(workspace.CurrentCamera :: Camera).FieldOfView = 70
	end
end

for i, option in OPTIONS do
	local b = make("TextButton", { Name = option.id, LayoutOrder = i, Text = "", AutoButtonColor = false, Size = UDim2.fromOffset(150, 54) }, row)
	Ui.Glass(b, 14)
	Ui.PressLook(b)
	Ui.Text(b, { Text = option.title, TextSize = 15, Position = UDim2.fromOffset(13, 9), Size = UDim2.new(1, -16, 0, 18) })
	Ui.Text(b, { Text = option.text, TextSize = 11, Font = Enum.Font.GothamMedium, TextColor3 = C.Soft, Position = UDim2.fromOffset(13, 29), Size = UDim2.new(1, -16, 0, 14) })
	buttons[option.id] = b
	b.Activated:Connect(function()
		choice = option.id
		refresh()
		if started then
			start() -- the server keeps it for the next jet
		end
	end)
end
refresh()

local go = make("TextButton", {
	Name = "Go", Text = "В бой", Font = Ui.Font, TextSize = 25, TextColor3 = C.Ink, BackgroundColor3 = C.Gold, BorderSizePixel = 0,
	AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -18, 1, -18), Size = UDim2.fromOffset(176, 62),
}, root)
Ui.Round(go, 16)
go.Activated:Connect(function()
	if not started then
		start()
	end
end)

local function showRespawnPanel()
	main.Visible, go.Visible, nextTitle.Visible = false, false, true
	fade.Transparency = NumberSequence.new(0.6)
	row.AnchorPoint, row.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	gui.Enabled = true
end

if not player:GetAttribute("ClientLoaded") then
	player:GetAttributeChangedSignal("ClientLoaded"):Wait()
end
gui.Enabled = true
-- the jet waits on the airfield, the camera drifts a little
local t0 = os.clock()
RunService:BindToRenderStep("MenuCamera", Enum.RenderPriority.Camera.Value + 5, function()
	local camera = workspace.CurrentCamera :: Camera
	local a = (os.clock() - t0) * 0.16
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = FOV
	camera.CFrame = CFrame.lookAt(EYE + Vector3.new(math.sin(a) * 3, math.sin(a * 0.7) * 1.2, math.sin(a) * 4), LOOK)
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
