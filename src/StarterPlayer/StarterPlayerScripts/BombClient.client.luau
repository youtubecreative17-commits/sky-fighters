--!strict
-- Air bombs on the player's side: the button and the key C, the mark where a bomb would fall,
-- bombs under the wings of all jets, falling bombs and their blast.
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("BombConfig"))
local Ui = require(Shared:WaitForChild("GlassUi"))
local SoundConfig = require(Shared:WaitForChild("SoundConfig"))
local SoundKit = require(Shared:WaitForChild("SoundKit"))
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local DropBomb = remotes:WaitForChild("DropBomb") :: RemoteEvent
local BombFx = remotes:WaitForChild("BombFx") :: RemoteEvent
local bombModel = ReplicatedStorage:WaitForChild("BombModel") :: Model

local player = Players.LocalPlayer
local jets = workspace:WaitForChild("Jets")
local parked = workspace:WaitForChild("ParkedJets")
local PHONE = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

local function isTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
local function count(who: Player, name: string): number
	return (who:GetAttribute(name) or 0) :: number
end
local function myBody(): BasePart?
	local jet = jets:FindFirstChild("Jet_" .. player.UserId) :: Model?
	return if jet and not jet:GetAttribute("Sinking") then jet.PrimaryPart else nil
end

-- ===== bombs under the wings =====
local function bomb(parent: Instance): (Model, BasePart)
	local m = bombModel:Clone()
	m.Name = "Bomb"
	m.Parent = parent
	return m, m.PrimaryPart :: BasePart
end

local function hang(jet: Instance)
	if not jet:IsA("Model") then
		return
	end
	local owner = Players:GetPlayerByUserId((jet:GetAttribute("OwnerUserId") or 0) :: number)
	local body = jet.PrimaryPart
	local own = jet:FindFirstChild("Bombs")
	if not owner or not body then
		return
	end
	if not own then
		own = Instance.new("Folder")
		own.Name = "Bombs"
		own.Parent = jet
		if count(owner, "MaxBombs") > 0 then
			for _, pylon in Config.Pylons do -- the holder stays when the bomb is gone
				local p = Instance.new("Part")
				p.Name, p.Size, p.Color, p.Material = "Holder", Vector3.new(0.35, 1.1, 3.4), Color3.fromRGB(104, 110, 124), Enum.Material.SmoothPlastic
				p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, true
				p.CFrame = body.CFrame * CFrame.new(pylon + Vector3.new(0, 1.15, 0))
				local weld = Instance.new("WeldConstraint")
				weld.Part0, weld.Part1 = body, p
				weld.Parent = p
				p.Parent = own
			end
		end
	end
	-- the last pylon is emptied first, like on the server
	local left = count(owner, "Bombs")
	for i, pylon in Config.Pylons do
		local there = (own :: Instance):FindFirstChild("Pylon" .. i)
		if i <= left and not there then
			local m, main = bomb(own :: Instance)
			m.Name = "Pylon" .. i
			m:PivotTo(body.CFrame * CFrame.new(pylon))
			local weld = Instance.new("WeldConstraint")
			weld.Part0, weld.Part1 = body, main
			weld.Parent = main
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					p.Anchored = false
				end
			end
		elseif i > left and there then
			there:Destroy()
		end
	end
end
local function hangAll()
	for _, folder in { jets, parked } do
		for _, jet in folder:GetChildren() do
			hang(jet)
		end
	end
end
for _, folder in { jets, parked } do
	folder.ChildAdded:Connect(function(jet)
		task.wait() -- the parts come a moment later
		hang(jet)
	end)
end
local function follow(who: Player)
	who:GetAttributeChangedSignal("Bombs"):Connect(hangAll)
end
Players.PlayerAdded:Connect(follow)
for _, p in Players:GetPlayers() do
	follow(p)
end

-- ===== button and key =====
local gui = Instance.new("ScreenGui")
gui.Name = "BombHUD"
gui.ResetOnSpawn = false
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")
local hud, root = Ui.Screen("BombPanel")
Ui.Follow(hud, gui)
local button, word = Ui.FlightButton(root, "Bomb", "bomb", "Бомба", 68, 264, 216, Color3.fromRGB(92, 112, 62))

local lastDrop = 0
local function drop()
	local now = os.clock()
	local body = myBody()
	if not body or now - lastDrop < Config.Interval or count(player, "Bombs") <= 0 or player:GetAttribute("MapOpen") then
		return
	end
	lastDrop = now
	DropBomb:FireServer(body.Position, body.AssemblyLinearVelocity)
	SoundKit.Play(SoundConfig.GearLock, 0.9, 0.8) -- the lock of the pylon opens
end
button.InputBegan:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		drop()
	end
end)
UserInputService.InputBegan:Connect(function(input, processed)
	if not processed and input.KeyCode == Enum.KeyCode.C then
		drop()
	end
end)

-- ===== the mark on the ground =====
local mark = Ui.Make("Frame", { Name = "Mark", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(40, 40), BackgroundTransparency = 1, Visible = false }, gui) :: Frame
local dark = Ui.Make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, mark)
Ui.Round(dark)
Ui.Line(dark, Color3.fromRGB(20, 28, 40), 6, 0.5) -- keeps the ring visible on sand
local ring = Ui.Make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 2 }, mark)
Ui.Round(ring)
local ringLine = Ui.Line(ring, Ui.Color.Gold, 3)
local dot = Ui.Make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(8, 8), BackgroundColor3 = Ui.Color.Gold, BorderSizePixel = 0, ZIndex = 2 }, mark)
Ui.Round(dot)
local markWord = Ui.Text(mark, { TextSize = 14, TextStrokeTransparency = 0.4, TextXAlignment = Enum.TextXAlignment.Left, Position = UDim2.new(1, 10, 0.5, -9), Size = UDim2.fromOffset(160, 18) }) -- beside the ring: below it is the health bar

local params = Config.Params()
local around = OverlapParams.new()
around.FilterType = Enum.RaycastFilterType.Include
around.FilterDescendantsInstances = { workspace.World:WaitForChild("Targets") }
local spot: Vector3? = nil -- where the bomb would fall now
local shown = Vector3.zero -- the same, moving smoothly
local onTarget = false

local function anyTarget(point: Vector3): boolean
	for _, p in workspace:GetPartBoundsInRadius(point, (Config.Radius + Config.FullRadius) / 2, around) do
		if p.Name == "Solid" then
			local m = p:FindFirstAncestorOfClass("Model")
			while m and m:GetAttribute("Condition") == nil do
				m = m:FindFirstAncestorOfClass("Model")
			end
			if m and m:GetAttribute("Condition") ~= "Destroyed" then
				return true
			end
		end
	end
	return false
end

local slow = 0
RunService:BindToRenderStep("BombHUD", Enum.RenderPriority.Camera.Value + 3, function(dt)
	local body = myBody()
	gui.Enabled = body ~= nil and count(player, "MaxBombs") > 0
	if not body or not gui.Enabled then
		mark.Visible, spot = false, nil
		return
	end
	local left = count(player, "Bombs")
	local v = body.AssemblyLinearVelocity
	slow -= dt
	if slow <= 0 then -- the way down is counted 12 times a second, between them the mark glides
		slow = 0.08
		button.Visible = isTouch()
		local wait = math.max(0, math.ceil(count(player, "BombsBackAt") - workspace:GetServerTimeNow()))
		word.Text = if left > 0 then `Бомба {left}` else `{wait} с`
		word.TextColor3 = if left > 0 then Ui.Color.White else Ui.Color.Gold
		local landing = if left > 0 and not player:GetAttribute("MapOpen")
			then Config.Land(body.CFrame:PointToWorldSpace(Vector3.new(0, Config.Pylons[1].Y, Config.Pylons[1].Z)), v + Config.Push, Config.SightTime, params) else nil
		if landing and not spot then
			shown = landing.point
		end
		spot = if landing then landing.point else nil
		onTarget = landing ~= nil and not landing.water and anyTarget(landing.point)
	end
	local at = spot
	if not at then
		mark.Visible = false
		return
	end
	local glide = Vector3.new(v.X, 0, v.Z) * dt
	at += glide
	spot = at
	shown = (shown + glide):Lerp(at, math.min(1, dt * 12))
	local screen, on = workspace.CurrentCamera:WorldToScreenPoint(shown)
	mark.Visible = on and screen.Z > 0
	mark.Position = UDim2.fromOffset(screen.X, screen.Y)
	local color = if onTarget then Ui.Color.Red else Ui.Color.Gold
	ringLine.Color, dot.BackgroundColor3, markWord.TextColor3 = color, color, color
	markWord.Text = if not onTarget then "Бомба" elseif isTouch() then "Сбрасывай!" else "Сбрасывай! (C)"
end)

-- ===== falling and blast =====
local folder = Instance.new("Folder")
folder.Name = "LocalBombs"
folder.Parent = workspace
local anchor = Instance.new("Part") -- stands in the origin and carries the effects
anchor.Anchored, anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = true, false, false, false
anchor.Transparency, anchor.Size, anchor.CFrame = 1, Vector3.one, CFrame.identity
anchor.Parent = folder

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local BOOM = "rbxasset://textures/particles/explosion01_implosion_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
local rgb = Color3.fromRGB
local function seq(...: number): NumberSequence
	local list, keys = { ... }, {}
	for i = 1, #list, 2 do
		table.insert(keys, NumberSequenceKeypoint.new(list[i], list[i + 1]))
	end
	return NumberSequence.new(keys)
end
local function burst(at: Attachment, amount: number, props: { [string]: any })
	local e = Instance.new("ParticleEmitter")
	e.Enabled, e.Rotation, e.RotSpeed = false, NumberRange.new(0, 360), NumberRange.new(-30, 30)
	for k, value in props do
		(e :: any)[k] = value
	end
	e.Parent = at
	e:Emit(math.ceil(amount * (if PHONE then 0.55 else 1)))
end

local function blast(pos: Vector3, water: boolean)
	local dist = (workspace.CurrentCamera.CFrame.Position - pos).Magnitude
	SoundKit.Blast(pos, 2.4, if water then "water" else "target")
	if dist > 7000 then
		return
	end
	local at = Instance.new("Attachment")
	at.Position = pos + Vector3.new(0, 4, 0)
	at.Parent = anchor
	Debris:AddItem(at, 8)
	if water then
		burst(at, 30, {
			Texture = SMOKE, Color = ColorSequence.new(rgb(228, 241, 246)), Size = seq(0, 14, 1, 46), Transparency = seq(0, 0.15, 0.6, 0.5, 1, 1),
			Lifetime = NumberRange.new(1.4, 2.4), Speed = NumberRange.new(60, 170), SpreadAngle = Vector2.new(14, 14), Acceleration = Vector3.new(0, -85, 0),
		})
		return
	end
	-- fire
	burst(at, 24, {
		Texture = BOOM, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, rgb(255, 246, 210)), ColorSequenceKeypoint.new(0.3, rgb(255, 168, 60)), ColorSequenceKeypoint.new(1, rgb(110, 36, 14)) }),
		Size = seq(0, 26, 0.25, 72, 1, 92), Transparency = seq(0, 0, 0.5, 0.2, 1, 1), Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(15, 75), SpreadAngle = Vector2.new(180, 180), Drag = 3,
		LightEmission = 0.85, LightInfluence = 0, Brightness = 3, ZOffset = 3,
	})
	-- a column of earth and black smoke
	burst(at, 26, {
		Texture = SMOKE, Color = ColorSequence.new(rgb(92, 78, 62), rgb(58, 54, 50)), Size = seq(0, 18, 1, 88), Transparency = seq(0, 0.1, 0.5, 0.4, 1, 1),
		Lifetime = NumberRange.new(3, 6.5), Speed = NumberRange.new(40, 150), SpreadAngle = Vector2.new(20, 20), Drag = 1.3, Acceleration = Vector3.new(4, 4, 0),
	})
	-- dust runs along the ground
	burst(at, 26, {
		Texture = SMOKE, Color = ColorSequence.new(rgb(176, 160, 134)), Size = seq(0, 12, 1, 58), Transparency = seq(0, 0.35, 0.5, 0.6, 1, 1),
		Lifetime = NumberRange.new(1.2, 2.4), Speed = NumberRange.new(110, 210), SpreadAngle = Vector2.new(180, 8), EmissionDirection = Enum.NormalId.Front, Drag = 2.2,
	})
	burst(at, 34, {
		Texture = SPARK, Color = ColorSequence.new(rgb(255, 200, 110)), Size = seq(0, 4, 1, 0), Lifetime = NumberRange.new(0.8, 2), Speed = NumberRange.new(70, 230), SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, -95, 0), LightEmission = 1, LightInfluence = 0, Brightness = 4,
	})
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = rgb(255, 180, 90), 60, 10
	light.Parent = at
	Debris:AddItem(light, 0.3)
	-- the wave shows how far the bomb reaches
	local wave = Instance.new("Part")
	wave.Shape, wave.Material, wave.Color = Enum.PartType.Ball, Enum.Material.ForceField, rgb(255, 236, 205)
	wave.Anchored, wave.CanCollide, wave.CanQuery, wave.CanTouch, wave.CastShadow = true, false, false, false, false
	wave.Size, wave.Position, wave.Transparency = Vector3.one * 20, pos, 0.2
	wave.Parent = folder
	local time = Config.Radius / Config.Wave
	TweenService:Create(wave, TweenInfo.new(time, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = Vector3.one * Config.Radius * 2, Transparency = 1 }):Play()
	Debris:AddItem(wave, time + 0.1)
end

type Falling = { model: Model, from: Vector3, v: Vector3, t: number }
local falling: { [number]: Falling } = {}
BombFx.OnClientEvent:Connect(function(what, id, a, b)
	if what == "drop" then
		local m = bomb(folder)
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.Anchored = true
			end
		end
		falling[id] = { model = m, from = a, v = b, t = 0 }
		return
	end
	local f = falling[id]
	if f then
		falling[id] = nil
		f.model:Destroy()
	end
	if what == "hit" then
		blast(a, b)
	end
end)

RunService.PreRender:Connect(function(dt)
	for id, f in falling do
		f.t += dt
		local at = Config.At(f.from, f.v, f.t)
		local way = f.v - Vector3.yAxis * Config.Gravity * f.t
		if f.t > Config.Life + 1 or at.Y < -20 then
			falling[id] = nil
			f.model:Destroy()
		elseif way.Magnitude > 1 then
			f.model:PivotTo(CFrame.lookAt(at, at + way))
		end
	end
end)

hangAll()
