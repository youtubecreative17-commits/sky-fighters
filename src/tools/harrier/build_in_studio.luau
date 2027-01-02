-- Makes the Harrier of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_A10 (no afterburner either): its invisible boxes and forces are used again.
local MODEL, PATCHES = 131056001094084, 139982986957786
local PAINT = { ColorMap = 127169579755169, NormalMap = 106840207298726, RoughnessMap = 86519446808693, MetalnessMap = 87038665382228 }
local DETAIL = { ColorMap = 125311907233167, NormalMap = 97367583200225, RoughnessMap = 112713025467297, MetalnessMap = 108687328959112 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, -0.319, 0.132) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.zero -- the wheels stand 4.333 below the middle already, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-6.182, -1.277, 2.663), v(0.9411, 0.1788, -0.287), v(0, 1, 0) },
	AileronR = { v(6.182, -1.277, 2.663), v(0.9411, -0.1788, 0.287), v(0, 1, 0) },
	FlaperonL = { v(-3.006, -0.674, 1.694), v(0.9411, 0.1788, -0.287), v(0, 1, 0) },
	FlaperonR = { v(3.006, -0.674, 1.694), v(0.9411, -0.1788, 0.287), v(0, 1, 0) },
	GearMain = { v(0, -2.658, 1.536), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -2.797, -5.322), v(1, 0, 0), v(0, 1, 0) },
	GearSideL = { v(-4.624, -1.155, 4.014), v(1, 0, 0), v(0, 1, 0) },
	GearSideR = { v(4.624, -1.155, 4.014), v(1, 0, 0), v(0, 1, 0) },
	Rudder = { v(0, 0.091, 10.29), v(1, 0, 0), v(0, 0.9806, 0.1961) },
	StabL = { v(-0.419, -0.319, 9.981), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(0.419, -0.319, 9.981), v(1, 0, 0), v(0, 1, 0) },
	VectorBL = { v(-1.352, -1.698, 0.838), v(1, 0, 0), v(0, 1, 0) },
	VectorBR = { v(1.352, -1.698, 0.838), v(1, 0, 0), v(0, 1, 0) },
	VectorFL = { v(-1.658, -1.593, -2.408), v(1, 0, 0), v(0, 1, 0) },
	VectorFR = { v(1.658, -1.593, -2.408), v(1, 0, 0), v(0, 1, 0) },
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
	if (string.match(p.Name, "^Gear") and not string.match(p.Name, "^GearSide")) or -- those stay outside in flight
		string.match(p.Name, "^Door") then
		p:SetAttribute("Wheels", true)
	end
	if p.Name == "Body" then
		p:SetAttribute("ToMiddle", p.CFrame:Inverse())
	end
end

-- the jet that flies
local jet = SS.JetTemplate_A10:Clone()
jet.Name = "JetTemplate_HARRIER"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "HARRIER")
jet:SetAttribute("Rockets", 4)
jet:SetAttribute("Bombs", 2)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, -2, -9.6), v(1.5, 1.5, 5) }, Canopy = { v(0, -0.4, -7.2), v(1.5, 1.7, 3.8) }, Wings = { v(0, -0.85, 1.2), v(15, 0.5, 4.5) },
	Stabilizer = { v(0, -0.8, 10), v(7, 0.4, 2.6) }, PilotSeat = { v(0, -0.9, -6.9), v(2, 1, 2) }, Fin = { v(0, 1.4, 9.6), v(0.4, 3, 3.4) },
	Nozzle = { v(1.25, -1.5, -1.4), v(1.7, 2.6, 9) },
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
for i = 1, 4 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
for i = 1, 2 do -- where the bombs leave
	jet:SetAttribute("Pylon" .. i, jet.Visual["Bomb" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "HARRIER"
show:SetAttribute("Plane", "HARRIER")
show:SetAttribute("Rockets", 4)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 95)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "HARRIER"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.A10[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
