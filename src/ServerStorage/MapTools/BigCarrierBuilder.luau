-- Edit-time builder of the big aircraft carrier (workspace.World.AircraftCarrier) from
-- ServerStorage.BigCarrierKit and AirbaseKit. Run: require(module:Clone())()
-- Ship axes: bow = -Z, starboard (island side) = +X, deck top y = DECK, waterline y = 0.
-- Blender (x, y, z) = ship (-x, z, y). Deck 1170 x 285 studs, angled landing lane.
local CollectionService = game:GetService("CollectionService")

local SHIP = CFrame.new(6500, 4, 3000) * CFrame.Angles(0, math.rad(40), 0)
local DECK = 66
-- landing lane: centre line from the stern to the port side, half width 40
local LANE_ANGLE = math.atan2(127, 800)
local LANE_START = Vector3.new(20, DECK, 585)
local LANE_LENGTH = 800

-- linear colours, the same as in Blender
local LINEAR = {
	Steel = { 0.31, 0.34, 0.385 }, SteelL = { 0.46, 0.49, 0.52 }, SteelD = { 0.18, 0.2, 0.225 },
	Dark = { 0.025, 0.027, 0.03 }, Glass = { 0.02, 0.055, 0.07 }, White = { 0.72, 0.72, 0.69 }, Yellow = { 0.70, 0.42, 0.04 },
	RedP = { 0.42, 0.03, 0.025 }, Metal = { 0.30, 0.31, 0.32 }, Rubber = { 0.02, 0.02, 0.02 }, Orange = { 0.65, 0.16, 0.02 },
	Green = { 0.04, 0.22, 0.07 }, Purple = { 0.16, 0.04, 0.25 },
	LightW = { 1, 0.93, 0.75 }, LightG = { 0.1, 1, 0.35 }, LightR = { 1, 0.1, 0.06 }, LightB = { 0.15, 0.4, 1 },
}
local COLORS = {}
for name, c in LINEAR do
	COLORS[name] = Color3.new(c[1] ^ (1 / 2.2), c[2] ^ (1 / 2.2), c[3] ^ (1 / 2.2))
end

-- x, z, turn (degrees, 0 = nose to the bow), optional deck height
local JETS = {
	{ -52, -462, 12 }, { -58, -424, 12 }, { -60, -380, 12 }, { -62, -336, 12 }, { 60, -440, -12 }, { 64, -398, -12 }, { 68, -354, -12 }, { 70, -306, -12 },
	{ 112, -190, -100 }, { 110, -85, -80 }, { 112, 255, -90, 27.2 }, { 100, -20, -62 }, { 104, 366, -55 }, { 98, 406, -55 }, { 92, 470, -40 }, { 88, 508, -40 }, { 82, 546, -40 },
	{ -108, 380, 70 }, { -100, 424, 40 }, { -92, 512, 40 }, { -126, 28, 38 }, { -128, 70, 38 }, { -130, 112, 38 },
}

-- invisible walls: x0, x1, y0, y1, z0, z1
local SOLIDS = {
	Deck = {
		{ -42, 42, 61, 66, -585, -540 }, { -62, 62, 61, 66, -540, -470 }, { -73, 73, 61, 66, -470, -380 }, { -81, 81, 61, 66, -380, -262 },
		{ -90, 112, 61, 66, -262, -236 }, { -90, 130, 61, 66, -236, -210 }, { -149, 133, 61, 66, -210, 190 }, { -138, 133, 61, 66, 190, 215 },
		{ -138, 90, 61, 66, 215, 295 }, { -128, 133, 61, 66, 295, 400 }, { -116, 118, 61, 66, 400, 520 }, { -92, 92, 61, 66, 520, 585 },
		{ 91, 133, 22, 27, 216, 294 },
	},
	Hull = {
		{ -32, 32, -20, 61, -550, -480 }, { -60, 60, -20, 61, -480, -400 }, { -80, 80, -20, 61, -400, 560 },
		{ -145, -80, 38, 61, -206, 302 }, { 80, 130, 42, 61, -42, 212 }, { 80, 130, 42, 61, 299, 402 }, { 80, 112, 46, 61, 402, 520 }, { -110, -80, 46, 61, 396, 520 },
	},
	Island = {
		{ 92, 130, 66, 94, 35, 169 }, { 89, 133, 94, 108, 33, 172 }, { 92, 130, 108, 122, 37, 143 }, { 94, 128, 122, 137, 40, 128 }, { 98, 124, 137, 149, 58, 116 },
		{ 98, 124, 107, 152, 136, 160 }, { 79, 98, 112, 126, 102, 134 }, { 106, 116, 149, 180, 83, 93 }, { 109, 113, 180, 206, 86, 90 }, { 101, 121, 149, 176, 51, 63 }, { 92, 130, 149, 166, 94, 116 },
		{ 99, 123, 66, 78, 184, 208 }, { 103, 119, 78, 144, 188, 204 }, { 102, 120, 144, 164, 187, 205 }, { 92, 108, 66, 90, 316, 342 },
	},
}

return function()
	local world = workspace.World
	local kit = game.ServerStorage.BigCarrierKit
	local airKit = game.ServerStorage.AirbaseKit
	local old = world:FindFirstChild("AircraftCarrier")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Folder")
	root.Name = "AircraftCarrier"
	root:SetAttribute("ShipCFrame", SHIP)
	root:SetAttribute("DeckHeight", DECK)
	-- like Airport.RunwayCFrame: centre of the lane, landing direction = -Z
	root:SetAttribute("LaneCFrame", SHIP * CFrame.new(LANE_START) * CFrame.Angles(0, LANE_ANGLE, 0) * CFrame.new(0, 0, -LANE_LENGTH / 2))
	root:SetAttribute("LaneLength", LANE_LENGTH)
	root:SetAttribute("LaneWidth", 80)

	-- big shapes are always present (a landmark), small fittings stream in near the ship
	local ship = Instance.new("Model")
	ship.Name = "Ship"
	ship.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local details = Instance.new("Folder")
	details.Name = "Details"
	local steel = kit.BCMid__Steel:FindFirstChildOfClass("SurfaceAppearance")
	for _, source in kit:GetChildren() do
		local kind = source.Name:sub(1, 2)
		local mat = source.Name:match("__(%w+)$")
		local big = kind == "BC" or kind == "BI"
		local p = source:Clone()
		p.CFrame = SHIP * source.CFrame
		p.Anchored = true
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = big
		p.CollisionFidelity = Enum.CollisionFidelity.Box
		p.RenderFidelity = Enum.RenderFidelity.Precise -- automatic LODs turn portholes and rails into big sheets
		p.Material = if mat:sub(1, 5) == "Light" then Enum.Material.Neon else Enum.Material.SmoothPlastic
		if mat:sub(1, 5) == "Steel" then
			local own = p:FindFirstChildOfClass("SurfaceAppearance")
			if own then
				own:Destroy()
			end
			local look = steel:Clone()
			look.Color = COLORS[mat]
			look.Parent = p
		end
		local look = p:FindFirstChildOfClass("SurfaceAppearance")
		if look then
			look.MetalnessMap = "" -- painted steel
		end
		p.Color = COLORS[mat] or Color3.fromRGB(90, 95, 102)
		p.Reflectance = if mat == "Glass" then 0.2 else 0
		p.Parent = if big then ship else details
	end
	for _, b in { { 111, 206.5, 88 }, { 111, 161.5, 196 } } do
		local lamp = Instance.new("Part")
		lamp.Name = "Beacon"
		lamp.Shape = Enum.PartType.Ball
		lamp.Size = Vector3.new(2.6, 2.6, 2.6)
		lamp.CFrame = SHIP * CFrame.new(b[1], b[2], b[3])
		lamp.Color = Color3.fromRGB(255, 60, 50)
		lamp.Material = Enum.Material.Neon
		lamp.Anchored, lamp.CanCollide, lamp.CanTouch, lamp.CanQuery, lamp.CastShadow = true, false, false, false, false
		lamp.Parent = ship
		CollectionService:AddTag(lamp, "BlinkingBeacon")
	end

	local solids = Instance.new("Model")
	solids.Name = "Collision"
	solids.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	for name, list in SOLIDS do
		for _, s in list do
			local p = Instance.new("Part")
			p.Name = name
			p.Size = Vector3.new(s[2] - s[1], s[4] - s[3], s[6] - s[5])
			p.CFrame = SHIP * CFrame.new((s[1] + s[2]) / 2, (s[3] + s[4]) / 2, (s[5] + s[6]) / 2)
			p.Transparency = 1
			p.CastShadow = false
			p.Anchored = true
			p.Parent = solids
		end
	end

	local props = Instance.new("Folder")
	props.Name = "DeckProps"
	for _, e in JETS do
		local m = airKit.Fighter:Clone()
		m:PivotTo(SHIP * CFrame.new(e[1], (e[4] or DECK) + 4.35, e[2]) * CFrame.Angles(0, math.rad(e[3]), 0))
		m.Parent = props
	end

	ship.Parent = root
	details.Parent = root
	solids.Parent = root
	props.Parent = root
	root.Parent = world
	return #root:GetDescendants()
end
