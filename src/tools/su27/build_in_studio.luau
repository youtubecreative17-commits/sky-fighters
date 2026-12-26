-- Makes the Su-27 of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 88534708608454, 96664318202463
local PAINT = { ColorMap = 80680506873924, NormalMap = 112768401256278, RoughnessMap = 104527196548210, MetalnessMap = 73387793283850 }
local DETAIL = { ColorMap = 105323500716935, NormalMap = 82219973498035, RoughnessMap = 130813065177999, MetalnessMap = 131960673593738 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from geo.py: HINGE, up_fin, the origins of the parts)
local AXES: { [string]: { Vector3 } } = {
	FlaperonL = { v(-3.961, 0.249, 5.492), v(0.9112, 0.0401, -0.41), v(0, 1, 0) },
	FlaperonR = { v(3.961, 0.249, 5.492), v(0.9112, -0.0401, 0.41), v(0, 1, 0) },
	GearMainL = { v(-3.665, -0.349, 2.966), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(3.665, -0.349, 2.966), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -0.524, -7.294), v(1, 0, 0), v(0, 1, 0) },
	RudderL = { v(-3.665, 1.274, 10.545), v(1, 0, 0), v(0, 0.966, 0.2584) },
	RudderR = { v(3.665, 1.274, 10.545), v(1, 0, 0), v(0, 0.966, 0.2584) },
	StabL = { v(-3.944, 0.105, 12.424), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(3.944, 0.105, 12.424), v(1, 0, 0), v(0, 1, 0) },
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
	return name == "Body" or name == "Wings" or string.match(name, "^Flaperon") ~= nil or string.match(name, "^Stab") ~= nil
		or string.match(name, "^Rudder") ~= nil or string.match(name, "^Door") ~= nil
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
jet.Name = "JetTemplate_SU27"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "SU27")
jet:SetAttribute("Rockets", 8)
jet:SetAttribute("Bombs", 0)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, -0.5, -15.4), Canopy = v(0, 0.99, -9.95), Wings = v(0, -0.67, 3.5), Stabilizer = v(0, -0.83, 13.2), PilotSeat = v(0, 0.4, -10.1),
	Fin = v(3.67, 2.9, 10.4), Nozzle = v(2.09, -1.33, 13.6), Flame = v(2.09, -1.33, 18.4),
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
for i = 1, 8 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar, with its rockets
local show = Instance.new("Model")
show.Name = "SU27"
show:SetAttribute("Plane", "SU27")
show:SetAttribute("Rockets", 8)
show:SetAttribute("Bombs", 0)
show:SetAttribute("Health", 100)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	p.Parent = show
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs (the fins stand still, so the emblem is one piece)
local shelf = Instance.new("Folder")
shelf.Name = "SU27"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
