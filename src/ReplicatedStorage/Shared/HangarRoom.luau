--!strict
-- The hangar of the shop: a closed room high above the airfield. Only this client has it, and only
-- while the shop is open. Models: ReplicatedStorage.Hangar (F18 = the jet of today, Shape_* = dark
-- shapes of the jets that come later). Places are studs from the middle of the floor, +Z = to the viewer.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HangarRoom = {}
local ORIGIN = CFrame.new(-1844, 1500, 2562)
HangarRoom.Front = CFrame.new(4, 0, 6) * CFrame.Angles(0, math.pi - 0.75, 0) -- the chosen jet
HangarRoom.Back = { -- one place for every plane in Hangar.PLANES but the chosen one
	CFrame.new(-16, 0, -46) * CFrame.Angles(0, math.pi - 0.6, 0),
	CFrame.new(18, 0, -60) * CFrame.Angles(0, math.pi - 0.6, 0),
	CFrame.new(48, 0, -34) * CFrame.Angles(0, math.pi - 0.9, 0),
	CFrame.new(76, 0, -64) * CFrame.Angles(0, math.pi - 0.7, 0),
	CFrame.new(-56, 0, -62) * CFrame.Angles(0, math.pi - 0.5, 0),
	CFrame.new(-82, 0, -24) * CFrame.Angles(0, math.pi - 0.4, 0),
	CFrame.new(84, 0, -20) * CFrame.Angles(0, math.pi - 0.9, 0),
}
local HALF_X, BACK, FRONT, HIGH = 104, -92, 98, 42
local rgb = Color3.fromRGB
local DARK = rgb(34, 36, 40)
local KEY, FILL, RIM = 0.7, 0.4, 0.4 -- lamps on the chosen jet; brighter ones burn it to white on phones with weak graphics

function HangarRoom.World(place: CFrame): CFrame
	return ORIGIN * place
end

local room: Folder? = nil
local function build(): Folder
	local folder = Instance.new("Folder")
	folder.Name = "HangarRoom"
	local function part(x: number, y: number, z: number, sx: number, sy: number, sz: number, color: Color3, material: Enum.Material): Part
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Size, p.CFrame, p.Color, p.Material = Vector3.new(sx, sy, sz), ORIGIN * CFrame.new(x, y, z), color, material
		p.Parent = folder
		return p
	end
	local plain = Enum.Material.SmoothPlastic
	local steel = rgb(52, 54, 58)
	local deep, middle = FRONT - BACK, (FRONT + BACK) / 2
	part(0, -1, middle, HALF_X * 2, 2, deep, rgb(86, 87, 88), Enum.Material.Concrete).Reflectance = 0.06
	part(0, HIGH + 1, middle, HALF_X * 2, 2, deep, rgb(24, 27, 31), plain)
	part(0, HIGH / 2, BACK - 1, HALF_X * 2, HIGH, 2, steel, plain)
	part(0, HIGH / 2, FRONT + 1, HALF_X * 2, HIGH, 2, steel, plain)
	for _, side in { -1, 1 } do
		part(side * (HALF_X + 1), HIGH / 2, middle, 2, HIGH, deep, steel, plain)
		for z = BACK + 12, FRONT - 10, 27 do
			part(side * (HALF_X - 1.5), HIGH / 2, z, 3, HIGH, 3, DARK, plain)
		end
	end
	for x = -HALF_X + 6, HALF_X - 6, 12 do
		part(x, HIGH / 2, BACK + 0.6, 1.2, HIGH, 1.2, DARK, plain)
	end
	for _, x in { -48, 0, 52 } do
		part(x, 0.03, middle, 0.5, 0.06, deep, rgb(150, 108, 22), plain)
	end
	for _, z in { -70, -44, -18, 8, 34 } do
		part(0, HIGH - 2.5, z, HALF_X * 2, 2.4, 1.6, DARK, plain)
		for _, x in { -66, -22, 22, 66 } do
			part(x, HIGH - 4.2, z, 14, 0.5, 1.8, rgb(255, 240, 210), Enum.Material.Neon)
		end
	end
	-- crates and barrels along the wall: quiet colours, the plane is what should be seen
	local wood, metal = Enum.Material.WoodPlanks, Enum.Material.Metal
	local kinds = { { rgb(104, 90, 70), wood }, { rgb(70, 77, 66), metal }, { rgb(80, 86, 92), metal }, { rgb(88, 78, 64), wood } }
	local function crate(x: number, y: number, sx: number, sy: number, sz: number, kind: number)
		local color, material = kinds[kind][1] :: Color3, kinds[kind][2] :: Enum.Material
		part(x, y + sy / 2, BACK + 8, sx, sy, sz, color, material)
		local rim = color:Lerp(rgb(30, 32, 35), 0.45)
		for _, up in { 0.25, sy - 0.25 } do
			part(x, y + up, BACK + 8, sx + 0.3, 0.5, sz + 0.3, rim, material)
		end
		for _, side in { -1, 1 } do
			part(x + side * (sx / 2 - 0.2), y + sy / 2, BACK + 8 + sz / 2, 0.5, sy, 0.3, rim, material)
		end
	end
	for i = 0, 9 do
		crate(-90 + i * 19 + i % 2 * 4, 0, 8, 4 + i % 3, 6, i % 4 + 1)
	end
	crate(-86, 4, 6, 4, 5, 3)
	for i = 0, 3 do
		for _, band in { { 5, 3, rgb(66, 74, 80) }, { 0.3, 3.2, rgb(44, 48, 52) } } do
			local barrel = part(88 + i % 2 * 4, 2.5, BACK + 20 + i // 2 * 4, band[1] :: number, band[2] :: number, band[2] :: number, band[3] :: Color3, metal)
			barrel.Shape = Enum.PartType.Cylinder
			barrel.CFrame *= CFrame.Angles(0, 0, math.pi / 2)
		end
	end
	local function lamp(place: Vector3, bright: number, angle: number, shadows: boolean)
		local p = part(place.X, HIGH - 4.6, place.Z, 1, 0.4, 1, rgb(255, 240, 210), Enum.Material.Neon)
		p.Transparency = 1
		local light = Instance.new("SpotLight")
		light.Face, light.Range, light.Brightness, light.Angle, light.Shadows, light.Color = Enum.NormalId.Bottom, 60, bright, angle, shadows, rgb(255, 243, 225)
		light.Parent = p
	end
	-- the sun (LOOK) makes the relief and the shadow, these lamps make the chosen jet brighter than the
	-- rest: one from the side of the sun, one opens the dark side, two from behind draw the edges
	local function beam(from: Vector3, at: Vector3, bright: number, angle: number, color: Color3, shadows: boolean)
		local p = part(0, 0, 0, 0.4, 0.4, 0.4, color, plain)
		p.Transparency = 1
		p.CFrame = ORIGIN * CFrame.lookAt(from, at)
		local light = Instance.new("SpotLight")
		light.Face, light.Range, light.Brightness, light.Angle, light.Shadows, light.Color = Enum.NormalId.Front, 60, bright, angle, shadows, color
		light.Parent = p
	end
	local jet = HangarRoom.Front.Position + Vector3.new(0, 4, 0)
	beam(jet + Vector3.new(-24, 26, 20), jet, KEY, 75, rgb(255, 238, 214), true)
	beam(jet + Vector3.new(30, 10, 26), jet, FILL, 80, rgb(196, 214, 240), false)
	beam(jet + Vector3.new(-26, 20, -30), jet, RIM, 70, rgb(214, 228, 255), false)
	beam(jet + Vector3.new(28, 22, -28), jet, RIM, 70, rgb(255, 232, 204), false)
	for _, back in HangarRoom.Back do
		lamp(back.Position + Vector3.new(0, 0, 4), 1.1, 95, false)
	end
	return folder
end

-- a model for the room; place = on the floor
function HangarRoom.Jet(name: string): PVInstance
	local model = ReplicatedStorage:WaitForChild("Hangar"):WaitForChild(name):Clone() :: PVInstance
	model.Parent = room
	return model
end
function HangarRoom.Put(jet: PVInstance, place: CFrame)
	jet:PivotTo(ORIGIN * place * CFrame.new(0, jet:GetAttribute("Stand") :: number, 0))
end

-- Light of the room. The sun shines through the roof (no part of the room has a shadow) from the left
-- above the camera: phones with weak graphics show the relief of the paint only in the light of the sun.
local LOOK: { [string]: any } = {
	ClockTime = 14.75, GeographicLatitude = 52, ColorShift_Top = rgb(20, 12, 0), Brightness = 2.6,
	Ambient = rgb(92, 92, 92), OutdoorAmbient = rgb(92, 92, 92), ExposureCompensation = 0.25, EnvironmentDiffuseScale = 0.12, EnvironmentSpecularScale = 1,
}
local before: { [string]: any } = {}
local off: { Instance } = {}
local haze = 0

-- The room is as high as the clouds. A camera inside them makes the whole picture white, and it
-- stays white, so they are off before the camera comes and on only after it has left.
local function clouds(on: boolean)
	local o = workspace.Terrain:FindFirstChildOfClass("Clouds")
	if o then
		o.Enabled = on
	end
end

function HangarRoom.Open()
	clouds(false)
	room = room or build();
	(room :: Folder).Parent = workspace
	for name, value in LOOK do
		before[name] = (Lighting :: any)[name];
		(Lighting :: any)[name] = value
	end
	for _, o in Lighting:GetChildren() do
		if o:IsA("Atmosphere") then
			haze = o.Density
			o.Density = 0
		elseif (o:IsA("SunRaysEffect") or o:IsA("DepthOfFieldEffect")) and o.Enabled then
			o.Enabled = false
			table.insert(off, o)
		end
	end
end

function HangarRoom.Close()
	if room then
		room.Parent = nil
	end
	for name, value in before do
		(Lighting :: any)[name] = value
	end
	table.clear(before)
	for _, o in off do
		(o :: any).Enabled = true
	end
	table.clear(off)
	local air = Lighting:FindFirstChildOfClass("Atmosphere")
	if air then
		air.Density = haze
	end
	task.delay(0.3, function()
		if room and not room.Parent then
			clouds(true)
		end
	end)
end

return HangarRoom
