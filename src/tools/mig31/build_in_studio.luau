-- Makes the MiG-31 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 0, 0 -- asset ids, still to be filled in
local PAINT = { ColorMap = 0, NormalMap = 0, RoughnessMap = 0, MetalnessMap = 0 }
local DETAIL = { ColorMap = 0, NormalMap = 0, RoughnessMap = 0, MetalnessMap = 0 }
assert(MODEL > 0 and PATCHES > 0 and PAINT.ColorMap > 0 and DETAIL.ColorMap > 0, "asset ids are missing")
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-6.997, 1.658, 8.138), v(0.9479, 0.0806, -0.3081), v(0, 1, 0) },
	AileronR = { v(6.997, 1.658, 8.138), v(0.9479, -0.0806, 0.3081), v(0, 1, 0) },
	FlaperonL = { v(-3.071, 1.992, 6.862), v(0.9479, 0.0806, -0.3081), v(0, 1, 0) },
	FlaperonR = { v(3.071, 1.992, 6.862), v(0.9479, -0.0806, 0.3081), v(0, 1, 0) },
	GearMainL = { v(-2.338, -0.611, 4.363), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(2.338, -0.611, 4.363), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -0.175, -8.097), v(1, 0, 0), v(0, 1, 0) },
	RudderL = { v(-2.494, 2.301, 14.562), v(0.9903, 0.1392, 0), v(-0.1304, 0.9278, 0.3494) },
	RudderR = { v(2.494, 2.301, 14.562), v(0.9903, -0.1392, 0), v(0.1304, 0.9278, 0.3494) },
	StabL = { v(-2.827, 0.506, 13.873), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(2.827, 0.506, 13.873), v(1, 0, 0), v(0, 1, 0) },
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
	for _, start in { "Body", "Flaperon", "Aileron", "Stab", "Rudder", "Door" } do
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

-- a rudder turns around its y axis, everything else around x: that one must stay exact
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
jet.Name = "JetTemplate_MIG31"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "MIG31")
jet:SetAttribute("Rockets", 8)
jet:SetAttribute("Bombs", 0)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, 0, -16.4), Canopy = v(0, 1.95, -8.5), Wings = v(0, 0.8, 4.5), Stabilizer = v(0, -0.5, 14), PilotSeat = v(0, 1.55, -9.7),
	Fin = v(2.7, 3.17, 13.4), Nozzle = v(1.256, -0.215, 16.5), Flame = v(1.256, -0.215, 21.05),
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
for i = 1, 8 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "MIG31"
show:SetAttribute("Plane", "MIG31")
show:SetAttribute("Rockets", 8)
show:SetAttribute("Bombs", 0)
show:SetAttribute("Health", 130)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "MIG31"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
