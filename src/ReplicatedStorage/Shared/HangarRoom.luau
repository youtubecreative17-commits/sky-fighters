--!strict
-- The hangar of the shop: a closed room high above the airfield. Only this client has it, and only
-- while the shop is open. Models: ReplicatedStorage.Hangar, one for
-- every plane that can be bought. Places are studs from the middle of the floor, +Z = to the viewer.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HangarRoom = {}
local ORIGIN = CFrame.new(-1844, 1500, 2562)
HangarRoom.Front = CFrame.new(4, 0, 6) * CFrame.Angles(0, math.pi - 0.75, 0) -- the chosen jet
HangarRoom.Below = CFrame.new(0, -26, -70) -- the others wait under the floor: their pictures load, nobody sees them
local HALF_X, BACK, FRONT, HIGH = 104, -92, 98, 42
local rgb = Color3.fromRGB
local DARK = rgb(17, 18, 20)
local KEY, FILL, RIM = 0.7, 0.75, 0.4 -- lamps on the chosen jet; brighter ones burn it to white on phones with weak graphics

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
	local steel = rgb(31, 33, 36)
	local deep, middle = FRONT - BACK, (FRONT + BACK) / 2
	part(0, -1, middle, HALF_X * 2, 2, deep, rgb(58, 59, 62), Enum.Material.Concrete).Reflectance = 0.1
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
	for _, z in { -60, 44 } do
		part(0, 0.03, z, HALF_X * 2, 0.06, 0.7, rgb(150, 108, 22), plain)
	end
	-- Tall lamps on the walls. The floor of Roblox mirrors nothing but the sky, so from every lamp a soft
	-- pale streak lies on the floor towards the camera, where a glossy floor would show its reflection
	local tube, glow = rgb(222, 212, 196), ColorSequence.new(rgb(255, 232, 200))
	local eye = Vector3.new(2, 0.05, 36)
	local function tall(x: number, z: number)
		part(x, 21, z, 0.7, 30, 0.7, tube, Enum.Material.Neon)
		local lamp = Vector3.new(x, 0.05, z)
		if (eye - lamp).Magnitude < 60 then
			return
		end
		local out = (eye - lamp).Unit
		local streak = part(x, 0.05, z, 1, 0.02, 1, tube, plain)
		streak.Transparency = 1
		local ends = {}
		for i, far in { 1, 0.85 * (eye - lamp).Magnitude } do
			local a = Instance.new("Attachment")
			a.CFrame = CFrame.fromMatrix(out * far, out, Vector3.yAxis:Cross(out), Vector3.yAxis)
			a.Parent = streak
			ends[i] = a
		end
		for _, wide in { 1, 2, 3.4, 5 } do -- one over another, so the edges are soft
			local beam = Instance.new("Beam")
			beam.Attachment0, beam.Attachment1, beam.Width0, beam.Width1, beam.Segments = ends[1], ends[2], 1.6 * wide, 0.7 * wide, 1
			beam.Color, beam.LightEmission, beam.LightInfluence = glow, 1, 0
			beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.93), NumberSequenceKeypoint.new(0.4, 0.92), NumberSequenceKeypoint.new(1, 1) })
			beam.Parent = streak
		end
	end
	for x = -84, 84, 24 do
		tall(x, BACK + 1.6)
	end
	for _, side in { -1, 1 } do
		for z = BACK + 26, FRONT - 20, 27 do
			tall(side * (HALF_X - 0.6), z)
		end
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
	ClockTime = 14.75, GeographicLatitude = 52, ColorShift_Top = rgb(34, 22, 4), Brightness = 3,
	Ambient = rgb(128, 122, 114), OutdoorAmbient = rgb(128, 122, 114), ExposureCompensation = 0.25, EnvironmentDiffuseScale = 0.12, EnvironmentSpecularScale = 0.45,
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
