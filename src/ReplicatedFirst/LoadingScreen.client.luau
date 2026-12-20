--!strict
-- Loading screen (runs first, from ReplicatedFirst). While it is shown the game downloads the
-- meshes, textures and sounds of the important places and streams the map around the starts,
-- so nothing appears in front of the player in the first seconds. It covers the start menu and
-- fades out when everything is ready. After 15 s a "skip" button appears: the rest loads in game.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local TweenService = game:GetService("TweenService")

local SKIP_AFTER = 15
-- where the starts are: the airfield and the carrier
local STARTS = { Vector3.new(-1600, 60, 2640), Vector3.new(2020, 40, 2050) }

local player = Players.LocalPlayer
local gui = Instance.new("ScreenGui")
gui.Name = "LoadingScreen"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 1000
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local back = Instance.new("Frame")
back.Size = UDim2.fromScale(1, 1)
back.BackgroundColor3 = Color3.fromRGB(10, 16, 26)
back.BorderSizePixel = 0
back.Active = true -- nothing under it can be pressed
back.Parent = gui
local shade = Instance.new("UIGradient")
shade.Rotation = 90
shade.Color = ColorSequence.new(Color3.fromRGB(26, 42, 64), Color3.fromRGB(6, 10, 18))
shade.Parent = back

local function text(name: string, size: UDim2, pos: UDim2, color: Color3, maxSize: number, font: Enum.Font): TextLabel
	local l = Instance.new("TextLabel")
	l.Name = name
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Size, l.Position = size, pos
	l.BackgroundTransparency = 1
	l.TextColor3 = color
	l.Font = font
	l.TextScaled = true
	l.Text = ""
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maxSize
	c.Parent = l
	l.Parent = back
	return l
end

local title = text("Title", UDim2.fromScale(0.8, 0.16), UDim2.fromScale(0.5, 0.36), Color3.fromRGB(240, 244, 250), 96, Enum.Font.GothamBlack)
title.Text = "SKY FIGHTERS"
local line = Instance.new("Frame")
line.AnchorPoint = Vector2.new(0.5, 0.5)
line.Size, line.Position = UDim2.new(0.22, 0, 0, 3), UDim2.fromScale(0.5, 0.455)
line.BackgroundColor3 = Color3.fromRGB(120, 220, 140)
line.BorderSizePixel = 0
line.Parent = back

local status = text("Status", UDim2.fromScale(0.7, 0.05), UDim2.fromScale(0.5, 0.6), Color3.fromRGB(190, 204, 222), 28, Enum.Font.GothamMedium)
status.Text = "Запуск…"

local bar = Instance.new("Frame")
bar.AnchorPoint = Vector2.new(0.5, 0.5)
bar.Size, bar.Position = UDim2.new(0.5, 0, 0, 14), UDim2.fromScale(0.5, 0.66)
bar.BackgroundColor3 = Color3.fromRGB(34, 46, 64)
bar.BorderSizePixel = 0
bar.Parent = back
local barCorner = Instance.new("UICorner")
barCorner.CornerRadius = UDim.new(1, 0)
barCorner.Parent = bar
local fill = Instance.new("Frame")
fill.Size = UDim2.fromScale(0, 1)
fill.BackgroundColor3 = Color3.fromRGB(120, 220, 140)
fill.BorderSizePixel = 0
fill.Parent = bar
local fillCorner = barCorner:Clone()
fillCorner.Parent = fill

local skip = Instance.new("TextButton")
skip.AnchorPoint = Vector2.new(0.5, 0.5)
skip.Size, skip.Position = UDim2.fromScale(0.2, 0.07), UDim2.fromScale(0.5, 0.78)
skip.BackgroundColor3 = Color3.fromRGB(44, 60, 84)
skip.TextColor3 = Color3.fromRGB(230, 236, 244)
skip.Font = Enum.Font.GothamBold
skip.TextScaled = true
skip.Text = "Пропустить"
skip.Visible = false
skip.AutoButtonColor = true
local skipCorner = Instance.new("UICorner")
skipCorner.CornerRadius = UDim.new(0.3, 0)
skipCorner.Parent = skip
local skipSize = Instance.new("UITextSizeConstraint")
skipSize.MaxTextSize = 26
skipSize.Parent = skip
local skipMin = Instance.new("UISizeConstraint")
skipMin.MinSize = Vector2.new(150, 44) -- big enough for a finger
skipMin.Parent = skip
skip.Parent = back

gui.Parent = player:WaitForChild("PlayerGui")
ReplicatedFirst:RemoveDefaultLoadingScreen()

local done = false
local function close()
	if done then
		return
	end
	done = true
	player:SetAttribute("Loaded", true)
	local info = TweenInfo.new(0.6)
	for _, d in back:GetDescendants() do
		if d:IsA("TextLabel") or d:IsA("TextButton") then
			TweenService:Create(d, info, { TextTransparency = 1, BackgroundTransparency = 1 }):Play()
		elseif d:IsA("Frame") then
			TweenService:Create(d, info, { BackgroundTransparency = 1 }):Play()
		end
	end
	TweenService:Create(back, info, { BackgroundTransparency = 1 }):Play()
	task.delay(0.7, function()
		gui:Destroy()
	end)
end
skip.Activated:Connect(close)
task.delay(SKIP_AFTER, function()
	if not done then
		skip.Visible = true
	end
end)

-- progress: every step has a share of the bar
local shown = 0
local function show(label: string, part: number)
	part = math.clamp(part, 0, 1)
	if part > shown then
		shown = part
		TweenService:Create(fill, TweenInfo.new(0.25), { Size = UDim2.fromScale(part, 1) }):Play()
	end
	status.Text = `{label}… {math.floor(shown * 100)}%`
end

local function find(path: { string }): Instance?
	local at: Instance? = game
	for _, name in path do
		at = at and at:FindFirstChild(name)
	end
	return at
end

-- what is loaded, in this order, with its share of the bar
local STEPS: { { label: string, share: number, paths: { { string } }?, stream: boolean?, forest: boolean? } } = {
	{ label = "Загружаем игру", share = 0.08 },
	{ label = "Загружаем карту вокруг старта", share = 0.18, stream = true },
	{ label = "Загружаем самолёты", share = 0.12, paths = { { "Workspace", "ParkedJets" } } },
	{ label = "Загружаем аэродром", share = 0.1, paths = { { "Workspace", "World", "Airport" } } },
	{ label = "Загружаем авианосец", share = 0.1, paths = { { "Workspace", "World", "AircraftCarrier" } } },
	{ label = "Загружаем цели и базы", share = 0.14, paths = { { "ReplicatedStorage", "TargetStates" }, { "Workspace", "World", "EnemyAirbase" }, { "Workspace", "World", "MilitaryBase" }, { "Workspace", "World", "MilitaryFactory" }, { "Workspace", "World", "AmmoDepot" } } },
	{ label = "Загружаем порт", share = 0.05, paths = { { "Workspace", "World", "Port" } } },
	{ label = "Загружаем лес и море", share = 0.05, paths = { { "ReplicatedStorage", "ForestMeshes" }, { "ReplicatedStorage", "ForestMeshesFar" }, { "Workspace", "World", "Ocean" }, { "Workspace", "World", "FarView" } } },
	{ label = "Загружаем небо и звуки", share = 0.04, paths = { { "Lighting" }, { "SoundService" } } },
	{ label = "Сажаем лес", share = 0.14, forest = true },
}

task.spawn(function()
	local before = 0
	for _, step in STEPS do
		if done then
			break
		end
		local from, to = before, before + step.share
		before = to
		show(step.label, from)
		if step.stream then
			-- the map is streamed: ask for the places where the player can start
			for i, at in STARTS do
				pcall(function()
					player:RequestStreamAroundAsync(at, 12)
				end)
				show(step.label, from + (to - from) * i / #STARTS)
			end
		elseif step.forest then
			-- VegetationLOD builds the light trees of the whole map and reports ForestProgress
			while not done do
				local f = player:GetAttribute("ForestProgress")
				local part = if typeof(f) == "number" then f else 0
				show(step.label, from + (to - from) * part)
				if part >= 1 then
					break
				end
				task.wait(0.1)
			end
		elseif step.paths then
			local list: { Instance } = {}
			for _, p in step.paths do
				local inst = find(p)
				if inst then
					table.insert(list, inst)
				end
			end
			local total = 0
			for _, inst in list do
				for _, d in inst:GetDescendants() do
					if d:IsA("MeshPart") or d:IsA("SurfaceAppearance") or d:IsA("Decal") or d:IsA("Texture") or d:IsA("Sound") or d:IsA("SpecialMesh") or d:IsA("Sky") then
						total += 1
					end
				end
			end
			local got = 0
			if #list > 0 then
				pcall(function()
					ContentProvider:PreloadAsync(list, function()
						got += 1
						show(step.label, from + (to - from) * math.min(got / math.max(total, 1), 1))
					end)
				end)
			end
		else
			if not game:IsLoaded() then
				game.Loaded:Wait()
			end
		end
		show(step.label, to)
	end
	if not done then
		show("Готово", 1)
		task.wait(0.4)
		close()
	end
end)
