--!strict
-- Moving parts of the planes (attribute "Plane" on the jet): the control surfaces follow the turning
-- of the jet, the landing gear folds, the nozzles get narrower, a fired rocket or a dropped bomb is gone.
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
local rad = math.rad
-- the folded legs of every plane: minus = the leg goes back, plus = forward
local LEGS: { [string]: { [string]: number } } = {
	F16 = { GearNose = -rad(96), GearMainL = rad(88), GearMainR = rad(88) },
	F18 = { GearNose = -rad(96), GearMainL = -rad(88), GearMainR = -rad(88) },
}

type State = {
	jet: Model, root: BasePart, owner: Player?, own: boolean,
	hinges: { [string]: Motor6D }, now: { [string]: number },
	legs: { [string]: number }, wheels: { BasePart }, load: { [string]: { BasePart } }, left: { [string]: number }, -- load: Rockets, Bombs
	nozzles: { [BasePart]: Vector3 }, narrow: number, -- the whole size of each nozzle
	pitch: number, roll: number, yaw: number, gear: number, shown: boolean?,
}
local states: { [Model]: State } = {}

local function make(jet: Model): State?
	local visual, root = jet:FindFirstChild("Visual"), jet.PrimaryPart
	if not visual or not root or not visual:FindFirstChild("StabR") then
		return nil -- the parts have not arrived yet
	end
	local id = jet:GetAttribute("OwnerUserId")
	local s: State = {
		jet = jet, root = root, owner = if typeof(id) == "number" then Players:GetPlayerByUserId(id) else nil, own = jet.Name == mine,
		hinges = {}, now = {}, legs = LEGS[Planes.Kind(jet).Id] or {}, wheels = {}, load = { Rockets = {}, Bombs = {} }, left = {}, nozzles = {}, narrow = 1,
		pitch = 0, roll = 0, yaw = 0, gear = if jet.Parent and jet.Parent.Name == "ParkedJets" then 1 else 0, shown = nil,
	}
	for _, p in visual:GetChildren() do
		if not p:IsA("BasePart") then
			continue
		end
		local hinge = p:FindFirstChild("Hinge")
		if hinge and hinge:IsA("Motor6D") then
			s.hinges[p.Name] = hinge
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
	return s
end

local function turn(s: State, name: string, angle: number, aroundY: boolean?)
	local hinge = s.hinges[name]
	if hinge and math.abs((s.now[name] or 0) - angle) > 0.004 then
		s.now[name] = angle
		hinge.Transform = if aroundY then CFrame.Angles(0, angle, 0) else CFrame.Angles(angle, 0, 0)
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
	if s.shown ~= shown then
		s.shown = shown
		for _, p in s.wheels do
			p.Transparency = if shown then 0 else 1
		end
	end
	if shown then
		local k = s.gear * s.gear * (3 - 2 * s.gear)
		for name, folded in s.legs do
			turn(s, name, folded * (1 - k))
		end
	end

	-- the rockets and bombs that are left
	for kind, list in s.load do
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
	if not s.own and camera and (camera.CFrame.Position - s.root.Position).Magnitude > SEEN then
		return
	end
	-- control surfaces: what the pilot must be doing for the jet to turn like this
	local spin = s.root.CFrame:VectorToObjectSpace(s.root.AssemblyAngularVelocity)
	local smooth = 1 - math.exp(-dt * 9)
	s.pitch += (math.clamp(spin.X, -1.3, 1.3) - s.pitch) * smooth
	s.roll += (math.clamp(spin.Z, -2.5, 2.5) - s.roll) * smooth
	s.yaw += (math.clamp(spin.Y, -1, 1) - s.yaw) * smooth
	local pitch, roll = -s.pitch * 0.32, s.roll * 0.16
	local droop = s.gear * 0.3
	turn(s, "StabL", pitch - roll * 0.6)
	turn(s, "StabR", pitch + roll * 0.6)
	turn(s, "FlaperonL", droop - roll)
	turn(s, "FlaperonR", droop + roll)
	turn(s, "AileronL", droop * 0.5 - roll)
	turn(s, "AileronR", droop * 0.5 + roll)
	for _, name in { "Rudder", "RudderL", "RudderR" } do
		turn(s, name, -s.yaw * 0.4, true)
	end

	local want = 0.9
	if s.jet:GetAttribute("Burner") or s.jet:GetAttribute("Afterburner") then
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
