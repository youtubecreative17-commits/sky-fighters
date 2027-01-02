-- Makes the F-117 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_SU25 (no afterburner either): its invisible boxes and forces are used again.
local MODEL, PATCHES = 123927226188767, 104372897228720
local PAINT = { ColorMap = 110244177527496, NormalMap = 99327771250316, RoughnessMap = 101611011984500, MetalnessMap = 99565848999180 }
local DETAIL = { ColorMap = 81386587734588, NormalMap = 74723301606565, RoughnessMap = 78709327611544, MetalnessMap = 126767294608817 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, 1.413, -2.967) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.new(0, -0.93, 0) -- so that the wheels stand 4.333 below the middle, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-7.416, 0, 6.989), v(0.5693, 0, -0.8221), v(0, 1, 0) },
	AileronR = { v(7.416, 0, 6.989), v(0.5693, 0, 0.8221), v(0, 1, 0) },
	FlaperonL = { v(-5.061, 0, 3.587), v(0.5693, 0, -0.8221), v(0, 1, 0) },
	FlaperonR = { v(5.061, 0, 3.587), v(0.5693, 0, 0.8221), v(0, 1, 0) },
	BayL = { v(-0.108, -0.712, -2.652), v(1, 0, 0), v(0, 1, 0) }, -- the doors turn about the z axis
	BayR = { v(0.108, -0.712, -2.652), v(1, 0, 0), v(0, 1, 0) },
	GearMainL = { v(-3.595, -0.524, -0.436), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(3.595, -0.524, -0.436), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -0.524, -10.644), v(1, 0, 0), v(0, 1, 0) },
	RudderL = { v(-1.107, 1.559, 11.971), v(0.7593, 0.6508, 0), v(-0.4602, 0.5369, 0.7071) }, -- the upper part of each fin, as a whole
	RudderR = { v(1.107, 1.559, 11.971), v(0.7593, -0.6508, 0), v(0.4602, 0.5369, 0.7071) },
}
-- so that the rockets leave right and left in turn
local NAMES: { [string]: string } = { Rocket2 = "Rocket3", Rocket3 = "Rocket2" }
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
	for _, start in { "Body", "Wings", "Flaperon", "Aileron", "Rudder", "Door", "BayL", "BayR" } do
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
		p.Name = NAMES[p.Name] or p.Name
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
		local old = SS.JetTemplate_SU25.Visual.Glass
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
local jet = SS.JetTemplate_SU25:Clone()
jet.Name = "JetTemplate_F117"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "F117")
jet:SetAttribute("Rockets", 4)
jet:SetAttribute("Bombs", 2)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, 0.2, -14.5), v(1.6, 1.2, 5) }, Canopy = { v(0, 2.2, -9.8), v(1.6, 1.6, 4) }, Wings = { v(0, 0, 5), v(19, 0.5, 6) },
	Stabilizer = { v(0, 0.6, 6), v(7, 0.6, 5) }, PilotSeat = { v(0, 0.9, -10.2), v(2, 1, 2) }, Fin = { v(0, 2.6, 12), v(3.5, 2, 4) }, -- one box for both fins
	Nozzle = { v(1.5, 0.3, 5), v(2.6, 1.6, 7) },
}
for _, p in jet:GetChildren() do
	local box = if p:IsA("BasePart") and p ~= root then BOXES[p.Name] else nil
	if box then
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

-- the jet of the hangar: closed bays, nothing inside
local show = Instance.new("Model")
show.Name = "F117"
show:SetAttribute("Plane", "F117")
show:SetAttribute("Rockets", 4)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 95)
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
shelf.Name = "F117"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[if p.Name == "EmblemL" then "Emblem" else p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	local on = ({ Emblem = "RudderR", EmblemL = "RudderL" })[p.Name] -- it turns with the fin
	p:SetAttribute("On", on)
	p:SetAttribute("Offset", if on then (show:FindFirstChild(on) :: BasePart).CFrame:Inverse() * p.CFrame else p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
