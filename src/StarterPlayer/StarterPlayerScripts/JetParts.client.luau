--!strict
-- Moving parts of the planes (attribute "Plane" on the jet): the control surfaces follow the turning
-- of the jet, the landing gear folds, the nozzles get narrower, fans and the gun turn, a fired rocket or
-- a dropped bomb is gone, swing wings turn back at speed, the doors of the weapon bays open for a launch.
-- A piece moves around the axes of its Motor6D "Hinge": X = up and down, Z = along the jet (doors of the
-- bays). The flap of a swing wing hangs on the wing, so it goes along.
-- Every client moves the parts for itself, nothing is sent.
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Planes = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("PlaneConfig"))
local player = Players.LocalPlayer
local mine = "Jet_" .. player.UserId

local SEEN = 900 -- studs; the surfaces of a jet farther than this do not move
local GEAR_TIME = 1.3 -- seconds
local SWEEP_TIME = 3 -- seconds for the whole way of the swing wings
local rad = math.rad
-- What is special about a plane. Pieces that it does not have are left out by themselves.
type Kind = {
	Legs: { [string]: number }, -- the folded legs: minus = the leg goes back, plus = forward
	Elevators: boolean?, -- Stab* are only the back edge of the tail: they do not help to roll
	Smoke: boolean?, -- no afterburner: at full power light smoke instead of the flame
	Sweep: number?, -- WingL/WingR turn back by this much at full speed; the tail alone rolls such a jet
	Fins: number?, -- the whole fins turn, by this much of what a rudder does
	Bays: { [string]: { string } }?, -- rocket or bomb inside the jet -> the doors that open for it
}
local KINDS: { [string]: Kind } = {
	F16 = { Legs = { GearNose = -rad(96), GearMainL = rad(88), GearMainR = rad(88) } },
	F18 = { Legs = { GearNose = -rad(96), GearMainL = -rad(88), GearMainR = -rad(88) } },
	-- its main wheels have no attribute Wheels: half of them stays outside in flight, as on the real jet
	A10 = { Legs = { GearNose = rad(96), GearMainL = rad(98), GearMainR = rad(98) }, Elevators = true, Smoke = true },
	F14 = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = rad(92) }, Sweep = rad(48) },
	-- 11 rockets, but only 4 have a place in the bays: the free place is filled again behind closed doors
	SU57 = {
		Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = rad(92) },
		Fins = 0.45,
		Bays = {
			Rocket1 = { "Bay1L", "Bay1R" }, Rocket2 = { "Bay1L", "Bay1R" }, Rocket3 = { "BaySideL" }, Rocket4 = { "BaySideR" },
			Bomb1 = { "Bay2L", "Bay2R" }, Bomb2 = { "Bay2L", "Bay2R" },
		},
	},
}
-- how far each door of a bay opens, around the axis along the jet
local DOORS: { [string]: number } = { Bay1L = -rad(92), Bay1R = rad(92), Bay2L = -rad(92), Bay2R = rad(92), BaySideL = -rad(105), BaySideR = rad(105) }
local DOOR_OPEN, DOOR_HOLD, DOOR_CLOSE = 0.16, 0.8, 0.55 -- seconds
local SPREAD, SWEPT = 240, 440 -- studs/s: slower = the wings are spread, faster = fully back (489 = afterburner in level flight)
local SPIN = 350 -- studs; fans and guns farther than this do not turn

type State = {
	jet: Model, root: BasePart, owner: Player?, own: boolean,
	hinges: { [string]: Motor6D }, now: { [string]: number },
	kind: Kind, wheels: { BasePart }, load: { [string]: { BasePart } }, left: { [string]: number }, -- load: Rockets, Bombs
	nozzles: { [BasePart]: Vector3 }, narrow: number, -- the whole size of each nozzle
	spinning: { [string]: number }, gun: number, smoke: { ParticleEmitter }, -- spinning: the angle of Fan* and Gun; gun: how fast it turns, 0..1
	doors: { [string]: number }, wide: { [string]: number }, inside: BasePart?, -- doors: seconds each stays open; wide: 0..1; inside: the piece "Bays"
	pitch: number, roll: number, yaw: number, gear: number, shown: boolean?, sweep: number?, -- sweep: 0 = spread, 1 = back
}
local states: { [Model]: State } = {}

local function smoke(root: BasePart, at: Vector3): ParticleEmitter
	local a, fx = Instance.new("Attachment"), Instance.new("ParticleEmitter")
	a.Name, a.Position = "PowerSmoke", at
	fx.Texture = "rbxasset://textures/particles/smoke_main.dds"
	fx.Color, fx.LightInfluence = ColorSequence.new(Color3.fromRGB(96, 94, 90)), 1
	fx.Size = NumberSequence.new(1.2, 4.5)
	fx.Transparency = NumberSequence.new(0.72, 1)
	fx.Lifetime, fx.Rate, fx.Speed = NumberRange.new(0.4, 0.7), 40, NumberRange.new(45, 60)
	fx.EmissionDirection, fx.SpreadAngle, fx.VelocityInheritance = Enum.NormalId.Back, Vector2.new(3, 3), 0.85
	fx.Rotation, fx.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-50, 50)
	fx.Enabled = false
	fx.Parent = a
	a.Parent = root
	return fx
end

local function make(jet: Model): State?
	local visual, root = jet:FindFirstChild("Visual"), jet.PrimaryPart
	if not visual or not root or not visual:FindFirstChild("StabR") then
		return nil -- the parts have not arrived yet
	end
	local id = jet:GetAttribute("OwnerUserId")
	local plane = Planes.Kind(jet)
	local kind = KINDS[plane.Id] or { Legs = {} }
	local s: State = {
		jet = jet, root = root, owner = if typeof(id) == "number" then Players:GetPlayerByUserId(id) else nil, own = jet.Name == mine,
		hinges = {}, now = {}, kind = kind, wheels = {}, load = { Rockets = {}, Bombs = {} }, left = {}, nozzles = {}, narrow = 1,
		spinning = {}, gun = 0, smoke = {}, doors = {}, wide = {}, inside = visual:FindFirstChild("Bays") :: BasePart?,
		pitch = 0, roll = 0, yaw = 0, gear = if jet.Parent and jet.Parent.Name == "ParkedJets" then 1 else 0, shown = nil,
	}
	for _, p in visual:GetChildren() do
		if not p:IsA("BasePart") then
			continue
		end
		local hinge = p:FindFirstChild("Hinge")
		if hinge and hinge:IsA("Motor6D") then
			s.hinges[p.Name] = hinge
			if p.Name == "Gun" or string.match(p.Name, "^Fan") then
				s.spinning[p.Name] = 0
			end
		end
		if p:GetAttribute("Wheels") then
			table.insert(s.wheels, p)
		end
		local kind, number = string.match(p.Name, "^(%a+)(%d+)$")
		local list = if kind then s.load[kind .. "s"] else nil
		if list then
			list[tonumber(number) :: number] = p
		elseif string.match(p.Name, "^Nozzle[LR]?$") then
			s.nozzles[p] = p.Size
		end
	end
	for _, at in if kind.Smoke then plane.Nozzles else {} do
		table.insert(s.smoke, smoke(root, at))
	end
	return s
end

local function turn(s: State, name: string, angle: number, axis: Vector3?)
	local hinge = s.hinges[name]
	if hinge and math.abs((s.now[name] or 0) - angle) > 0.004 then
		s.now[name] = angle
		hinge.Transform = CFrame.fromAxisAngle(axis or Vector3.xAxis, angle)
	end
end

-- Weapons inside the jet. The piece that left goes at once, its doors open and close again. While they
-- are closed nothing inside is drawn; then the next rocket stands in the free place, if there is one.
local function bays(s: State, places: { [string]: { string } }, dt: number)
	for kind, list in s.load do
		local left = if s.owner then s.owner:GetAttribute(kind) else nil
		local count = if typeof(left) == "number" then left else #list
		local before = s.left[kind]
		s.left[kind] = count
		if before and count < before and #list > 0 and before - count <= #list then -- more at once = a new jet, not a launch
			for number = count + 1, before do
				local p = list[(number - 1) % #list + 1]
				p:SetAttribute("Gone", true)
				for _, name in places[p.Name] or {} do
					s.doors[name] = DOOR_OPEN + DOOR_HOLD
				end
			end
		end
	end
	local any = false
	for name, open in DOORS do
		local time, wide = s.doors[name] or 0, s.wide[name] or 0
		if time > 0 or wide > 0 then
			any = true
			s.doors[name] = math.max(0, time - dt)
			wide = math.clamp(wide + (if time > 0 then dt / DOOR_OPEN else -dt / DOOR_CLOSE), 0, 1)
			s.wide[name] = wide
			turn(s, name, open * wide * wide * (3 - 2 * wide), Vector3.zAxis)
		end
	end
	if s.inside and s.inside.Transparency ~= (if any then 0 else 1) then
		s.inside.Transparency = if any then 0 else 1
	end
	for kind, list in s.load do
		for i, p in list do
			local seen = false
			for _, name in places[p.Name] or {} do
				seen = seen or (s.wide[name] or 0) > 0 or (s.doors[name] or 0) > 0
			end
			if not seen and p:GetAttribute("Gone") then
				p:SetAttribute("Gone", nil)
			end
			local shown = seen and not p:GetAttribute("Gone") and i <= s.left[kind]
			if p.Transparency ~= (if shown then 0 else 1) then
				p.Transparency = if shown then 0 else 1
			end
		end
	end
end

local function move(s: State, dt: number)
	-- landing gear
	local down = s.jet.Parent ~= nil and s.jet.Parent.Name == "ParkedJets"
	if s.own and s.jet:GetAttribute("Gear") ~= nil then
		down = s.jet:GetAttribute("Gear") == true
	end
	local goal = if down then 1 else 0
	if s.gear ~= goal then
		s.gear += math.clamp(goal - s.gear, -dt / GEAR_TIME, dt / GEAR_TIME)
	end
	local shown = s.gear > 0
	local changed = s.shown ~= shown
	if changed then
		s.shown = shown
		for _, p in s.wheels do
			p.Transparency = if shown then 0 else 1
		end
	end
	if shown or changed then
		local k = s.gear * s.gear * (3 - 2 * s.gear)
		for name, folded in s.kind.Legs do
			turn(s, name, folded * (1 - k))
		end
	end

	-- the rockets and bombs that are left
	if s.kind.Bays then
		bays(s, s.kind.Bays, dt)
	end
	for kind, list in if s.kind.Bays then {} else s.load do
		local left = if s.owner then s.owner:GetAttribute(kind) else nil
		local count = if typeof(left) == "number" then left else #list
		if s.left[kind] ~= count then
			s.left[kind] = count
			for i, p in list do
				p.Transparency = if i <= count then 0 else 1
			end
		end
	end

	local camera = workspace.CurrentCamera
	local far = if s.own or not camera then 0 else (camera.CFrame.Position - s.root.Position).Magnitude
	if far > SEEN then
		return
	end
	local burner = s.jet:GetAttribute("Burner") or s.jet:GetAttribute("Afterburner")
	for _, fx in s.smoke do
		if fx.Enabled ~= (burner ~= nil and burner ~= false) then
			fx.Enabled = not fx.Enabled
		end
	end
	if far < SPIN and next(s.spinning) then
		s.gun += ((if s.jet:GetAttribute("Firing") then 1 else 0) - s.gun) * (1 - math.exp(-dt * 7))
		local power = if burner then 1.35 elseif s.own then (s.jet:GetAttribute("Throttle") or 0) :: number else 0.7
		for name, angle in s.spinning do
			local rate = if name == "Gun" then 34 * s.gun else 9 + 13 * power -- radians a second
			if rate > 0.3 then
				angle = (angle + rate * dt) % (2 * math.pi)
				s.spinning[name] = angle
				s.hinges[name].Transform = CFrame.Angles(0, 0, angle)
			end
		end
	end
	-- control surfaces: what the pilot must be doing for the jet to turn like this
	local spin = s.root.CFrame:VectorToObjectSpace(s.root.AssemblyAngularVelocity)
	local smooth = 1 - math.exp(-dt * 9)
	s.pitch += (math.clamp(spin.X, -1.3, 1.3) - s.pitch) * smooth
	s.roll += (math.clamp(spin.Z, -2.5, 2.5) - s.roll) * smooth
	s.yaw += (math.clamp(spin.Y, -1, 1) - s.yaw) * smooth
	local pitch, roll = -s.pitch * 0.32, s.roll * 0.16
	local droop = s.gear * 0.3
	local swing = s.kind.Sweep
	if swing then
		-- on the carrier the wings stay back: spread they would reach into the parked jets
		local speed = s.root.AssemblyLinearVelocity.Magnitude
		local back = if down and s.jet:GetAttribute("OnCarrier") then 1 else math.clamp((speed - SPREAD) / (SWEPT - SPREAD), 0, 1)
		local was = s.sweep or back
		local sweep = was + math.clamp(back - was, -dt / SWEEP_TIME, dt / SWEEP_TIME)
		s.sweep = sweep
		turn(s, "WingL", swing * sweep, Vector3.yAxis)
		turn(s, "WingR", -swing * sweep, Vector3.yAxis)
		droop *= 1 - math.min(1, sweep * 4) -- the flaps come out only when the wings are spread
	end
	local mix = if s.kind.Elevators then 0 elseif swing then roll else roll * 0.6
	turn(s, "StabL", pitch - mix)
	turn(s, "StabR", pitch + mix)
	for _, name in { "FlapInL", "FlapInR", "FlapOutL", "FlapOutR" } do -- only down, with the wheels
		turn(s, name, droop)
	end
	local lean = if swing then 0 else roll
	turn(s, "FlaperonL", droop - lean)
	turn(s, "FlaperonR", droop + lean)
	local low = if s.hinges.FlapInL then 0 else droop * 0.5 -- with flaps of their own the ailerons stay level
	turn(s, "AileronL", low - roll)
	turn(s, "AileronR", low + roll)
	for _, name in { "Rudder", "RudderL", "RudderR" } do
		turn(s, name, -s.yaw * 0.4 * (s.kind.Fins or 1), Vector3.yAxis)
	end
	local nose = -math.max(0, s.pitch) * 0.3 - droop * 0.5 -- the front edge goes down, against the wind
	turn(s, "LevconL", nose)
	turn(s, "LevconR", nose)

	local want = 0.9
	if burner then
		want = 1
	elseif s.own then
		want = 1 - 0.14 * math.clamp((s.jet:GetAttribute("Throttle") or 0) :: number, 0, 1)
	end
	s.narrow += (want - s.narrow) * (1 - math.exp(-dt * 4))
	for nozzle, whole in s.nozzles do
		if math.abs(nozzle.Size.X - whole.X * s.narrow) > 0.02 then
			nozzle.Size = whole * Vector3.new(s.narrow, s.narrow, 1)
		end
	end
end

local look = 0
RunService.PreSimulation:Connect(function(dt)
	look -= dt
	if look <= 0 then
		look = 0.25
		for _, name in { "Jets", "ParkedJets" } do
			local folder = workspace:FindFirstChild(name)
			for _, jet in if folder then folder:GetChildren() else {} do
				if jet:IsA("Model") and jet:GetAttribute("Plane") and not states[jet] then
					local s = make(jet)
					if s then
						states[jet] = s
					end
				end
			end
		end
	end
	for jet, s in states do
		if jet:IsDescendantOf(workspace) and s.root.Parent then
			move(s, dt)
		else
			states[jet] = nil
		end
	end
end)

-- the chosen plane is downloaded while the menu is open, before it stands on the runway
local asked: { [string]: boolean } = {}
local function fetch()
	local plane = Planes.Of(player)
	if asked[plane.Id] then
		return
	end
	asked[plane.Id] = true
	ContentProvider:PreloadAsync({ ReplicatedStorage:WaitForChild("Hangar"):WaitForChild(plane.Model) })
end
player:GetAttributeChangedSignal("WearPlane"):Connect(fetch)
fetch()
