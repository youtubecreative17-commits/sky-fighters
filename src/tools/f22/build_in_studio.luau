-- Makes the F-22 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14 (two engines): its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 90476652177404, 81437909102229
local PAINT = { ColorMap = 97860340432113, NormalMap = 84617806712896, RoughnessMap = 118629448233224, MetalnessMap = 79871370516240 }
local DETAIL = { ColorMap = 100757279829275, NormalMap = 82247119659328, RoughnessMap = 92751299597813, MetalnessMap = 138772629313317 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- Other names in the game: the doors Bay2 of the Su-57 open the other way; a piece called Nozzle would get
-- narrower as a whole (JetParts), here only the flaps move; the rockets leave right and left in turn.
local NAMES: { [string]: string } = {
	Bay2L = "BayMidL", Bay2R = "BayMidR", NozzleL = "DuctL", NozzleR = "DuctR",
	Rocket2 = "Rocket3", Rocket3 = "Rocket5", Rocket4 = "Rocket2", Rocket5 = "Rocket4",
}
-- the hinge of each moving piece: place and the axis it turns around (from places.json)
type Axis = { at: Vector3, x: Vector3?, y: Vector3?, z: Vector3? }
local AXES: { [string]: Axis } = {
	AileronL = { at = v(-7.896, 0.099, 6.504), x = v(0.9623, 0.0385, 0.2694) },
	AileronR = { at = v(7.896, 0.099, 6.504), x = v(0.9623, -0.0385, -0.2694) },
	Bay1L = { at = v(-1.85, -1.462, -2.356), x = v(1, 0, 0) },
	Bay1R = { at = v(1.85, -1.462, -2.356), x = v(1, 0, 0) },
	BayMidL = { at = v(-0.175, -1.462, -2.356), x = v(1, 0, 0) },
	BayMidR = { at = v(0.175, -1.462, -2.356), x = v(1, 0, 0) },
	BaySideL = { at = v(-3.601, -0.22, -2.399), z = v(-0.0307, -0.039, 0.9988) },
	BaySideR = { at = v(3.601, -0.22, -2.399), z = v(0.0307, -0.039, 0.9988) },
	FlaperonL = { at = v(-3.909, 0.259, 6.744), x = v(0.9694, 0.0388, 0.2424) },
	FlaperonR = { at = v(3.909, 0.259, 6.744), x = v(0.9694, -0.0388, -0.2424) },
	GearMainL = { at = v(-2.53, -0.995, 2.007), x = v(1, 0, 0) },
	GearMainR = { at = v(2.53, -0.995, 2.007), x = v(1, 0, 0) },
	GearNose = { at = v(0, -1.396, -9.039), x = v(1, 0, 0) },
	NozLowL = { at = v(-1.134, -0.637, 7.556), x = v(1, 0, 0) },
	NozLowR = { at = v(1.134, -0.637, 7.556), x = v(1, 0, 0) },
	NozUpL = { at = v(-1.134, 0.759, 7.556), x = v(1, 0, 0) },
	NozUpR = { at = v(1.134, 0.759, 7.556), x = v(1, 0, 0) },
	RudderL = { at = v(-2.775, 1.104, 9.584), y = v(-0.4359, 0.8198, -0.3714) },
	RudderR = { at = v(2.775, 1.104, 9.584), y = v(0.4359, 0.8198, -0.3714) },
	StabL = { at = v(-3.612, 0.262, 11.081), x = v(1, 0, 0) },
	StabR = { at = v(3.612, 0.262, 11.081), x = v(1, 0, 0) },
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
	for _, start in { "Body", "Wings", "Flaperon", "Aileron", "Stab", "Rudder", "Door", "Bay1", "BayMid", "BaySide" } do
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
		p.CFrame = CFrame.Angles(0, math.pi, 0) * p.CFrame - LOW
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = true, false, false, false, true
		p.Material, p.Color, p.TextureID = Enum.Material.Plastic, Color3.new(1, 1, 1), ""
		p.Parent = nil
	end
	got:Destroy()
	return list
end

local function hinge(axis: Axis): CFrame
	local at = axis.at - LOW
	if axis.z then -- a door along the jet
		local z = axis.z.Unit
		return CFrame.fromMatrix(at, Vector3.yAxis:Cross(z).Unit, z:Cross(Vector3.yAxis:Cross(z)).Unit, z)
	elseif axis.y then -- a rudder
		local y = axis.y.Unit
		local x = (Vector3.xAxis - y * y.X).Unit
		return CFrame.fromMatrix(at, x, y)
	end
	local x = (axis.x :: Vector3).Unit
	return CFrame.fromMatrix(at, x, (Vector3.yAxis - x * x.Y).Unit)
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
jet.Name = "JetTemplate_F22"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "F22")
jet:SetAttribute("Rockets", 12)
jet:SetAttribute("Bombs", 0)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, -0.75, -15.3), Canopy = v(0, 0.9, -11), Wings = v(0, -0.7, 3.5), Stabilizer = v(0, -0.67, 11.2), PilotSeat = v(0, 0.6, -11),
	Fin = v(3.7, 1.9, 7.9), Nozzle = v(1.134, -0.87, 8.8), Flame = v(1.134, -0.87, 13.6),
}
for _, p in jet:GetChildren() do
	local at = if p:IsA("BasePart") and p ~= root then BOXES[p.Name] else nil
	if at then
		p.CFrame = CFrame.new(if p.Position.X < -0.1 then at * v(-1, 1, 1) else at) * p.CFrame.Rotation
		if p.Name == "Flame" then
			p.Size = v(1.75, 0.95, 7) -- flat, as the nozzle
		end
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
for i = 1, 12 do -- where rocket i leaves; the 8 places are used again
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. (i - 1) % 8 + 1].Position)
end
jet.Parent = SS

-- the jet of the hangar: closed bays, nothing inside
local show = Instance.new("Model")
show.Name = "F22"
show:SetAttribute("Plane", "F22")
show:SetAttribute("Rockets", 12)
show:SetAttribute("Bombs", 0)
show:SetAttribute("Health", 110)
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
shelf.Name = "F22"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
