-- Makes the Mirage 2000 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F16 (one engine): its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 0, 0 -- the uploaded SF_MIRAGE2000.glb and SF_MIRAGE2000_patches.glb
local PAINT = { ColorMap = 0, NormalMap = 0, RoughnessMap = 0, MetalnessMap = 0 } -- skin_grey, paint_*
local DETAIL = { ColorMap = 0, NormalMap = 0, RoughnessMap = 0, MetalnessMap = 0 }
assert(MODEL > 0 and PATCHES > 0 and PAINT.ColorMap > 0 and DETAIL.ColorMap > 0, "put in the asset ids first")
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, 1.863, -0.942) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.new(0, -0.826, 0) -- so that the wheels stand 4.333 below the middle, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-4.502, -0.673, 8.43), v(0.9978, 0.022, -0.0619), v(0, 1, 0) },
	AileronR = { v(4.502, -0.673, 8.43), v(0.9978, -0.022, 0.0619), v(0, 1, 0) },
	FlaperonL = { v(-1.396, -0.605, 8.238), v(0.9978, 0.022, -0.0619), v(0, 1, 0) },
	FlaperonR = { v(1.396, -0.605, 8.238), v(0.9978, -0.022, 0.0619), v(0, 1, 0) },
	-- the main legs fold sideways into the belly, so they turn around the axis along the jet
	GearMainL = { v(-3.254, -0.646, 3.839), v(0, 0, 1), v(0, 1, 0) },
	GearMainR = { v(3.254, -0.646, 3.839), v(0, 0, 1), v(0, 1, 0) },
	GearNose = { v(0, -1.134, -4.467), v(1, 0, 0), v(0, 1, 0) },
	Rudder = { v(0, 1.832, 9.074), v(1, 0, 0), v(0, 0.9496, 0.3134) }, -- leans back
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
	for _, start in { "Body", "Flaperon", "Aileron", "Rudder", "Tank", "Door" } do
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
jet.Name = "JetTemplate_MIRAGE2000"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "MIRAGE2000")
jet:SetAttribute("Rockets", 6)
jet:SetAttribute("Bombs", 0)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, -0.5, -9.4), v(1.5, 1.5, 6) }, Canopy = { v(0, 1.2, -4.9), v(1.4, 1.3, 4) }, Wings = { v(0, -0.6, 4.6), v(13, 0.5, 6) },
	Stabilizer = { v(0, -0.6, 8.9), v(13, 0.4, 2.4) }, PilotSeat = { v(0, 0.4, -4.3), v(2, 1, 2) }, Fin = { v(0, 3, 8.8), v(0.4, 4, 4) }, -- no tail planes: the back edge of the wing
	Nozzle = { v(0, 0.166, 11), v(1.9, 1.9, 1.2) },
}
for _, p in jet:GetChildren() do
	if p:IsA("BasePart") and p ~= root then
		local box = BOXES[p.Name]
		if box then
			p.Size = box[2]
		end
		local at = if box then box[1] else v(0, 0.166, 0)
		if not box and p.Name == "Flame" then -- two flames, one inside the other; the nozzle is 1.87 wide and ends at 11.6
			local long = p.Size.Z > 5
			p.Size = if long then v(1.5, 1.5, 5.8) else v(0.95, 0.95, 3.3)
			at = v(0, 0.166, if long then 14.4 else 13.15)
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
for i = 1, 6 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "MIRAGE2000"
show:SetAttribute("Plane", "MIRAGE2000")
show:SetAttribute("Rockets", 6)
show:SetAttribute("Bombs", 0)
show:SetAttribute("Health", 90)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "MIRAGE2000"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F16[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
