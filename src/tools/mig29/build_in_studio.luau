-- Makes the MiG-29 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 113732748429171, 86373425421902
local PAINT = { ColorMap = 125818278138881, NormalMap = 137367398839533, RoughnessMap = 134463773307009, MetalnessMap = 131601291977957 }
local DETAIL = { ColorMap = 84298864393378, NormalMap = 72790376691686, RoughnessMap = 83700706132220, MetalnessMap = 124375102704590 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (places.py)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-6.177, -0.124, 4.562), v(0.9561, 0.0497, -0.2887), v(0, 1, 0) },
	AileronR = { v(6.177, -0.124, 4.562), v(0.9561, -0.0497, 0.2887), v(0, 1, 0) },
	FlaperonL = { v(-2.897, 0.047, 3.571), v(0.9561, 0.0497, -0.2887), v(0, 1, 0) },
	FlaperonR = { v(2.897, 0.047, 3.571), v(0.9561, -0.0497, 0.2887), v(0, 1, 0) },
	GearMainL = { v(-2.618, -0.122, 0.524), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(2.618, -0.122, 0.524), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -0.297, -6.247), v(1, 0, 0), v(0, 1, 0) },
	RudderL = { v(-2.606, 0.902, 8.557), v(0.9925, 0.1218, 0), v(-0.1197, 0.9751, 0.1867) },
	RudderR = { v(2.606, 0.902, 8.557), v(0.9925, -0.1218, 0), v(0.1197, 0.9751, 0.1867) },
	StabL = { v(-2.827, 0.009, 8.812), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(2.827, 0.009, 8.812), v(1, 0, 0), v(0, 1, 0) },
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
	return name == "Body" or name == "Wings" or string.match(name, "^Flaperon") ~= nil or string.match(name, "^Aileron") ~= nil
		or string.match(name, "^Stab") ~= nil or string.match(name, "^Rudder") ~= nil or string.match(name, "^Door") ~= nil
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

local pieces = load(MODEL)
for _, p in pieces do
	if p.Name == "Glass" then
		local old = SS.JetTemplate_F14.Visual.Glass
		p.Material, p.Color, p.Transparency, p.Reflectance, p.DoubleSided = old.Material, old.Color, old.Transparency, old.Reflectance, true
	elseif painted(p.Name) then
		p:SetAttribute("Paint", true)
		paint:Clone().Parent = p
	else
		detail:Clone().Parent = p
	end
	if string.match(p.Name, "^Gear") or string.match(p.Name, "^Door") then
		p:SetAttribute("Wheels", true)
	end
	if p.Name == "Body" then
		p:SetAttribute("ToMiddle", p.CFrame:Inverse())
	end
end

-- the jet that flies
local jet = SS.JetTemplate_F14:Clone()
jet.Name = "JetTemplate_MIG29"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "MIG29")
jet:SetAttribute("Rockets", 6)
jet:SetAttribute("Bombs", 0)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, -0.7, -12.4), Canopy = v(0, 1.1, -7.6), Wings = v(0, -1.1, 2), Stabilizer = v(0, -1, 10), PilotSeat = v(0, 1, -8),
	Fin = v(2.8, 1.7, 7.8), Nozzle = v(1.47, -1.3, 8.7), Flame = v(1.47, -1.3, 13.3),
}
local SIZES = { Wings = v(19, 0.5, 7), Stabilizer = v(13, 0.4, 5), Flame = v(1.25, 1.25, 7) }
for _, p in jet:GetChildren() do
	local at = if p:IsA("BasePart") and p ~= root then BOXES[p.Name] else nil
	if at then
		p.Size = SIZES[p.Name] or p.Size
		p.CFrame = CFrame.new(if p.Position.X < -0.1 then at * v(-1, 1, 1) else at) * p.CFrame.Rotation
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
		local frame = CFrame.fromMatrix(axis[1] - LOW, axis[2], axis[3]):Orthonormalize()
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
for i = 1, 6 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "MIG29"
show:SetAttribute("Plane", "MIG29")
show:SetAttribute("Rockets", 6)
show:SetAttribute("Bombs", 0)
show:SetAttribute("Health", 100)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "MIG29"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
