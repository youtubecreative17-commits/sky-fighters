-- Edit-time builder of the aircraft carrier (workspace.World.AircraftCarrier) from
-- ServerStorage.CarrierKit and AirbaseKit. Run: require(module:Clone())()
-- Ship axes: bow = -Z, starboard (island side) = +X, deck top y = DECK, waterline y = 0.
local CollectionService = game:GetService("CollectionService")

local SHIP = CFrame.new(6500, 3, 3000) * CFrame.Angles(0, math.rad(40), 0)
local DECK = 46
local rgb = Color3.fromRGB
local COLORS = {
	Hull = rgb(126, 135, 148), Hull2 = rgb(98, 107, 120), Deck = rgb(52, 56, 64), Deck2 = rgb(72, 77, 86),
	Dark = rgb(30, 33, 38), RedH = rgb(132, 34, 32), Rust = rgb(160, 88, 48), White = rgb(222, 222, 216),
	Yellow = rgb(214, 160, 50), Metal = rgb(120, 126, 132), Glass = rgb(26, 52, 60), Green2 = rgb(70, 220, 120),
}
local SHADOWS = { CV_Hull__Hull = true, CV_Deck__Hull2 = true, CV_Sides__Hull = true, CV_Island__Hull = true, CV_Island__Hull2 = true }

-- x, z, turn (degrees, 0 = nose to the bow); same list as in Blender (x mirrored)
local JETS = {
	{ -62, -84, -25 }, { -62, -46, -25 }, { -62, -8, -25 }, { -62, 146, -25 }, { -62, 186, -25 }, { -62, 226, -25 },
	{ 62, -92, 25 }, { 62, -54, 25 }, { 62, 262, 25 }, { 62, 300, 25 }, { 41, -186, 20 },
}
local TUGS = { { 50, 50, 200 }, { 50, 178, 160 }, { -50, 122, 90 }, { 48, 232, 20 }, { -50, 30, 0 } }

-- invisible walls: x0, x1, y0, y1, z0, z1
local SOLIDS = {
	Deck = {
		{ -82, 82, 42, 46, -104, 310 }, { -70, 68, 42, 46, 310, 363 }, { -64, 64, 42, 46, -160, -104 },
		{ -55, 55, 42, 46, -225, -160 }, { -43, 43, 42, 46, -290, -225 }, { -28, 28, 42, 46, -338, -290 }, { -15, 15, 42, 46, -363, -338 },
	},
	Hull = {
		{ -52, 52, -20, 42, -190, 355 }, { -36, 36, -20, 42, -265, -190 }, { -17, 17, -20, 42, -330, -265 }, { -76, 76, 30, 42, -110, 320 },
	},
	Island = {
		{ 55, 81, 46, 88, 64, 136 }, { 57, 79, 88, 101, 70, 114 }, { 60, 76, 101, 112, 77, 107 }, { 64, 72, 112, 140, 88, 96 },
		{ 59, 77, 46, 100, 149, 167 }, { 60, 72, 46, 68, 174, 186 }, { 67, 77, 46, 82, 231, 241 },
	},
}

return function()
	local world = workspace.World
	local kit = game.ServerStorage.CarrierKit
	local airKit = game.ServerStorage.AirbaseKit
	local old = world:FindFirstChild("AircraftCarrier")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Folder")
	root.Name = "AircraftCarrier"
	root:SetAttribute("ShipCFrame", SHIP)
	root:SetAttribute("DeckHeight", DECK)

	local ship = Instance.new("Model")
	ship.Name = "Ship"
	ship.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- a landmark: always visible
	for _, source in kit:GetChildren() do
		local p = source:Clone()
		local mat = source.Name:match("__(%w+)$")
		p.CFrame = SHIP * source.CFrame
		p.Color = COLORS[mat]
		p.Material = if mat == "Green2" then Enum.Material.Neon else Enum.Material.SmoothPlastic
		p.Reflectance = if mat == "Glass" then 0.15 else 0
		p.Anchored = true
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = SHADOWS[source.Name] == true
		p.CollisionFidelity = Enum.CollisionFidelity.Box
		p.Parent = ship
	end
	for _, b in { { 68, 146.5, 92 }, { 72, 82, 236 } } do
		local lamp = Instance.new("Part")
		lamp.Name = "Beacon"
		lamp.Shape = Enum.PartType.Ball
		lamp.Size = Vector3.new(2, 2, 2)
		lamp.CFrame = SHIP * CFrame.new(b[1], b[2], b[3])
		lamp.Color = rgb(255, 60, 50)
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
	local function place(model: Model, list, height: number)
		for _, e in list do
			local m = model:Clone()
			m:PivotTo(SHIP * CFrame.new(e[1], DECK + height, e[2]) * CFrame.Angles(0, math.rad(e[3]), 0))
			m.Parent = props
		end
	end
	place(airKit.Fighter, JETS, 4.4)
	place(airKit.Tug, TUGS, 0.1)

	ship.Parent = root
	solids.Parent = root
	props.Parent = root
	root.Parent = world
	return #root:GetDescendants()
end
