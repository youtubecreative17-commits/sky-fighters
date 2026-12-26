-- Makes the Su-57 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 123401691038705, 127767976380275
local PAINT = { ColorMap = 86386869376353, NormalMap = 121070406587460, RoughnessMap = 86357014091136, MetalnessMap = 111909108331125 }
local DETAIL = { ColorMap = 109351434901547, NormalMap = 75268248799262, RoughnessMap = 97748694670286, MetalnessMap = 113736592562853 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- places.json, before LOW is taken off
local PLACE = { v(0.436, -0.323, -6.107), v(-0.436, -0.323, -6.107), v(4.607, -0.079, -2.757), v(-4.607, -0.079, -2.757) }
local BOMB = { v(0.436, -0.297, 4.973), v(-0.436, -0.297, 4.973) }
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-8.524, 0.432, 5.682), v(0.9864, 0.0217, 0.1628), v(0, 1, 0) },
	AileronR = { v(8.524, 0.432, 5.682), v(0.9864, -0.0217, -0.1628), v(0, 1, 0) },
	Bay1L = { v(-0.873, -0.818, -2.879), v(1, 0, 0), v(0, 1, 0) },
	Bay1R = { v(0.873, -0.818, -2.879), v(1, 0, 0), v(0, 1, 0) },
	Bay2L = { v(-0.873, -0.823, 5.061), v(1, 0, 0), v(0, 1, 0) },
	Bay2R = { v(0.873, -0.823, 5.061), v(1, 0, 0), v(0, 1, 0) },
	BaySideL = { v(-5.410, 0.340, -0.393), v(1, 0, 0), v(0, 1, 0) },
	BaySideR = { v(5.410, 0.340, -0.393), v(1, 0, 0), v(0, 1, 0) },
	FlaperonL = { v(-4.816, 0.514, 6.294), v(0.9864, 0.0217, 0.1628), v(0, 1, 0) },
	FlaperonR = { v(4.816, 0.514, 6.294), v(0.9864, -0.0217, -0.1628), v(0, 1, 0) },
	GearMainL = { v(-4.397, -0.558, 3.316), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(4.397, -0.558, 3.316), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0.000, -0.698, -9.859), v(1, 0, 0), v(0, 1, 0) },
	LevconL = { v(-2.417, 0.567, -6.107), v(0.5255, 0.0, -0.8508), v(0, 1, 0) },
	LevconR = { v(2.417, 0.567, -6.107), v(0.5255, 0.0, 0.8508), v(0, 1, 0) },
	RudderL = { v(-4.064, 1.148, 8.987), v(0.8988, 0.4384, 0.0), v(-0.4384, 0.8988, 0.0) },
	RudderR = { v(4.064, 1.148, 8.987), v(0.8988, -0.4384, 0.0), v(0.4384, 0.8988, 0.0) },
	StabL = { v(-4.502, 0.489, 11.081), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(4.502, 0.489, 11.081), v(1, 0, 0), v(0, 1, 0) },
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
	return name == "Body" or name == "Wings" or string.match(name, "^Flaperon") ~= nil or string.match(name, "^Aileron") ~= nil or string.match(name, "^Levcon") ~= nil
		or string.match(name, "^Stab") ~= nil or string.match(name, "^Rudder") ~= nil or string.match(name, "^Door") ~= nil or string.match(name, "^Bay%d") ~= nil or string.match(name, "^BaySide") ~= nil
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
jet.Name = "JetTemplate_SU57"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "SU57")
jet:SetAttribute("Rockets", 11)
jet:SetAttribute("Bombs", 2)
for i = 1, 11 do
	jet:SetAttribute("Rail" .. i, PLACE[(i - 1) % 4 + 1] - LOW)
end
for i = 1, 2 do
	jet:SetAttribute("Pylon" .. i, BOMB[i] - LOW)
end
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, -0.5, -15.8), Canopy = v(0, 0.9, -10.5), Wings = v(0, -0.45, 3), Stabilizer = v(0, -0.45, 11.4), PilotSeat = v(0, 0.8, -10.8),
	Fin = v(4.9, 1.9, 10), Nozzle = v(2.62, -0.69, 12.4), Flame = v(2.62, -0.69, 17.1),
}
for _, p in jet:GetChildren() do
	local at = if p:IsA("BasePart") and p ~= root then BOXES[p.Name] else nil
	if at then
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
jet.Parent = SS

-- the jet of the hangar: closed bays, nothing inside
local show = Instance.new("Model")
show.Name = "SU57"
show:SetAttribute("Plane", "SU57")
show:SetAttribute("Rockets", 11)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 100)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	if p.Name ~= "Bays" and not string.match(p.Name, "^Rocket") and not string.match(p.Name, "^Bomb") then
		p.Parent = show
	end
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs: the emblem is measured from the fin it turns with
local shelf = Instance.new("Folder")
shelf.Name = "SU57"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[if string.match(p.Name, "^Emblem") then "Emblem" else p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	local on = ({ Emblem = "RudderR", EmblemL = "RudderL" })[p.Name]
	p:SetAttribute("On", on)
	p:SetAttribute("Offset", if on then (show:FindFirstChild(on) :: BasePart).CFrame:Inverse() * p.CFrame else p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
