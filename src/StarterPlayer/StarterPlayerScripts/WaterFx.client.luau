--!strict
-- A jet that falls into the sea: splash, bubbles, and the look of the world under water.
-- FlightClient (own jet) and JetService (jets of the others) set the attribute Sinking.
local Debris = game:GetService("Debris")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local SEA = -0.4 -- height of the surface
local PHONE = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local RATE = if PHONE then 0.5 else 1
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

local folder = Instance.new("Folder")
folder.Name = "LocalWaterFx"
folder.Parent = workspace

local function seq(...: number): NumberSequence
	local a, keys = { ... }, {}
	for i = 1, #a, 2 do
		table.insert(keys, NumberSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return NumberSequence.new(keys)
end
local function emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = parent
	return e
end

-- ===== splash =====
local WHITE = ColorSequence.new(Color3.fromRGB(236, 246, 248))
local function splash(pos: Vector3, speed: number, along: Vector3)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size = 1, Vector3.new(16, 1, 16)
	p.CFrame = CFrame.new(pos.X, SEA + 0.6, pos.Z)
	p.Parent = folder
	local k = math.clamp(speed / 300, 0.5, 1.5)
	-- the column goes up and a little forward
	emitter(p, {
		Texture = SMOKE, Color = WHITE, Size = seq(0, 7 * k, 0.3, 17 * k, 1, 26 * k), Transparency = seq(0, 0.1, 0.5, 0.45, 1, 1), Lifetime = NumberRange.new(1.3, 2.3), Speed = NumberRange.new(45 * k, 115 * k),
		SpreadAngle = Vector2.new(17, 17), Acceleration = Vector3.new(0, -75, 0) + along * 14, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), LightInfluence = 0.8,
	}):Emit(math.ceil(34 * RATE))
	-- heavy drops
	emitter(p, {
		Texture = SPARK, Color = WHITE, Size = seq(0, 2.4, 1, 0.8), Transparency = seq(0, 0.1, 1, 0.6), Lifetime = NumberRange.new(1.2, 2.4), Speed = NumberRange.new(70 * k, 170 * k), SpreadAngle = Vector2.new(38, 38),
		Acceleration = Vector3.new(0, -130, 0), LightInfluence = 0.6,
	}):Emit(math.ceil(60 * RATE))
	-- foam that stays on the water
	emitter(p, {
		Texture = SMOKE, Color = WHITE, Size = seq(0, 10 * k, 1, 34 * k), Transparency = seq(0, 0.25, 0.5, 0.55, 1, 1), Lifetime = NumberRange.new(2.6, 4.2), Speed = NumberRange.new(14 * k, 34 * k), SpreadAngle = Vector2.new(88, 88),
		Drag = 1.6, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-12, 12), LightInfluence = 0.9,
	}):Emit(math.ceil(26 * RATE))
	local s = Instance.new("Sound")
	s.SoundId = "rbxasset://sounds/impact_water.mp3"
	s.Volume, s.PlaybackSpeed, s.RollOffMinDistance, s.RollOffMaxDistance = 2.5, 0.55, 80, 1800
	s.Parent = p
	s:Play()
	Debris:AddItem(p, 6)
end

local function bubbles(body: BasePart)
	local at = Instance.new("Attachment")
	at.Parent = body
	local e = emitter(at, {
		Texture = SMOKE, Color = ColorSequence.new(Color3.fromRGB(225, 248, 250)), Size = seq(0, 0.5, 0.4, 1.3, 1, 2), Transparency = seq(0, 0, 0.8, 0.2, 1, 1), Lifetime = NumberRange.new(1, 2.2), Speed = NumberRange.new(6, 18),
		SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 26, 0), Drag = 1, Rate = 90 * RATE, LightInfluence = 0.5, Enabled = true,
	})
	local foam = emitter(at, {
		Texture = SMOKE, Color = ColorSequence.new(Color3.fromRGB(190, 232, 238)), Size = seq(0, 5, 1, 15), Transparency = seq(0, 0.55, 1, 1), Lifetime = NumberRange.new(0.8, 1.6), Speed = NumberRange.new(2, 10), SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, 12, 0), Rate = 26 * RATE, Rotation = NumberRange.new(0, 360), Enabled = true,
	})
	task.delay(0.9, function()
		foam.Enabled = false
		e.Rate *= 0.45
	end)
end

local function watch(inst: Instance)
	if not inst:IsA("Model") or inst:GetAttribute("WaterWatched") then
		return
	end
	inst:SetAttribute("WaterWatched", true)
	inst:GetAttributeChangedSignal("Sinking"):Connect(function()
		local body = inst.PrimaryPart
		if inst:GetAttribute("Sinking") and body and not inst:GetAttribute("Splashed") then
			inst:SetAttribute("Splashed", true)
			local v = body.AssemblyLinearVelocity
			local flat = Vector3.new(v.X, 0, v.Z)
			splash(body.Position, v.Magnitude, if flat.Magnitude > 1 then flat.Unit else Vector3.zero)
			bubbles(body)
			local hud = game:GetService("Players").LocalPlayer.PlayerGui:FindFirstChild("CombatHUD")
			if hud and inst.Name == "Jet_" .. game:GetService("Players").LocalPlayer.UserId then
				hud.Enabled = false -- nothing to read under water; CombatClient shows it again with a new jet
			end
		end
	end)
end
for _, name in { "Jets", "ParkedJets" } do
	local f = workspace:WaitForChild(name)
	f.ChildAdded:Connect(watch)
	for _, j in f:GetChildren() do
		watch(j)
	end
end

-- ===== under water =====
local tint = Instance.new("ColorCorrectionEffect")
tint.Name, tint.Enabled = "Underwater", false
tint.TintColor, tint.Brightness, tint.Contrast, tint.Saturation = Color3.fromRGB(140, 216, 226), -0.04, 0.05, 0.05
tint.Parent = Lighting
local blur = Instance.new("BlurEffect")
blur.Name, blur.Enabled, blur.Size = "UnderwaterBlur", false, 5
blur.Parent = Lighting

-- murky water around the camera: flat walls without light, so no edges are seen
local FAR = 190
local walls: { { part: BasePart, offset: Vector3 } } = {}
local function wall(size: Vector3, offset: Vector3, color: Color3)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material, p.Color, p.Size = Enum.Material.Neon, color, size
	table.insert(walls, { part = p, offset = offset })
end
local DEEP = Color3.fromRGB(16, 104, 122)
wall(Vector3.new(2, 420, FAR * 2), Vector3.new(FAR, -212, 0), DEEP)
wall(Vector3.new(2, 420, FAR * 2), Vector3.new(-FAR, -212, 0), DEEP)
wall(Vector3.new(FAR * 2, 420, 2), Vector3.new(0, -212, FAR), DEEP)
wall(Vector3.new(FAR * 2, 420, 2), Vector3.new(0, -212, -FAR), DEEP)
wall(Vector3.new(FAR * 2, 2, FAR * 2), Vector3.new(0, -170, 0), DEEP)
wall(Vector3.new(FAR * 2, 1, FAR * 2), Vector3.new(0, 0, 0), Color3.fromRGB(96, 196, 204)) -- light of the surface

local under = false
RunService:BindToRenderStep("WaterLook", Enum.RenderPriority.Camera.Value + 10, function()
	local camera = workspace.CurrentCamera
	local eye = camera.CFrame.Position
	local now = eye.Y < SEA - 1.2 and eye.Y > -400
	if now ~= under then
		under = now
		tint.Enabled, blur.Enabled = now, now
		for _, w in walls do
			w.part.Parent = if now then folder else nil
		end
	end
	if now then
		for i, w in walls do
			local y = if i == 6 then SEA - 2.2 elseif i == 5 then math.min(eye.Y, 0) - 170 else w.offset.Y
			w.part.CFrame = CFrame.new(eye.X + w.offset.X, y, eye.Z + w.offset.Z)
		end
	end
end)
