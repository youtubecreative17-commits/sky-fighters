--!strict
-- Everything one can see of rockets and objectives: trails, blasts, fire, smoke, steam.
-- Purely visual, runs on every client.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("TargetConfig"))
local SoundKit = require(ReplicatedStorage.Shared:WaitForChild("SoundKit"))
local RocketFx = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("RocketFx") :: RemoteEvent

-- ruins of an objective that is under fire are downloaded before they appear (TargetService)
ReplicatedStorage:WaitForChild("TargetWarm").ChildAdded:Connect(function(looks)
	pcall(function()
		ContentProvider:PreloadAsync({ looks })
	end)
end)

local PHONE = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local RATE = if PHONE then 0.5 else 1
local FX_RANGE = if PHONE then 3500 else 6000 -- fires and smoke farther away are switched off

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local FIRE = "rbxasset://textures/particles/fire_main.dds"
local BOOM = "rbxasset://textures/particles/explosion01_implosion_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

local folder = Instance.new("Folder")
folder.Name = "LocalTargetFx"
folder.Parent = workspace
-- one anchored part carries attachments of all effects
local anchor = Instance.new("Part")
anchor.Name = "Anchor"
anchor.Anchored, anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = true, false, false, false
anchor.Transparency, anchor.Size = 1, Vector3.one
anchor.CFrame = CFrame.new(0, 0, 0)
anchor.Parent = folder

local function seq(...: number): NumberSequence
	local a = { ... }
	local keys = {}
	for i = 1, #a, 2 do
		table.insert(keys, NumberSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return NumberSequence.new(keys)
end
local function tint(...: any): ColorSequence
	local a = { ... }
	local keys = {}
	for i = 1, #a, 2 do
		table.insert(keys, ColorSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return ColorSequence.new(keys)
end
local C = Color3.fromRGB

local function spot(pos: Vector3): Attachment
	local at = Instance.new("Attachment")
	at.Position = pos -- the anchor stands in the origin
	at.Parent = anchor
	return at
end

local function emitter(at: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 1
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = at
	return e
end

-- ===== blast =====
local function blast(pos: Vector3, size: number, kind: string)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	SoundKit.Blast(pos, size, kind)
	local dist = (camera.CFrame.Position - pos).Magnitude
	if dist > 7000 then
		return
	end
	local at = spot(pos)
	local k = size * 10
	local n = if dist > 2500 then 0.5 else 1
	if kind == "water" then
		emitter(at, {
			Texture = SMOKE, Color = ColorSequence.new(C(225, 240, 245)), Size = seq(0, k * 0.5, 1, k * 1.6), Transparency = seq(0, 0.2, 1, 1),
			Lifetime = NumberRange.new(0.8, 1.5), Speed = NumberRange.new(k * 2, k * 4), SpreadAngle = Vector2.new(22, 22), Acceleration = Vector3.new(0, -60, 0), Rotation = NumberRange.new(0, 360),
		}):Emit(math.ceil(18 * n * RATE))
		Debris:AddItem(at, 2)
		return
	end
	emitter(at, {
		Texture = BOOM, Color = tint(0, C(255, 244, 200), 0.3, C(255, 170, 60), 1, C(120, 40, 15)), Size = seq(0, k * 0.5, 0.25, k * 1.5, 1, k * 1.9), Transparency = seq(0, 0, 0.5, 0.25, 1, 1),
		Lifetime = NumberRange.new(0.45, 0.9), Speed = NumberRange.new(k * 0.4, k * 1.5), SpreadAngle = Vector2.new(180, 180), Drag = 3, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60),
		LightEmission = 0.85, LightInfluence = 0, Brightness = 3, ZOffset = 2,
	}):Emit(math.ceil(16 * n))
	emitter(at, {
		Texture = SMOKE, Color = tint(0, C(70, 60, 52), 1, C(38, 37, 36)), Size = seq(0, k * 0.8, 1, k * 3.2), Transparency = seq(0, 0.25, 0.4, 0.45, 1, 1),
		Lifetime = NumberRange.new(2, 4), Speed = NumberRange.new(k * 0.3, k * 1.3), SpreadAngle = Vector2.new(180, 180), Drag = 1.6, Acceleration = Vector3.new(4, 9, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-25, 25),
	}):Emit(math.ceil(16 * n * RATE))
	emitter(at, {
		Texture = SPARK, Color = ColorSequence.new(C(255, 200, 110)), Size = seq(0, k * 0.16, 1, 0), Lifetime = NumberRange.new(0.6, 1.5), Speed = NumberRange.new(k * 3, k * 9), SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, -90, 0), LightEmission = 1, LightInfluence = 0, Brightness = 4,
	}):Emit(math.ceil(22 * n * RATE))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness = C(255, 180, 90), 60, 8
	light.Parent = at
	task.delay(0.22, light.Destroy, light)
	Debris:AddItem(at, 4.5)
end

-- flying pieces of a destroyed building
local function debris(pos: Vector3, size: number, count: number)
	for _ = 1, count do
		local p = Instance.new("Part")
		p.Size = Vector3.new(math.random(2, 6), math.random(1, 3), math.random(3, 9)) * size
		p.Color = if math.random() < 0.5 then C(58, 54, 50) else C(120, 118, 112)
		p.Material = Enum.Material.Concrete
		p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
		p.CFrame = CFrame.new(pos) * CFrame.Angles(math.random() * 6, math.random() * 6, 0)
		p.Parent = folder
		p.AssemblyLinearVelocity = Vector3.new(math.random(-90, 90), math.random(90, 230), math.random(-90, 90))
		p.AssemblyAngularVelocity = Vector3.new(math.random(-6, 6), math.random(-6, 6), math.random(-6, 6))
		Debris:AddItem(p, 3)
	end
end

-- ===== rockets =====
type Shown = { part: BasePart, pos: Vector3, dir: Vector3, speed: number, left: number, prey: number? } -- prey: user id of the jet it follows
local flying: { [number]: Shown } = {}

local function rocketPart(pos: Vector3, dir: Vector3): BasePart
	local p = Instance.new("Part")
	p.Name = "Rocket"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Size, p.Color, p.Material = Vector3.new(1.1, 1.1, 8), C(225, 225, 222), Enum.Material.SmoothPlastic
	p.CFrame = CFrame.lookAt(pos, pos + dir)
	local tail = Instance.new("Attachment")
	tail.Position = Vector3.new(0, 0, 4)
	tail.Parent = p
	emitter(tail, {
		Texture = SMOKE, Color = ColorSequence.new(C(235, 235, 235)), Size = seq(0, 2, 1, 9), Transparency = seq(0, 0.25, 1, 1), Lifetime = NumberRange.new(0.9, 1.5), Speed = NumberRange.new(0, 4),
		SpreadAngle = Vector2.new(180, 180), Rotation = NumberRange.new(0, 360), Rate = 90 * RATE, Enabled = true,
	})
	emitter(tail, {
		Texture = FIRE, Color = ColorSequence.new(C(255, 190, 90)), Size = seq(0, 3.4, 1, 0.6), Transparency = seq(0, 0, 1, 1), Lifetime = NumberRange.new(0.06, 0.12), Speed = NumberRange.new(10, 20),
		EmissionDirection = Enum.NormalId.Back, LightEmission = 1, LightInfluence = 0, Brightness = 4, Rate = 60 * RATE, Enabled = true,
	})
	p.Parent = folder
	return p
end

local function finish(s: Shown)
	s.part.Transparency = 1
	for _, d in s.part:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			d.Enabled = false
		end
	end
	Debris:AddItem(s.part, 1.6) -- the trail melts away
end

-- burning flares fall behind a jet
local function flares(pos: Vector3, velocity: Vector3)
	for i = 1, 8 do
		task.delay((i - 1) * 0.07, function()
			local p = Instance.new("Part")
			p.Shape, p.Size = Enum.PartType.Ball, Vector3.new(1.6, 1.6, 1.6)
			p.Color, p.Material = C(255, 225, 150), Enum.Material.Neon
			p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
			p.Position = pos + velocity * (i - 1) * 0.07 + Vector3.new(0, -5, 0)
			local at = Instance.new("Attachment")
			at.Parent = p
			emitter(at, {
				Texture = FIRE, Color = ColorSequence.new(C(255, 220, 140)), Size = seq(0, 6, 1, 1), Transparency = seq(0, 0, 1, 1), Lifetime = NumberRange.new(0.15, 0.3), Speed = NumberRange.new(0, 6),
				SpreadAngle = Vector2.new(180, 180), LightEmission = 1, LightInfluence = 0, Brightness = 5, Rate = 50 * RATE, Enabled = true,
			})
			emitter(at, {
				Texture = SMOKE, Color = ColorSequence.new(C(240, 240, 240)), Size = seq(0, 2, 1, 9), Transparency = seq(0, 0.35, 1, 1), Lifetime = NumberRange.new(0.8, 1.4), Speed = NumberRange.new(0, 3),
				SpreadAngle = Vector2.new(180, 180), Rate = 30 * RATE, Enabled = true,
			})
			p.Parent = folder
			local side = if i % 2 == 0 then 1 else -1
			local right = velocity:Cross(Vector3.yAxis)
			right = if right.Magnitude > 1 then right.Unit else Vector3.xAxis
			p.AssemblyLinearVelocity = velocity * 0.45 + right * side * math.random(50, 110) + Vector3.new(0, -math.random(20, 60), 0)
			Debris:AddItem(p, 2.4)
		end)
	end
end

local me = game:GetService("Players").LocalPlayer
local jets = workspace:WaitForChild("Jets")

RocketFx.OnClientEvent:Connect(function(what, id, pos, a, speed, prey)
	if what == "steer" or what == "lost" then
		local s = flying[id]
		if s then
			-- a soft correction, the rocket must not jump
			s.pos = s.pos:Lerp(pos, 0.5)
			s.dir, s.speed = a, speed
			if what == "lost" then
				s.prey = nil
			end
		end
		return
	elseif what == "flares" then
		flares(pos, a)
		return
	end
	if what == "launch" then
		flying[id] = { part = rocketPart(pos, a), pos = pos, dir = a, speed = speed, left = Config.Life + 3, prey = prey }
	elseif what == "hit" then
		local s = flying[id]
		if s then
			flying[id] = nil
			finish(s)
		end
		if a ~= "air" then
			blast(pos, if a == "target" then 1.7 else 1.2, a)
		end
	end
end)

-- ===== fire, smoke and steam of the objectives =====
type Burning = { target: Model, list: { Attachment }, on: boolean, center: Vector3 }
local burning: { [Model]: Burning } = {}

local function flame(list: { Attachment }, pos: Vector3, size: number, tall: boolean)
	local at = spot(pos)
	local k = size * 10
	emitter(at, {
		Texture = FIRE, Color = tint(0, C(255, 215, 120), 0.5, C(255, 130, 40), 1, C(150, 40, 15)), Size = seq(0, k * 0.5, 0.4, k * 0.95, 1, k * 0.2), Transparency = seq(0, 0.4, 0.2, 0.1, 1, 1),
		Lifetime = NumberRange.new(0.8, 1.5), Speed = NumberRange.new(k * 0.8, k * 1.6), SpreadAngle = Vector2.new(16, 16), Rotation = NumberRange.new(-30, 30), RotSpeed = NumberRange.new(-40, 40),
		LightEmission = 0.8, LightInfluence = 0, Brightness = 2.5, Rate = 14 * RATE, Enabled = true,
	})
	emitter(at, {
		Texture = SMOKE, Color = tint(0, C(52, 46, 42), 1, C(84, 82, 80)), Size = seq(0, k * 0.8, 1, k * (if tall then 6 else 4)), Transparency = seq(0, 0.7, 0.12, 0.35, 0.6, 0.6, 1, 1),
		Lifetime = NumberRange.new(if tall then 8 else 5, if tall then 12 else 7), Speed = NumberRange.new(16, 26), SpreadAngle = Vector2.new(9, 9), Acceleration = Vector3.new(4, 2, 1.5), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-14, 14),
		Rate = (if tall then 3.2 else 3.6) * RATE, Enabled = true, ZOffset = -2,
	})
	table.insert(list, at)
end
local function steam(list: { Attachment }, pos: Vector3, size: number)
	local at = spot(pos)
	local k = size * 10
	emitter(at, {
		Texture = SMOKE, Color = ColorSequence.new(C(245, 247, 250)), Size = seq(0, k * 1.3, 1, k * 4), Transparency = seq(0, 1, 0.12, 0.55, 0.6, 0.78, 1, 1),
		Lifetime = NumberRange.new(7, 11), Speed = NumberRange.new(10, 17), SpreadAngle = Vector2.new(8, 8), Acceleration = Vector3.new(3, 0.5, 1), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-10, 10),
		Rate = 1.8 * RATE, Enabled = true,
	})
	table.insert(list, at)
end

local function refresh(target: Model)
	local old = burning[target]
	if old then
		for _, at in old.list do
			for _, e in at:GetChildren() do
				if e:IsA("ParticleEmitter") then
					e.Enabled = false
				end
			end
			Debris:AddItem(at, 8)
		end
		burning[target] = nil
	end
	local points = (Config.Points :: any)[target.Name]
	if not points or not target:IsDescendantOf(workspace) then
		return
	end
	local pivot = target:GetPivot()
	local condition = target:GetAttribute("Condition")
	local list: { Attachment } = {}
	if condition == "Intact" or condition == "Damaged" then
		for _, p in points.Steam do
			steam(list, Config.World(pivot, p), p[4])
		end
	end
	if condition == "Damaged" or condition == "Destroyed" then
		for _, p in points[condition] do
			flame(list, Config.World(pivot, p), p[4], condition == "Destroyed")
		end
	end
	burning[target] = { target = target, list = list, on = true, center = pivot.Position }
end

-- the light far copy of an objective (World.FarView) must not stand inside ruins
local function farCopy(target: Model, eye: Vector3)
	local view = workspace:FindFirstChild("World") and workspace.World:FindFirstChild("FarView")
	local part = view and view:FindFirstChild("T_" .. target.Name)
	if part and part:IsA("BasePart") then
		local condition = target:GetAttribute("Condition")
		local show = condition == "Intact" or (condition == "Damaged" and (target:GetPivot().Position - eye).Magnitude > 1800)
		part.Transparency = if show then 0 else 1
	end
end

local function explode(target: Model)
	local points = (Config.Points :: any)[target.Name]
	if not points then
		return
	end
	local pivot = target:GetPivot()
	for i, p in points.Blast do
		task.delay((i - 1) * 0.16 + math.random() * 0.08, function()
			local pos = Config.World(pivot, p)
			blast(pos, p[4] * 1.8, "target")
			if i % 2 == 1 and (workspace.CurrentCamera.CFrame.Position - pos).Magnitude < 2500 then
				debris(pos, p[4], if PHONE then 2 else 5)
			end
		end)
	end
end

local watched: { [Model]: RBXScriptConnection } = {}
local function watch(inst: Instance)
	if not inst:IsA("Model") or watched[inst] then
		return
	end
	watched[inst] = inst:GetAttributeChangedSignal("Condition"):Connect(function()
		if inst:GetAttribute("Condition") == "Destroyed" then
			explode(inst)
			task.delay(Config.SwapDelay + 0.3, refresh, inst)
		else
			refresh(inst)
		end
	end)
	refresh(inst)
end
CollectionService:GetInstanceAddedSignal("CoinTarget"):Connect(watch)
CollectionService:GetInstanceRemovedSignal("CoinTarget"):Connect(function(inst)
	local model = inst :: Model
	if watched[model] then
		watched[model]:Disconnect()
		watched[model] = nil
	end
	local b = burning[model]
	if b then
		burning[model] = nil
		for _, at in b.list do
			at:Destroy()
		end
	end
end)
for _, t in CollectionService:GetTagged("CoinTarget") do
	watch(t)
end

local nextCheck = 0
local shownThreat: number? = nil
RunService.Heartbeat:Connect(function(dt)
	local threat = math.huge -- the closest rocket that follows me
	for id, s in flying do
		local jet = s.prey and jets:FindFirstChild("Jet_" .. s.prey) :: Model?
		local body = jet and jet.PrimaryPart
		if body then
			s.pos, s.dir, s.speed = Config.Home(s.pos, s.dir, s.speed, body.Position, body.AssemblyLinearVelocity, dt)
			if s.prey == me.UserId then
				threat = math.min(threat, (body.Position - s.pos).Magnitude)
			end
		else
			s.pos, s.dir, s.speed = Config.Step(s.pos, s.dir, s.speed, dt)
		end
		s.part.CFrame = CFrame.lookAt(s.pos, s.pos + s.dir)
		s.left -= dt
		if s.left <= 0 then
			flying[id] = nil
			finish(s)
		end
	end
	-- the warning on the screen is drawn by CombatClient
	local shown = if threat < math.huge then math.ceil(threat / 20) * 20 else nil
	if shown ~= shownThreat then
		shownThreat = shown
		me:SetAttribute("Threat", shown)
	end
	nextCheck -= dt
	if nextCheck <= 0 and workspace.CurrentCamera then
		nextCheck = 0.5
		local eye = workspace.CurrentCamera.CFrame.Position
		for _, b in burning do
			farCopy(b.target, eye)
			local on = (b.center - eye).Magnitude < FX_RANGE
			if on ~= b.on then
				b.on = on
				for _, at in b.list do
					for _, e in at:GetChildren() do
						if e:IsA("ParticleEmitter") then
							e.Enabled = on
						end
					end
				end
			end
		end
	end
end)
