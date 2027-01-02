-- Makes the Tornado of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 133222990628005, 128118611969682
local PAINT = { ColorMap = 117103043195556, NormalMap = 118610147663491, RoughnessMap = 110116493724411, MetalnessMap = 91496567820534 }
local DETAIL = { ColorMap = 139266090753209, NormalMap = 110504284427596, RoughnessMap = 70558709956683, MetalnessMap = 108771059209026 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local BODY = Vector3.new(0, 2.713, -0.886) -- middle of the piece Body, as places.py prints it
local DOWN = Vector3.new(0, -0.93, 0) -- so that the wheels stand 4.333 below the middle, as on every jet of the game
local LOW = Vector3.zero -- how far the zero of the glb is off; worked out from Body below

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	FlaperonL = { v(-4.223, 0.876, 2.795), v(0.9664, 0.0213, -0.2563), v(0, 1, 0) },
	FlaperonR = { v(4.223, 0.876, 2.795), v(0.9664, -0.0213, 0.2563), v(0, 1, 0) },
	GearMainL = { v(-1.745, -0.89, 1.431), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(1.745, -0.89, 1.431), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -1.239, -7.678), v(1, 0, 0), v(0, 1, 0) },
	PodL = { v(-8.463, 0.782, 2.967), v(1, 0, 0), v(0, 1, 0) },
	PodR = { v(8.463, 0.782, 2.967), v(1, 0, 0), v(0, 1, 0) },
	PylonL = { v(-5.322, 0.852, 1.745), v(1, 0, 0), v(0, 1, 0) },
	PylonR = { v(5.322, 0.852, 1.745), v(1, 0, 0), v(0, 1, 0) },
	Rudder = { v(0, 2.286, 8.832), v(1, 0, 0), v(0, 0.8181, 0.5751) },
	StabL = { v(-1.78, 0.262, 7.765), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(1.78, 0.262, 7.765), v(1, 0, 0), v(0, 1, 0) },
	WingL = { v(-3.577, 0.89, 0.436), v(1, 0, 0), v(0, 1, 0) },
	WingR = { v(3.577, 0.89, 0.436), v(1, 0, 0), v(0, 1, 0) },
}
-- what hangs on the swing wing: it goes along when the wing turns (JetParts turns the pylons back, so that they look forward)
local ON: { [string]: string } = {
	FlaperonL = "WingL", PylonL = "WingL", PodL = "WingL", Rocket2 = "PylonL", Rocket4 = "PylonL",
	FlaperonR = "WingR", PylonR = "WingR", PodR = "WingR", Rocket1 = "PylonR", Rocket3 = "PylonR",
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
	for _, start in { "Body", "Wing", "Flaperon", "Stab", "Rudder", "Pylon", "Pod", "Door" } do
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
jet.Name = "JetTemplate_TORNADO"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "TORNADO")
jet:SetAttribute("Rockets", 4)
jet:SetAttribute("Bombs", 4)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES: { [string]: { Vector3 } } = { -- place, size
	Nose = { v(0, -0.5, -11.6), v(1.6, 1.6, 5) }, Canopy = { v(0, 1.4, -7.2), v(1.5, 1.6, 5) }, Wings = { v(0, 0.85, 1.6), v(18, 0.5, 5) }, -- about the folded span
	Stabilizer = { v(0, 0.1, 7.3), v(10, 0.4, 3.5) }, PilotSeat = { v(0, 0.5, -7.6), v(2, 1, 2) }, Fin = { v(0, 4.4, 9), v(0.4, 5, 4) },
	Nozzle = { v(0.873, 0.75, 8.9), v(3, 1.7, 1.7) }, Flame = { v(0.873, 0.75, 13), v(1.3, 1.3, 6) },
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
local mine: { [string]: BasePart } = {}
for _, from in pieces do
	local p = from:Clone()
	p.Anchored = false
	p.Parent = jet.Visual
	mine[p.Name] = p :: BasePart
end
for name, p in mine do
	local axis, base = AXES[name], if ON[name] then mine[ON[name]] else root
	if axis then
		local frame = CFrame.fromMatrix(axis[1] + DOWN, axis[2], axis[3]):Orthonormalize()
		local m = Instance.new("Motor6D")
		m.Name, m.Part0, m.Part1 = "Hinge", base, p
		m.C0, m.C1 = base.CFrame:Inverse() * frame, p.CFrame:Inverse() * frame
		m.Parent = p
	else
		local w = Instance.new("WeldConstraint")
		w.Part0, w.Part1 = base, p
		w.Parent = p
	end
end
for i = 1, 4 do -- where rocket i leaves: its place when the wings are half back
	local p = mine["Rocket" .. i].Position
	jet:SetAttribute("Rail" .. i, p + v(-0.58 * math.sign(p.X), 0, 0.54))
end
for i = 1, 4 do -- where the bombs leave
	jet:SetAttribute("Pylon" .. i, jet.Visual["Bomb" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "TORNADO"
show:SetAttribute("Plane", "TORNADO")
show:SetAttribute("Rockets", 4)
show:SetAttribute("Bombs", 4)
show:SetAttribute("Health", 125)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "TORNADO"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p.CFrame += DOWN - LOW
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
