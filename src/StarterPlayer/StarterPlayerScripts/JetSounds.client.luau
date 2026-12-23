--!strict
-- Everything one can hear: own engine, other jets, guns, rockets, hits, the missile warning, menu music.
-- Clips and volumes are in Shared.SoundConfig. Blasts are started by TargetFx through SoundKit.Blast.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("SoundConfig"))
local Kit = require(Shared:WaitForChild("SoundKit"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")

local me = Players.LocalPlayer
local jetsFolder = workspace:WaitForChild("Jets")
local parkedFolder = workspace:WaitForChild("ParkedJets")
local botsFolder = workspace:WaitForChild("Bots")
local PHONE = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
local MOST_JETS = if PHONE then Config.OtherJetsPhone else Config.OtherJets
local MY_NAME = "Jet_" .. me.UserId

if not me:GetAttribute("ClientLoaded") then
	me:GetAttributeChangedSignal("ClientLoaded"):Wait()
end

-- ===== menu music =====
local flown = false
local music = Kit.Loop({ Id = Config.Music.Id, Volume = Config.Music.Volume, From = 0, To = 153, Fade = 3 }, Kit.Bus)
local musicLevel = 0

-- the short sounds are downloaded after the menu has appeared, so loading does not get longer
task.spawn(function()
	local list = {}
	local function add(value: any)
		if type(value) ~= "table" then
			return
		end
		if value.Id then
			local p = Instance.new("AudioPlayer")
			p.AssetId = "rbxassetid://" .. value.Id
			table.insert(list, p)
		else
			for _, v in value do
				add(v)
			end
		end
	end
	add(Config)
	pcall(function()
		ContentProvider:PreloadAsync(list)
	end)
end)

-- ===== own jet =====
type Engine = { { loop: Kit.Loop, layer: Config.Layer } }
-- the whole engine goes through one filter: dull at idle, open at full throttle
local tone = Instance.new("AudioFilter")
tone.FilterType = Enum.AudioFilterType.Lowpass12dB
tone.Frequency = 4000
tone.Parent = Kit.Bus
do
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = tone, Kit.Bus
	w.Parent = tone
end
local set = Config.EngineSet
local function makeEngine(index: number): Engine
	local made: Engine = {}
	for _, layer in Config.EngineSets[index].Layers do
		table.insert(made, { loop = Kit.Loop(layer.Clip, tone), layer = layer })
	end
	return made
end
local engine = makeEngine(set)
local wind = Kit.Loop(Config.Wind, Kit.Bus)
local burner = Kit.Loop(Config.Afterburner, Kit.Bus)
local gun = Kit.Loop(Config.Gun, Kit.Bus)
local power, burn, alive, duck = 0, 0, 0, 1
local myPlace = Vector3.zero -- where my jet was last
local burning, shooting = false, false
local lastFrame: CFrame? = nil
local rush = 0 -- how strong the air is
local spin, zeroSince = 0, 0 -- turning of the turbine: 0 = stopped, 1 = runs

local function approach(value: number, goal: number, rate: number, dt: number): number
	return value + (goal - value) * (1 - math.exp(-dt * rate))
end

local function ownJet(dt: number)
	local jet = (jetsFolder:FindFirstChild(MY_NAME) or parkedFolder:FindFirstChild(MY_NAME)) :: Model?
	local on = jet ~= nil and jet:GetAttribute("Sinking") ~= true
	local throttle, wantBurn, air = 0, false, 0
	local frame: CFrame? = nil
	if jet and on then
		flown = true
		if jet.PrimaryPart then
			local now = jet.PrimaryPart.CFrame
			frame = now
			myPlace = now.Position
			if lastFrame then
				local speed = (now.Position - lastFrame.Position).Magnitude / dt
				local turn = now.LookVector:Angle(lastFrame.LookVector) / dt
				if speed < 1500 then
					local s = math.clamp(speed / 350, 0, 1.1)
					air = s ^ 1.5 * (0.6 + 0.7 * math.clamp(turn, 0, 1.2))
				end
			end
		end
		throttle = (jet:GetAttribute("Throttle") or 0) :: number
		wantBurn = jet:GetAttribute("Afterburner") == true and throttle > 0.02
	end
	lastFrame = frame
	rush = approach(rush, air, 3, dt)
	-- the turbine needs time to spin up
	power = approach(power, throttle, 2.2, dt)
	local off = Config.EngineOff
	if throttle > 0.02 then
		zeroSince = os.clock()
	end
	if os.clock() - zeroSince > off.Wait then
		spin = math.max(spin - dt / off.Down, 0)
	else
		spin = math.min(spin + dt / off.Up, 1)
	end
	burn = approach(burn, if wantBurn then 1 else 0, if wantBurn then 6 else 3, dt)
	alive = approach(alive, if on then 1 else 0, if on then 2 else 9, dt)
	local fire = on and me:GetAttribute("Shooting") == true
	duck = approach(duck, if fire or me:GetAttribute("Threat") ~= nil then Config.Duck else 1, 5, dt)
	local loud = alive * duck
	if wantBurn and not burning then
		Kit.Play(Config.Ignite)
	end
	burning = wantBurn
	local run = loud * spin ^ 1.5 * (Config.EngineQuiet + (1 - Config.EngineQuiet) * power)
	local slow = 0.45 + 0.55 * spin -- the tone sinks while the turbine stops
	-- hot gas is never even: the roar swells and drops a little all the time
	local t = os.clock()
	local uneven = 1 + 0.22 * math.noise(t * 1.3, 3.7) + 0.16 * math.noise(t * 5.1, 9.2)
	tone.Frequency = 3500 + 12500 * math.max(power, burn) ^ 1.4
	for _, part in engine do
		local mix, turn = part.layer.Mix, part.layer.Turn
		local v = if power < 0.5 then mix[1] + (mix[2] - mix[1]) * power * 2 else mix[2] + (mix[3] - mix[2]) * (power * 2 - 1)
		part.loop:Set(run * uneven * v * (1 + Config.EngineBurn * burn), (turn[1] + (turn[2] - turn[1]) * power + 0.02 * burn) * slow)
	end
	wind:Set(loud * rush, 0.85 + 0.35 * math.min(rush, 1))
	burner:Set(loud * burn, 0.85 + 0.1 * power)

	gun:Set(if fire then 1 else 0, 1)
	if shooting and not fire then
		Kit.Play(Config.GunTail)
	end
	shooting = fire
end

-- ===== other jets =====
type Heard = {
	model: Model,
	filter: AudioFilter,
	emitter: AudioEmitter,
	roar: Kit.Loop,
	low: Kit.Loop,
	gun: Kit.Loop,
	last: Vector3,
	speed: Vector3,
	level: number,
	firing: boolean,
	passAt: number,
}
local heard: { [Model]: Heard } = {}

local function forget(h: Heard)
	h.roar:Destroy()
	h.low:Destroy()
	h.gun:Destroy()
	h.emitter:Destroy()
	heard[h.model] = nil
end

local function listen(model: Model, body: BasePart)
	local filter, emitter = Kit.Emitter(body, Config.JetNear, Config.JetFar)
	heard[model] = {
		model = model, filter = filter, emitter = emitter,
		roar = Kit.Loop(Config.JetRoar, filter), low = Kit.Loop(Config.JetLow, filter), gun = Kit.Loop(Config.Gun, filter),
		last = body.Position, speed = Vector3.zero, level = 0, firing = false, passAt = 0,
	}
end

local function choose()
	local near = {}
	for _, folder in { jetsFolder, botsFolder, parkedFolder } do
		for _, model in folder:GetChildren() do
			if model:IsA("Model") and model.Name ~= MY_NAME and model.PrimaryPart then
				local dist = Kit.Distance(model.PrimaryPart.Position)
				if dist < (if folder == parkedFolder then 900 else Config.JetFar) then
					table.insert(near, { model = model, dist = dist })
				end
			end
		end
	end
	table.sort(near, function(a, b)
		return a.dist < b.dist
	end)
	local keep = {}
	for i = 1, math.min(#near, MOST_JETS) do
		keep[near[i].model] = true
	end
	for model, h in heard do
		if not keep[model] then
			forget(h)
		end
	end
	for model in keep do
		if not heard[model] then
			listen(model, model.PrimaryPart :: BasePart)
		end
	end
end

local lastEye: Vector3? = nil
local eyeSpeed = Vector3.zero
local function otherJets(dt: number)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	if lastEye and (eye - lastEye).Magnitude < 1500 * dt + 5 then
		eyeSpeed = eyeSpeed:Lerp((eye - lastEye) / dt, 1 - math.exp(-dt * 8))
	else
		eyeSpeed = Vector3.zero
	end
	lastEye = eye
	for _, h in heard do
		local body = h.model.PrimaryPart
		if not body or not h.model:IsDescendantOf(workspace) then
			forget(h)
			continue
		end
		local pos = body.Position
		local step = pos - h.last
		h.last = pos
		if step.Magnitude < 1500 * dt + 5 then
			h.speed = h.speed:Lerp(step / dt, 1 - math.exp(-dt * 8))
		end
		local offset = pos - eye
		local dist = math.max(offset.Magnitude, 1)
		local along = offset / dist
		local parked = h.model.Parent == parkedFolder
		-- Doppler: higher while it comes, lower when it leaves
		local leaving = (h.speed - eyeSpeed):Dot(along)
		local pitch = math.clamp(1500 / math.max(1500 + leaving, 1), 0.62, 1.55)
		-- a jet is louder from behind
		local behind = 0.75 + 0.25 * body.CFrame.LookVector:Dot(along)
		local want = if parked then 0.12 elseif h.model:GetAttribute("Sinking") then 0 else 0.55 + 0.45 * math.clamp(h.speed.Magnitude / 500, 0, 1)
		h.level = approach(h.level, want, 3, dt)
		local v = h.level * behind * Config.JetVolume
		h.filter.Frequency = Kit.Dull(dist)
		h.roar:Set(v, (if parked then 0.7 else 1) * pitch)
		h.low:Set(v, pitch)

		local fire = h.model:GetAttribute("Firing") == true and dist < Config.GunFar
		h.gun:Set(if fire then 1 else 0, 1)
		if h.firing and not fire then
			Kit.PlayAt(Config.GunTail, pos, Config.JetNear, Config.GunFar, 1, 1, 3)
		end
		h.firing = fire

		-- it will pass close by: the recorded fly-by has to be the loudest at that moment
		local rel = h.speed - eyeSpeed
		local now = os.clock()
		if not parked and rel.Magnitude > 220 and now > h.passAt then
			local t = -offset:Dot(rel) / rel:Dot(rel)
			local miss = (offset + rel * t).Magnitude
			local clip = Kit.Any(Config.FlyBy)
			if t > 0.05 and t <= clip.At and miss < Config.FlyByDistance then
				h.passAt = now + 6
				-- start later in the recording if the jet is already close
				Kit.Play({ Id = clip.Id, Volume = clip.Volume, From = clip.At - t, To = 5.5 }, 1 - 0.6 * miss / Config.FlyByDistance)
			end
		end
	end
end

-- ===== rockets =====
local RocketFx = Remotes:WaitForChild("RocketFx") :: RemoteEvent
RocketFx.OnClientEvent:Connect(function(what, _, pos, a)
	if what == "launch" then
		Kit.PlayAt(Kit.Any(Config.Launch), pos, 150, 3500, 1, 0.95 + math.random() * 0.15, 5)
	elseif what == "flares" then
		for i = 0, 3 do
			task.delay(i * 0.14, function()
				Kit.PlayAt(Kit.Any(Config.Flare), pos + a * i * 0.14, 120, 2000, 1, 0.9 + math.random() * 0.3, 4)
			end)
		end
	end
end)

-- the burning motor of the rockets that are in the air (TargetFx makes the parts)
type Motor = { part: BasePart, loop: Kit.Loop, filter: AudioFilter }
local motors: { Motor } = {}
task.spawn(function()
	local folder = workspace:WaitForChild("LocalTargetFx")
	folder.ChildAdded:Connect(function(part)
		if part.Name == "Rocket" and part:IsA("BasePart") and #motors < 6 then
			local filter = Kit.Emitter(part, 60, 1800)
			table.insert(motors, { part = part, loop = Kit.Loop(Config.RocketMotor, filter), filter = filter })
		end
	end)
end)
local function rockets()
	for i = #motors, 1, -1 do
		local m = motors[i]
		if not m.part.Parent or m.part.Transparency == 1 then
			m.loop:Destroy()
			table.remove(motors, i)
		else
			m.filter.Frequency = Kit.Dull(Kit.Distance(m.part.Position))
			m.loop:Set(1, 1)
		end
	end
end

-- ===== crashes and hits =====
workspace.ChildAdded:Connect(function(child)
	if child:IsA("Explosion") then
		if (child.Position - myPlace).Magnitude < 250 then
			Kit.Play(Kit.Any(Config.Blast), 0.8) -- my own jet: the camera leaves the place at once
		else
			Kit.Blast(child.Position, 1.9, "jet")
		end
	end
end)
local Notify = Remotes:WaitForChild("CombatNotify") :: RemoteEvent
Notify.OnClientEvent:Connect(function(kind, amount)
	if kind == "damaged" then
		Kit.Play(Kit.Any(Config.HitMe), if typeof(amount) == "number" and amount > 30 then 1.4 else 0.8, 0.9 + math.random() * 0.25)
	elseif kind == "hitPlayer" or kind == "hit" then
		Kit.Play(Kit.Any(Config.HitEnemy), 1, 0.95 + math.random() * 0.15)
	end
end)

-- ===== a rocket follows me =====
local voice = Instance.new("AudioTextToSpeech")
voice.Text, voice.VoiceId, voice.Volume = Config.Voice.Text, Config.Voice.VoiceId, Config.Voice.Volume
voice.Parent = Kit.Bus
do
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = voice, Kit.Bus
	w.Parent = voice
end
task.spawn(function()
	pcall(voice.LoadAsync, voice)
end)
local nextBeep, nextVoice, quietSince = 0, 0, 0
local function warning()
	local threat = me:GetAttribute("Threat")
	local now = os.clock()
	if typeof(threat) ~= "number" then
		if now - quietSince > 1 then
			nextVoice = 0 -- a new rocket is announced at once
		end
		return
	end
	quietSince = now
	if now >= nextBeep then
		local k = math.clamp(threat / Config.BeepFarAt, 0, 1)
		nextBeep = now + Config.BeepFast + (Config.BeepSlow - Config.BeepFast) * k
		Kit.Play(Config.Beep)
	end
	if now >= nextVoice then
		nextVoice = now + Config.Voice.Every
		voice.TimePosition = 0
		voice:Play()
	end
end

-- ===== comparing engines, only in Studio =====
if RunService:IsStudio() then
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed or input.KeyCode ~= Enum.KeyCode.V then
			return
		end
		set = set % #Config.EngineSets + 1
		for _, part in engine do
			part.loop:Destroy()
		end
		engine = makeEngine(set)
		pcall(function()
			game:GetService("StarterGui"):SetCore("SendNotification", { Title = `Двигатель {set}`, Text = Config.EngineSets[set].Name, Duration = 3 })
		end)
	end)
end

local nextChoice = 0
RunService.Heartbeat:Connect(function(dt)
	if dt <= 0 then
		return
	end
	ownJet(dt)
	if os.clock() > nextChoice then
		nextChoice = os.clock() + 0.4
		choose()
	end
	otherJets(dt)
	rockets()
	warning()
	musicLevel = approach(musicLevel, if flown then 0 else 1, 1.5, dt)
	music:Set(musicLevel, 1)
end)
