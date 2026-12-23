--!strict
-- Client only: plays the clips of SoundConfig. 2D sounds go through one limiter,
-- 3D ones through emitters that the camera hears (SoundService.DefaultListenerLocation).
local Debris = game:GetService("Debris")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local Config = require(script.Parent:WaitForChild("SoundConfig"))
type Clip = Config.Clip

local SoundKit = {}

local folder = Instance.new("Folder")
folder.Name = "GameSounds"
folder.Parent = SoundService

local function wire(from: Instance, to: Instance)
	local w = Instance.new("Wire")
	w.SourceInstance, w.TargetInstance = from, to
	w.Parent = from -- goes away together with the sound
end

local out = Instance.new("AudioDeviceOutput")
out.Parent = folder
local limiter = Instance.new("AudioLimiter")
limiter.Parent = folder
wire(limiter, out)
SoundKit.Bus = limiter

-- one anchored part carries the places of the 3D sounds
local anchor = Instance.new("Part")
anchor.Name = "SoundAnchor"
anchor.Anchored, anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = true, false, false, false
anchor.Transparency, anchor.Size = 1, Vector3.one
anchor.CFrame = CFrame.identity
anchor.Parent = workspace

local function player(clip: Clip, parent: Instance): AudioPlayer
	local p = Instance.new("AudioPlayer")
	p.AssetId = "rbxassetid://" .. clip.Id
	p.Volume = clip.Volume * Config.Master
	p.PlaybackSpeed = clip.Pitch or 1
	if clip.From and clip.To then
		p.PlaybackRegion = NumberRange.new(clip.From, clip.To)
	end
	p.Parent = parent
	return p
end

function SoundKit.Distance(pos: Vector3): number
	local camera = workspace.CurrentCamera
	return if camera then (camera.CFrame.Position - pos).Magnitude else math.huge
end

-- air swallows the high tones: a far sound is dull
function SoundKit.Dull(dist: number): number
	return math.clamp(20000 * math.exp(-dist / 850), 320, 20000)
end

-- quieter with the distance, silent at far
local function curve(near: number, far: number): { [number]: number }
	local points = { [0] = 1, [near] = 1 }
	for i = 1, 24 do
		local d = near + (far - near) * (i / 24) ^ 2
		points[d] = near / d * (1 - (i / 24) ^ 4)
	end
	return points
end

-- an emitter with a filter in front of it; connect players to the filter
function SoundKit.Emitter(parent: Instance, near: number, far: number): (AudioFilter, AudioEmitter)
	local emitter = Instance.new("AudioEmitter")
	emitter:SetDistanceAttenuation(curve(near, far))
	emitter.Parent = parent
	local filter = Instance.new("AudioFilter")
	filter.FilterType = Enum.AudioFilterType.Lowpass12dB
	filter.Frequency = 20000
	filter.Parent = emitter
	wire(filter, emitter)
	return filter, emitter
end

local function start(p: AudioPlayer, volume: number, pitch: number)
	p.Volume *= volume
	p.PlaybackSpeed *= pitch
	p:Play()
end

-- ===== own engine steps back =====
-- a running engine covers everything else, so important sounds push it down for a moment
local hushTo, hushUntil = 1, 0
function SoundKit.Hush(hush: { number }?)
	if not hush then
		return
	end
	local now = os.clock()
	hushTo = if now < hushUntil then math.min(hushTo, hush[1]) else hush[1]
	hushUntil = math.max(hushUntil, now + hush[2])
end
function SoundKit.EngineLevel(): number
	return if os.clock() < hushUntil then hushTo else 1
end

-- the same for blasts and shots around: the radio has to be understood
local worldTo, worldUntil = 1, 0
local around: { [AudioPlayer]: number } = {}
local function fadeWorld(level: number, seconds: number)
	for p, volume in around do
		TweenService:Create(p, TweenInfo.new(seconds), { Volume = volume * level }):Play()
	end
end
function SoundKit.HushWorld(hush: { number })
	worldTo, worldUntil = hush[1], os.clock() + hush[2]
	fadeWorld(worldTo, 0.15)
	task.delay(hush[2] + 0.02, function()
		if os.clock() >= worldUntil then
			fadeWorld(1, 0.8)
		end
	end)
end

-- ===== single sounds =====
function SoundKit.Play(clip: Clip, volume: number?, pitch: number?)
	local p = player(clip, folder)
	wire(p, limiter)
	start(p, volume or 1, pitch or 1)
	SoundKit.Hush(clip.Hush)
	Debris:AddItem(p, 12)
end

local live = 0
local MOST = 14 -- the same moment can bring dozens of blasts

function SoundKit.PlayAt(clip: Clip, pos: Vector3, near: number, far: number, volume: number?, pitch: number?, keep: number?)
	local dist = SoundKit.Distance(pos)
	if dist > far or live >= MOST then
		return
	end
	live += 1
	task.delay(dist / Config.SpeedOfSound, function()
		local at = Instance.new("Attachment")
		at.Position = pos
		at.Parent = anchor
		local filter = SoundKit.Emitter(at, near, far)
		filter.Frequency = SoundKit.Dull(dist)
		local p = player(clip, at)
		wire(p, filter)
		start(p, volume or 1, pitch or 1)
		around[p] = p.Volume
		if os.clock() < worldUntil then
			p.Volume *= worldTo
		end
		task.wait(keep or 9)
		around[p] = nil
		at:Destroy()
		live -= 1
	end)
end

function SoundKit.Any<T>(list: { T }): T
	return list[math.random(#list)]
end

local lastBlast = 0
function SoundKit.Blast(pos: Vector3, size: number, kind: string)
	local dist = SoundKit.Distance(pos)
	if kind == "water" then
		return
	end
	-- a big objective blows up in many places: every blast is not needed
	local now = os.clock()
	if now - lastBlast < 0.09 then
		return
	end
	lastBlast = now
	local loud = math.clamp(size / 1.7, 0.6, 1.3)
	local list = if dist > Config.FarBlast then Config.BlastFar else Config.Blast
	SoundKit.PlayAt(SoundKit.Any(list), pos, Config.BlastNear * loud, Config.BlastRange, loud, 0.88 + math.random() * 0.24)
end

-- ===== loops =====
export type Loop = {
	Set: (self: Loop, volume: number, pitch: number) -> (),
	Destroy: (self: Loop) -> (),
}

-- With Fade two copies take turns and cross over, so a piece of any recording can be a loop.
-- Set must be called every frame while the loop is heard.
function SoundKit.Loop(clip: Clip, target: Instance): Loop
	local fade = clip.Fade
	local grain = clip.Grain
	local ends = { clip.To or 0, clip.To or 0 }
	local players: { AudioPlayer } = {}
	for i = 1, if fade then 2 else 1 do
		local p = player(clip, folder)
		p.Volume = 0
		wire(p, target)
		if not fade then
			p.Looping = true
			if clip.From and clip.To then
				p.LoopRegion = NumberRange.new(clip.From, clip.To)
			end
		end
		players[i] = p
	end
	local current, playing = 1, false
	local function begin(i: number)
		players[i]:Play()
		if grain then
			local from = clip.From or 0
			local at = from + math.random() * math.max((clip.To :: number) - from - grain, 0)
			players[i].TimePosition = at
			ends[i] = at + grain
		end
	end
	local loop = {}
	function loop.Set(_: Loop, volume: number, pitch: number)
		local v = volume * clip.Volume * Config.Master
		local speed = math.clamp(pitch * (clip.Pitch or 1), 0.1, 4)
		if v < 0.002 then
			if playing then
				playing = false
				for _, p in players do
					p:Stop()
					p.Volume = 0
				end
			end
			return
		end
		if not playing then
			playing = true
			begin(current)
		end
		for _, p in players do
			p.PlaybackSpeed = speed
		end
		if not fade then
			players[1].Volume = v
			return
		end
		local a, b = players[current], players[3 - current]
		if not a.IsPlaying and a.IsReady then
			begin(current) -- a long hitch: the copy ran out
		end
		local left = ends[current] - a.TimePosition
		if left > fade then
			a.Volume, b.Volume = v, 0
			return
		end
		if not b.IsPlaying then
			begin(3 - current)
		end
		local k = math.clamp(1 - left / fade, 0, 1)
		a.Volume, b.Volume = v * math.cos(k * math.pi / 2), v * math.sin(k * math.pi / 2)
		if k > 0.97 then
			a:Stop()
			b.Volume = v
			current = 3 - current
		end
	end
	function loop.Destroy(_: Loop)
		for _, p in players do
			p:Destroy()
		end
	end
	return loop :: any
end

return SoundKit
