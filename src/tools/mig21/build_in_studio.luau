-- Makes the MiG-21 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F16 (one engine): its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 97434980272301, 106104933624727
local PAINT = { ColorMap = 110422920818525, NormalMap = 85195424054176, RoughnessMap = 138251554667339, MetalnessMap = 70571817407124 }
local DETAIL = { ColorMap = 84332366089970, NormalMap = 102260901344015, RoughnessMap = 76681934562869, MetalnessMap = 135249932281783 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, 0.694, -0.593) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.new(0, -0.93, 0) -- so that the wheels stand 4.333 below the middle, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-3.193, -0.48, 4.136), v(0.9856, 0.0345, -0.1656), v(0, 1, 0) },
	AileronR = { v(3.193, -0.48, 4.136), v(0.9856, -0.0345, 0.1656), v(0, 1, 0) },
	FlaperonL = { v(-1.047, -0.404, 3.909), v(0.9994, 0.035, 0), v(0, 1, 0) },
	FlaperonR = { v(1.047, -0.404, 3.909), v(0.9994, -0.035, 0), v(0, 1, 0) },
	-- the main legs fold sideways into the belly, so they turn around the axis along the jet
	GearMainL = { v(-2.618, -0.459, 1.222), v(0, 0, 1), v(0, 1, 0) },
	GearMainR = { v(2.618, -0.459, 1.222), v(0, 0, 1), v(0, 1, 0) },
	GearNose = { v(0, -1.274, -6.596), v(1, 0, 0), v(0, 1, 0) },
	Rudder = { v(0, 0.846, 9.304), v(1, 0, 0), v(0, 0.7885, 0.615) }, -- leans back
	StabL = { v(-0.899, -0.489, 9.685), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(0.899, -0.489, 9.685), v(1, 0, 0), v(0, 1, 0) },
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
		local old = SS.JetTemplate_F16.Visual.Glass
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
local jet = SS.JetTemplate_F16:Clone()
jet.Name = "JetTemplate_MIG21"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "MIG21")
jet:SetAttribute("Rockets", 4)
jet:SetAttribute("Bombs", 0)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, -0.4, -10), v(1.5, 1.5, 5.8) }, Canopy = { v(0, 0.9, -5.9), v(1.4, 1.3, 3) }, Wings = { v(0, -0.45, 2.2), v(12.4, 0.5, 6) },
	Stabilizer = { v(0, -0.5, 9.6), v(6.5, 0.4, 4) }, PilotSeat = { v(0, 0.3, -5.8), v(2, 1, 2) }, Fin = { v(0, 2.2, 9), v(0.4, 3.2, 5) },
	Nozzle = { v(0, -0.56, 9.9), v(1.4, 1.4, 1) },
}
for _, p in jet:GetChildren() do
	if p:IsA("BasePart") and p ~= root then
		local box = BOXES[p.Name]
		if box then
			p.Size = box[2]
		end
		local at = if box then box[1] else v(0, -0.56, 0)
		if not box and p.Name == "Flame" then -- two flames, one inside the other; the nozzle is 1.26 wide and ends at 10.4
			local long = p.Size.Z > 5
			p.Size = if long then v(1.05, 1.05, 5) else v(0.65, 0.65, 2.8)
			at = v(0, -0.56, if long then 12.8 else 11.7)
		elseif not box then
			at = p.Position - DOWN -- Body stays
		end
		p.CFrame = CFrame.new(at + DOWN) * p.CFrame.Rotation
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
for i = 1, 4 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "MIG21"
show:SetAttribute("Plane", "MIG21")
show:SetAttribute("Rockets", 4)
show:SetAttribute("Bombs", 0)
show:SetAttribute("Health", 80)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "MIG21"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F16[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
