-- Makes the F-4 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 91507981197087, 111942484512487
local PAINT = { ColorMap = 74043637725458, NormalMap = 75232152607650, RoughnessMap = 74031540946097, MetalnessMap = 98103861013879 }
local DETAIL = { ColorMap = 103081965827014, NormalMap = 81447791885176, RoughnessMap = 123927646502965, MetalnessMap = 96769462393213 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, 1.778, -0.836) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.new(0, -0.93, 0) -- so that the wheels stand 4.333 below the middle, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-4.572, -0.681, 4.616), v(0.951, 0, -0.3091), v(0, 1, 0) },
	AileronR = { v(4.572, -0.681, 4.616), v(0.951, 0, 0.3091), v(0, 1, 0) },
	FlaperonL = { v(-2.269, -0.681, 3.867), v(0.951, 0, -0.3091), v(0, 1, 0) },
	FlaperonR = { v(2.269, -0.681, 3.867), v(0.951, 0, 0.3091), v(0, 1, 0) },
	GearMainL = { v(-4.223, -0.82, 2.269), v(0, 0, 1), v(0, 1, 0) }, -- the main legs fold sideways, inwards
	GearMainR = { v(4.223, -0.82, 2.269), v(0, 0, 1), v(0, 1, 0) },
	GearNose = { v(0, -1.134, -10.121), v(1, 0, 0), v(0, 1, 0) },
	Rudder = { v(0, 2.426, 13.168), v(1, 0, 0), v(0, 0.8662, 0.4998) },
	StabL = { v(-0.524, 1.169, 13.524), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(0.524, 1.169, 13.524), v(1, 0, 0), v(0, 1, 0) },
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
jet.Name = "JetTemplate_F4"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "F4")
jet:SetAttribute("Rockets", 8)
jet:SetAttribute("Bombs", 2)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, -0.2, -13.3), v(1.7, 1.7, 6) }, Canopy = { v(0, 1.6, -7.8), v(1.5, 1.6, 6) }, Wings = { v(0, -0.6, 2.5), v(18, 0.5, 6) },
	Stabilizer = { v(0, 0.4, 13.5), v(7.5, 0.8, 3) }, PilotSeat = { v(0, 1, -8.5), v(2, 1, 2) }, Fin = { v(0, 3.6, 13.3), v(0.4, 3.4, 4) },
	Nozzle = { v(1.021, -0.576, 8.4), v(3, 1.6, 1.6) }, Flame = { v(1.021, -0.576, 12.5), v(1.3, 1.3, 6) },
}
local fin = false
for _, p in jet:GetChildren() do
	local box = if p:IsA("BasePart") and p ~= root then BOXES[p.Name] else nil
	if box then
		if p.Name == "Fin" then -- the F-14 has two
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
for i = 1, 8 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
for i = 1, 2 do -- where the bombs leave
	jet:SetAttribute("Pylon" .. i, jet.Visual["Bomb" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "F4"
show:SetAttribute("Plane", "F4")
show:SetAttribute("Rockets", 8)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 115)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "F4"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
