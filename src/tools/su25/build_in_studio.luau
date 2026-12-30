-- Makes the Su-25 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_A10 (no afterburner either): its invisible boxes and forces are used again.
local MODEL, PATCHES = 114813789578577, 95969606382121
local PAINT = { ColorMap = 78078134338209, NormalMap = 117544526473674, RoughnessMap = 138066438053803, MetalnessMap = 133486579103640 }
local DETAIL = { ColorMap = 115461362829248, NormalMap = 81710135616304, RoughnessMap = 109659874460814, MetalnessMap = 74083091739594 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, 1.61, -0.942) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.new(0, -0.925, 0) -- so that the wheels stand 4.333 below the middle, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-9.074, 0.091, 1.462), v(0.998, 0.0519, -0.0369), v(0, 1, 0) },
	AileronR = { v(9.074, 0.091, 1.462), v(0.998, -0.0519, 0.0369), v(0, 1, 0) },
	FlaperonL = { v(-4.554, 0.326, 1.295), v(0.998, 0.0519, -0.0369), v(0, 1, 0) },
	FlaperonR = { v(4.554, 0.326, 1.295), v(0.998, -0.0519, 0.0369), v(0, 1, 0) },
	GearMainL = { v(-1.71, -1.797, -0.175), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(1.71, -1.797, -0.175), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -1.832, -6.247), v(1, 0, 0), v(0, 1, 0) },
	Rudder = { v(0, 1.492, 8.83), v(1, 0, 0), v(0, 1, 0) },
	StabL = { v(-2.436, 0.873, 9.517), v(0.9947, -0.087, -0.0547), v(0, 1, 0) },
	StabR = { v(2.436, 0.873, 9.517), v(0.9947, 0.087, 0.0547), v(0, 1, 0) },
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
	for _, start in { "Body", "Flaperon", "Aileron", "Stab", "Rudder", "Tank", "Door" } do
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
		p.CFrame = CFrame.Angles(0, math.pi, 0) * p.CFrame
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
		p.Material, p.Color, p.TextureID = Enum.Material.Plastic, Color3.new(1, 1, 1), ""
		p.Parent = nil
	end
	got:Destroy()
	return list
end

local pieces = load(MODEL)
for _, p in pieces do
	if p.Name == "Body" then
		LOW = p.Position - BODY
	end
end
print("LOW", LOW)
assert(math.abs(LOW.X) < 0.02 and math.abs(LOW.Z) < 0.02, "the jet is turned or shifted")
for _, p in pieces do
	p.CFrame += DOWN - LOW
end
for _, p in pieces do
	if p.Name == "Glass" then
		local old = SS.JetTemplate_A10.Visual.Glass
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
local jet = SS.JetTemplate_A10:Clone()
jet.Name = "JetTemplate_SU25"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "SU25")
jet:SetAttribute("Rockets", 6)
jet:SetAttribute("Bombs", 2)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, -0.6, -10), v(1.6, 1.7, 5) }, Canopy = { v(0, 0.7, -7.8), v(1.6, 1.6, 3.2) }, Wings = { v(0, 0.2, 0), v(24, 0.5, 5) },
	Stabilizer = { v(0, 0.85, 8.9), v(8, 0.4, 2.8) }, PilotSeat = { v(0, 0.3, -7), v(2, 1, 2) }, Fin = { v(0, 3.2, 8.2), v(0.4, 4.5, 3.6) },
	Nozzle = { v(1.4, -1.1, 0.3), v(1.9, 2.5, 10) },
}
local fin = false
for _, p in jet:GetChildren() do
	local box = if p:IsA("BasePart") and p ~= root then BOXES[p.Name] else nil
	if box then
		if p.Name == "Fin" then -- the A-10 has two
			if fin then
				p:Destroy()
				continue
			end
			fin = true
		end
		p.Size = box[2]
		p.CFrame = CFrame.new(if p.Position.X < -0.1 then box[1] * v(-1, 1, 1) else box[1]) * p.CFrame.Rotation + DOWN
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
		local frame = CFrame.fromMatrix(axis[1] + DOWN, axis[2], axis[3]):Orthonormalize()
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
for i = 1, 2 do -- where the bombs leave
	jet:SetAttribute("Pylon" .. i, jet.Visual["Bomb" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "SU25"
show:SetAttribute("Plane", "SU25")
show:SetAttribute("Rockets", 6)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 155)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "SU25"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.A10[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
