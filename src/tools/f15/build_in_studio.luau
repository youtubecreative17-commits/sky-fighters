-- Makes the F-15E of the game from the uploaded glb (run once in Studio, Edit, play stopped).
-- Needs ServerStorage.JetTemplate_F14: its invisible boxes, flames and forces are used again.
local MODEL, PATCHES = 115867152792306, 95577443108905
local PAINT = { ColorMap = 135719012560303, NormalMap = 94524488661334, RoughnessMap = 89075208590557, MetalnessMap = 130757564366130 }
local DETAIL = { ColorMap = 133749111100707, NormalMap = 115602510256419, RoughnessMap = 88511093882821, MetalnessMap = 80463200155006 }
local Insert, SS, RS = game:GetService("InsertService"), game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local LOW = Vector3.new(0, 0.93, 0) -- the middle of the jet is that much above the zero of the glb

local v = Vector3.new
-- the hinge of each moving piece: place, x axis, y axis (from model.blend and places.json)
local AXES: { [string]: { Vector3 } } = {
	AileronL = { v(-6.858, 0.885, 6.783), v(0.9425, 0.0207, -0.3336), v(0, 1, 0) },
	AileronR = { v(6.858, 0.885, 6.783), v(0.9425, -0.0207, 0.3336), v(0, 1, 0) },
	FlaperonL = { v(-3.577, 0.957, 6.771), v(0.9998, 0.022, 0), v(0, 1, 0) },
	FlaperonR = { v(3.577, 0.957, 6.771), v(0.9998, -0.022, 0), v(0, 1, 0) },
	GearMainL = { v(-2.059, -0.96, 2.007), v(1, 0, 0), v(0, 1, 0) },
	GearMainR = { v(2.059, -0.96, 2.007), v(1, 0, 0), v(0, 1, 0) },
	GearNose = { v(0, -0.873, -6.875), v(1, 0, 0), v(0, 1, 0) },
	RudderL = { v(-2.967, 1.344, 12.577), v(1, 0, 0), v(0, 0.9785, 0.206) },
	RudderR = { v(2.967, 1.344, 12.577), v(1, 0, 0), v(0, 0.9785, 0.206) },
	StabL = { v(-3.438, 0.227, 13.262), v(1, 0, 0), v(0, 1, 0) },
	StabR = { v(3.438, 0.227, 13.262), v(1, 0, 0), v(0, 1, 0) },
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
jet.Name = "JetTemplate_F15"
for name in jet:GetAttributes() do
	jet:SetAttribute(name, nil)
end
jet:SetAttribute("Plane", "F15")
jet:SetAttribute("Rockets", 10)
jet:SetAttribute("Bombs", 2)
jet.Visual:ClearAllChildren()
local root = jet.PrimaryPart :: BasePart
local BOXES = {
	Nose = v(0, -0.3, -15.2), Canopy = v(0, 1.3, -8.3), Wings = v(0, 0, 2.5), Stabilizer = v(0, -0.7, 13), PilotSeat = v(0, 1.1, -9.6),
	Fin = v(2.97, 2.2, 11.5), Nozzle = v(1.187, -0.7, 12.2), Flame = v(1.187, -0.7, 16.8),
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
for i = 1, 10 do -- where rocket i leaves
	jet:SetAttribute("Rail" .. i, jet.Visual["Rocket" .. i].Position)
end
for i = 1, 2 do
	jet:SetAttribute("Pylon" .. i, jet.Visual["Bomb" .. i].Position)
end
jet.Parent = SS

-- the jet of the hangar
local show = Instance.new("Model")
show.Name = "F15"
show:SetAttribute("Plane", "F15")
show:SetAttribute("Rockets", 10)
show:SetAttribute("Bombs", 2)
show:SetAttribute("Health", 100)
show:SetAttribute("Stand", 4.33)
for _, p in pieces do
	if not string.match(p.Name, "^Rocket") and not string.match(p.Name, "^Bomb") then
		p.Parent = show
	end
end
show.WorldPivot = CFrame.new()
show.Parent = RS.Hangar

-- signs
local shelf = Instance.new("Folder")
shelf.Name = "F15"
Instance.new("Folder", shelf).Name = "Paint"
for _, p in load(PATCHES) do
	local old = RS.JetCosmetics.F14[p.Name]
	p.Material, p.Color, p.CastShadow = old.Material, old.Color, old.CastShadow
	p:SetAttribute("Offset", p.CFrame)
	p.Parent = shelf
end
shelf.Parent = RS.JetCosmetics
