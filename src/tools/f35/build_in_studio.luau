-- Makes the F-35A of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F16 (one engine): its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 93860092763792, 87383878897188
local PAINT = { ColorMap = 138114292737734, NormalMap = 74046474148692, RoughnessMap = 110259823446560, MetalnessMap = 129140678536987 }
local DETAIL = { ColorMap = 140111121396496, NormalMap = 103179653656443, RoughnessMap = 124554510854474, MetalnessMap = 136914321326630 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	BayInL = { v(-0.384, -1.724, -0.785), v(1, 0, 0), v(0, 1, 0) },
	BayInR = { v(0.384, -1.724, -0.785), v(1, 0, 0), v(0, 1, 0) },
	BayOutL = { v(-2.129, -1.724, -0.785), v(1, 0, 0), v(0, 1, 0) },
	BayOutR = { v(2.129, -1.724, -0.785), v(1, 0, 0), v(0, 1, 0) },
	FlaperonL = { v(-3.246, 0.171, 4.894), v(0.9712, 0.0136, 0.2379), v(0, 1, 0) },
	FlaperonR = { v(3.246, 0.171, 4.894), v(0.9712, -0.0136, -0.2379), v(0, 1, 0) },
	GearMainL = { v(-3.368, -0.454, 1.483), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(3.368, -0.454, 1.483), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -1.326, -7.94), v(1, 0, 0), v(0, 1, 0) },
	RudderL = { v(-2.685, 0.712, 8.006), v(0.9397, 0.342, 0), v(-0.3071, 0.8438, 0.44) },
	RudderR = { v(2.685, 0.712, 8.006), v(0.9397, -0.342, 0), v(0.3071, 0.8438, 0.44) },
	StabL = { v(-3.028, 0.122, 8.812), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(3.028, 0.122, 8.812), v(1, 0, 0), v(0, 1, 0) },
}
local function look(ids): SurfaceAppearance
	local s = Instance.new("SurfaceAppearance")
	for name, id in ids do
		(s :: any)[name] = "rbxassetid://" .. id
	end
	return s
end
local paint, detail = look(PAINT), look(DETAIL)
paint.Name, detail.Name = "Usual", "Detail"
local function painted(name: string): boolean
	for _, start in { "Body", "Wings", "Flaperon", "Stab", "Rudder", "Door", "BayIn", "BayOut" } do
		if string.sub(name, 1, #start) == start then
			return true
		end
	end
	return false
end
-- all mesh parts of an asset at their places in the game
local function load(id: number): { MeshPart }
	local got = Insert:LoadAsset(id)
	local list = {}
	for _, p in got:GetDescendants() do
		if p:IsA("MeshPart") then
			table.insert(list, p)
		end
	end
	local pivot = got:GetChildren()[1]:GetPivot()
	print("pivot", pivot, #list)
	for _, p in list do
		for _, c in p:GetChildren() do
			c:Destroy()
		end
		p.CFrame = CFrame.Angles(0, math.pi, 0) * p.CFrame - LOW
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
		p.Material, p.Color, p.TextureID = Enum.Material.Plastic, Color3.new(1, 1, 1), ""
		p.Parent = nil
	end
	got:Destroy()
	return list
end

-- a rudder turns around its y axis, everything else around x or z: that one must stay exact
local function hinge(axis: { Vector3 }): CFrame
	local x, y = axis[2].Unit, axis[3].Unit
	if math.abs(y.X) > 0.1 then
		x = (x - y * x:Dot(y)).Unit
	else
		y = (y - x * y:Dot(x)).Unit
	end
	return CFrame.fromMatrix(axis[1] - LOW, x, y)
end

local pieces = load(MODEL)
for _, p in pieces do
	if p.Name == "Glass" then
		local old = SS.JetTemplate_F16.Visual.Glass
		p.Material, p.Color, p.Transparency, p.Reflectance, p.DoubleSided = old.Material, old.Color, old.Transparency, old.Reflectance, true
	elseif painted(p.Name) then
		p:SetAttribute("Paint", true)
		paint:Clone().Parent = p
	else
		detail:Clone().Parent = p
	end
	if p.Name == "Bays" then
		p.DoubleSided = true -- the end walls have one side in the glb: from below they would be a hole
	end
	if string.match(p.Name, "^Gear") or string.match(p.Name, "^Door") then
		p:SetAttribute("Wheels", true)
	end
	if p.Name == "Body" then
		p:SetAttribute("ToMiddle", p.CFrame:Inverse())
	end
end

-- the jet that flies
local jet = SS.JetTemplate_F16:Clone()
jet.Name = "JetTemplate_F35"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "F35")
jet:SetAttribute("Rockets", 10)
jet:SetAttribute("Bombs", 2)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, -0.7, -12.4), Canopy = v(0, 0.7, -9.9), Wings = v(0, -0.8, 2.5), Stabilizer = v(0, -0.8, 9.4), PilotSeat = v(0, 0.6, -9.3),
	Fin = v(3.28, 1.4, 7.85), Nozzle = v(0, -0.965, 8.4),
}
local other = jet.Fin:Clone() -- the template has one fin, this jet two
other.Parent = jet
for _, p in jet:GetChildren() do
	if p:IsA("BasePart") and p ~= root then
		local at = BOXES[p.Name] or v(0, -0.965, p.Position.Z - 2.7) -- the two flames, one inside the other
		p.CFrame = CFrame.new(if p == other then at * v(-1, 1, 1) else at) * p.CFrame.Rotation
		p:FindFirstChildOfClass("WeldConstraint"):Destroy()
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1 = root, p
		w.Parent = p
	end
end
for _, from in pieces do
	local p = from:Clone()
	p.Anchored = false
	local axis = AXES[p.Name]
	if axis then
		local frame = hinge(axis)
		local m = Instance.new("Motor6D")
		m.Name, m.Part0, m.Part1 = "Hinge", root, p
		m.C0, m.C1 = root.CFrame:Inverse() * frame, p.CFrame:Inverse() * frame
		m.Parent = p
	else
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1 = root, p
		w.Parent = p
	end
	p.Parent = jet.Visual
end
for name, door in { Rocket1 = "BayInR", Rocket2 = "BayInL" } do -- these two hang on the inner doors
	(jet.Visual[name] :: any).WeldConstraint.Part0 = jet.Visual[door]
end
for i = 1, 10 do -- where rocket i leaves; the 4 places are used again and again
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. (i - 1) % 4 + 1].Position)
end
for i = 1, 2 do
	jet:SetAttribute("Pylon" .. i, jet.Visual["Bomb" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar: closed bays, nothing inside
local show = Instance.new("Model")
show.Name = "F35"
show:SetAttribute("Plane", "F35")
show:SetAttribute("Rockets", 10)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 110)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	if p.Name ~= "Bays" and not string.match(p.Name, "^Rocket") and not string.match(p.Name, "^Bomb") then
		p.Parent = show
	end
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "F35"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
