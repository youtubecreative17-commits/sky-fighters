-- Edit-time builder of the airbase (workspace.World.Airport) from ServerStorage.AirbaseKit.
-- Local axes: x = across (+ south-east), -z = along the runway to the north-east.
-- Model fronts look along -Z. Usage: require(AirbaseBuilder:Clone())()
local CollectionService = game:GetService("CollectionService")

return function()
	local kit = game.ServerStorage.AirbaseKit
	local air = workspace.World.Airport
	air:ClearAllChildren()
	local Y = 44 -- terrain surface of the plateau
	local BASE = CFrame.new(-4300, Y, 3300) * CFrame.Angles(0, -math.rad(30), 0)
	air:SetAttribute("RunwayCFrame", BASE * CFrame.new(130, 1.1, 0))
	air:SetAttribute("RunwayLength", 2800)
	air:SetAttribute("RunwayWidth", 130)
	local rng = Random.new(5)
	local C = Color3.fromRGB
	local M = Enum.Material
	local count = 0

	local function group(name)
		local m = Instance.new("Model")
		m.Name = name
		m.Parent = air
		return m
	end
	local ground, marks, lights = group("Ground"), group("Markings"), group("Lights")

	-- flat part: centre x, z, size, height of its top above the terrain
	local function slab(parent, name, x, z, sx, sz, top, color, material, yaw, collide)
		local p = Instance.new("Part")
		p.Name = name
		p.Anchored = true
		local th = if collide == false then 0.3 else top + 2
		p.Size = Vector3.new(sx, th, sz)
		p.CFrame = BASE * CFrame.new(x, top - th / 2, z) * CFrame.Angles(0, yaw or 0, 0)
		p.Color = color
		p.Material = material
		p.CanCollide = collide ~= false
		p.CanQuery = collide ~= false
		p.CanTouch = collide ~= false
		p.CastShadow = false
		p.TopSurface = Enum.SurfaceType.Smooth
		p.Parent = parent
		count += 1
		return p
	end
	local ASPHALT, ASPHALT2, CONC, CONC2 = C(34, 34, 35), C(47, 47, 47), C(112, 108, 98), C(96, 93, 85)
	local WHITE, YELLOW = C(232, 232, 226), C(222, 168, 46)
	local RX, HALF, RW = 130, 1400, 130

	-- ===== ground =====
	for _, z in ipairs({ -700, 700 }) do
		slab(ground, "Shoulder", RX, z, RW + 34, HALF + 40, 0.5, CONC2, M.Concrete)
		slab(ground, "Runway", RX, z, RW, HALF, 1.1, ASPHALT, M.Asphalt)
	end
	local TX = -70 -- parallel taxiway
	for _, z in ipairs({ -625, 625 }) do
		slab(ground, "Taxiway", TX, z, 56, 1250, 0.8, ASPHALT2, M.Asphalt)
	end
	local links = { -1222, -430, 430, 1222 }
	for _, z in ipairs(links) do
		slab(ground, "TaxiLink", -2, z, 140, 60, 0.8, ASPHALT2, M.Asphalt)
	end
	slab(ground, "Apron", -270, -120, 344, 1420, 0.5, CONC, M.Concrete)
	slab(ground, "HangarPad", -512, -400, 140, 760, 0.3, CONC2, M.Concrete)
	slab(ground, "HQPad", -512, 110, 140, 250, 0.3, CONC2, M.Concrete)
	slab(ground, "RadarPad", -540, 330, 110, 110, 0.4, CONC2, M.Concrete)
	slab(ground, "FuelPad", -500, 520, 190, 190, 0.4, CONC2, M.Concrete)
	-- roads
	slab(ground, "Road", -420, 690, 26, 260, 0.6, ASPHALT2, M.Asphalt)
	slab(ground, "Road", -262, 600, 300, 26, 0.6, ASPHALT2, M.Asphalt)
	for _, z in ipairs({ -575, 575 }) do
		slab(ground, "Road", 300, z, 28, 1150, 0.6, ASPHALT2, M.Asphalt)
	end
	slab(ground, "GateRoad", 480, 320, 334, 28, 0.6, ASPHALT2, M.Asphalt)
	for _, z in ipairs({ -620, -180 }) do
		slab(ground, "Road", 455, z, 284, 22, 0.6, ASPHALT2, M.Asphalt)
	end
	slab(ground, "MotorPool", 440, -20, 200, 170, 0.5, CONC2, M.Concrete)

	-- ===== markings =====
	local top = 1.35
	local function mark(x, z, sx, sz, color, yaw, h)
		return slab(marks, "Mark", x, z, sx, sz, h or top, color or WHITE, M.SmoothPlastic, yaw, false)
	end
	for _, s in ipairs({ -1, 1 }) do
		for i = 0, 5 do -- threshold bars
			for _, side in ipairs({ -1, 1 }) do
				mark(RX + side * (9 + i * 9), s * 1345, 5, 74)
			end
		end
		for _, side in ipairs({ -1, 1 }) do
			mark(RX + side * 22, s * 940, 13, 80) -- aiming point
			for k, z in ipairs({ 1120, 1030, 830 }) do
				for i = 0, 3 - k do
					mark(RX + side * (18 + i * 8), s * z, 4, 44)
				end
			end
		end
		mark(RX, s * 1396, RW - 4, 5)
	end
	for z = -1140, 1140, 76 do
		mark(RX, z, 2.4, 44)
	end
	for _, side in ipairs({ -1, 1 }) do
		for _, z in ipairs({ -700, 700 }) do
			mark(RX + side * 61, z, 2.2, 1396)
		end
	end
	-- big numbers from bars: readable for a pilot who lands from that end
	local DIGITS = {
		["2"] = { "top", "mid", "bot", "tr", "bl" }, ["7"] = { "top", "tr", "br" },
		["0"] = { "top", "bot", "tl", "tr", "bl", "br" }, ["9"] = { "top", "mid", "bot", "tl", "tr", "br" },
	}
	local function digit(ch, cx, cz, dir) -- dir = 1: the reader looks along -z
		local W, H, t = 20, 46, 5
		local seg = {
			top = { 0, -H / 2 + t / 2, W, t }, mid = { 0, 0, W, t }, bot = { 0, H / 2 - t / 2, W, t },
			tl = { -W / 2 + t / 2, -H / 4, t, H / 2 }, tr = { W / 2 - t / 2, -H / 4, t, H / 2 },
			bl = { -W / 2 + t / 2, H / 4, t, H / 2 }, br = { W / 2 - t / 2, H / 4, t, H / 2 },
		}
		for _, n in ipairs(DIGITS[ch]) do
			local q = seg[n]
			mark(cx + q[1] * dir, cz + q[2] * dir, q[3], q[4])
		end
	end
	digit("2", RX - 15, 1262, 1)
	digit("7", RX + 15, 1262, 1)
	digit("0", RX + 15, -1262, -1)
	digit("9", RX - 15, -1262, -1)
	-- taxi lines
	for _, z in ipairs({ -622, 622 }) do
		mark(TX, z, 1.6, 1244, YELLOW, 0, 1.05)
	end
	-- apron: slab joints, darker repaired slabs, taxi lane and red no-go line in front of the hangars
	local JOINT = C(78, 75, 69)
	for z = -770, 530, 60 do
		mark(-270, z, 342, 0.9, JOINT, 0, 0.7)
	end
	for x = -385, -145, 60 do
		mark(x, -120, 0.9, 1418, JOINT, 0, 0.7)
	end
	for _ = 1, 26 do
		local ix, iz = rng:NextInteger(0, 4), rng:NextInteger(0, 21)
		local k = rng:NextInteger(-10, 6)
		mark(-355 + ix * 60, -740 + iz * 60, 58.4, 58.4, C(104 + k, 100 + k, 91 + k), 0, 0.62).Material = M.Concrete
	end
	mark(-128, -120, 1.6, 1400, YELLOW, 0, 0.82)
	mark(-415, -420, 1.4, 700, C(190, 60, 48), 0, 0.82)
	for _, z in ipairs({ -690, -510, -330, -150 }) do
		mark(-290, z, 320, 1.4, YELLOW, 0, 0.84)
	end
	for _, z in ipairs(links) do
		mark(-4, z, 128, 1.6, YELLOW, 0, 1.06)
		mark(56, z, 2, 54, YELLOW, 0, 1.07) -- hold line
		mark(51, z, 2, 54, YELLOW, 0, 1.07)
	end
	for z = -1090, 1090, 60 do
		mark(300, z, 1, 24, WHITE, 0, 0.85)
	end
	for x = 340, 600, 50 do
		mark(x, 320, 20, 1, WHITE, 0, 0.85)
	end

	-- ===== models =====
	local function place(parent, name, x, z, yawDeg, y, scale)
		local src = kit[name]
		local cf = BASE * CFrame.new(x, y or 0.3, z) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
		local m = Instance.new("Model")
		m.Name = name
		for _, p in ipairs(src:GetChildren()) do
			local q = p:Clone()
			local s = scale or 1
			if s ~= 1 then
				q.Size *= s
			end
			q.CFrame = cf * (CFrame.new(p.CFrame.Position * s) * p.CFrame.Rotation)
			q.Parent = m
			count += 1
		end
		m.WorldPivot = cf
		m.Parent = parent
		return m
	end
	-- yaw: 0 = front to the north-east, -90 = front to +x (towards the runway from the west side), 90 = to -x
	local main, east, fuel, guard, cars, props, jets = group("MainBuildings"), group("EastBuildings"), group("FuelArea"), group("Perimeter"), group("Vehicles"), group("Props"), group("ParkedJets")
	local hangarZ = { -690, -510, -330, -150 }
	for _, z in ipairs(hangarZ) do
		place(main, "Hangar", -505, z, -90, 0.3)
	end
	place(main, "HQ", -525, 60, -90)
	place(main, "Tower", -485, 190, -90, 0.3, 1.12)
	place(main, "Radome", -545, 330, -90, 0.4)
	place(main, "RadarBase", -490, 290, 0, 0.5, 1.2)
	local dish = place(main, "RadarDish", -490, 290, 0, 0.5 + 14.2 * 1.2, 1.2)
	dish.Name = "RadarDish"
	CollectionService:AddTag(dish, "SpinningRadar")
	for _, x in ipairs({ -550, -490, -430 }) do
		for _, z in ipairs({ 485, 550 }) do
			place(fuel, "FuelTank", x - 10, z, 0, 0.4)
		end
	end
	slab(fuel, "Dike", -500, 428, 190, 3, 5, CONC, M.Concrete)
	slab(fuel, "Dike", -500, 612, 190, 3, 5, CONC, M.Concrete)
	slab(fuel, "Dike", -594, 520, 3, 187, 5, CONC, M.Concrete)
	place(fuel, "Barracks", -500, 690, -90)
	place(fuel, "Barracks", -500, 775, -90)
	-- east side: small military buildings in blocks
	for _, b in ipairs({
		{ 372, -585, 0 }, { 462, -585, 0 }, { 552, -585, 0 }, { 372, -660, 180 }, { 462, -660, 180 }, { 552, -660, 180 },
		{ 372, -145, 180 }, { 462, -220, 180 }, { 552, -220, 180 }, { 372, -220, 180 },
		{ 372, 150, 90 }, { 372, 235, 90 }, { 470, 150, 90 }, { 470, 235, 90 },
		{ 372, 430, 90 }, { 372, 520, 90 }, { 470, 430, 90 }, { 470, 520, 90 },
	}) do
		if not (b[1] == 372 and b[2] == -145) then
			place(east, "Barracks", b[1], b[2], b[3], 0)
		end
	end
	place(east, "HQ", 420, -390, 90, 0)
	place(east, "Flag", 350, -390, 90, 0)
	place(main, "Flag", -452, 30, -90, 0.5)
	place(main, "Flag", -452, 90, -90, 0.5)
	place(props, "Windsock", 30, 1180, 20, 0)
	place(props, "Windsock", 232, -1180, 200, 0)

	-- ===== perimeter =====
	local FX, FZ = 622, 1500
	for z = -FZ + 20, FZ - 20, 40 do
		place(guard, "Fence", -FX, z, 90, 0)
		if math.abs(z - 320) > 22 then
			place(guard, "Fence", FX, z, -90, 0)
		end
	end
	for x = -FX + 22, FX - 20, 40 do
		if math.abs(x - RX) > 110 then -- open in line with the runway
			place(guard, "Fence", x, -FZ, 0, 0)
			place(guard, "Fence", x, FZ, 180, 0)
		end
	end
	for _, t in ipairs({ { -596, -1470 }, { 596, -1470 }, { -596, 1470 }, { 596, 1470 }, { 596, -800 }, { 596, 800 }, { -596, 900 }, { -596, -900 }, { 590, 266 }, { 590, 372 } }) do
		place(guard, "GuardTower", t[1], t[2], if t[1] > 0 then -90 else 90, 0)
	end
	place(guard, "Checkpoint", 566, 293, 180, 0.3)
	place(guard, "Barrier", 606, 302, 90, 0.5)

	-- ===== parked jets =====
	local jetY = 0.5 + 4.35
	for i = 0, 6 do
		local z = -700 + i * 92
		place(jets, "Fighter", -215, z, -62, jetY, 1)
		mark(-215, z, 60, 1.2, YELLOW, math.rad(-62 + 90), 0.8)
		mark(-150, z - 33, 104, 1.2, YELLOW, math.rad(-62 + 90), 0.8)
	end
	for _, z in ipairs({ -10, 60, 130, 290, 360 }) do
		place(jets, "Fighter", -235, z, -62, jetY, 1)
	end
	place(jets, "Fighter", -500, hangarZ[1], -90, 0.3 + 4.35, 1)
	place(jets, "Fighter", -490, hangarZ[2] - 22, -90, 0.3 + 4.35, 1)
	place(jets, "Fighter", -490, hangarZ[2] + 22, -90, 0.3 + 4.35, 1)
	place(jets, "Fighter", -505, hangarZ[4], -90, 0.3 + 4.35, 1)
	place(jets, "Fighter", TX, 760, 0, 0.8 + 4.35, 1) -- taxiing

	-- ===== vehicles =====
	local V = 1.15
	place(cars, "Tanker", -262, -560, -20, 0.5, V)
	place(cars, "Tanker", -448, 470, 0, 0.5, V)
	place(cars, "Tanker", -424, 640, 180, 0.6, V)
	place(cars, "Tug", -258, -700, -62, 0.5, V)
	place(cars, "Tug", -420, -330, -90, 0.5, V)
	place(cars, "Tug", -300, 120, 30, 0.5, V)
	place(cars, "Jeep", -430, 20, 0, 0.5, V)
	place(cars, "Jeep", -430, 112, 180, 0.5, V)
	place(cars, "Jeep", 306, 560, 0, 0.6, V)
	place(cars, "Jeep", 540, 327, 90, 0.6, V)
	for i = 0, 5 do
		place(cars, "Truck", 366 + i * 22, -72, 180, 0.5, V)
	end
	for i = 0, 4 do
		place(cars, "Jeep", 370 + i * 18, 36, 0, 0.5, V)
	end
	place(cars, "Truck", 293, -260, 180, 0.6, V)
	place(cars, "Truck", 293, -310, 180, 0.6, V)

	-- ===== crates and barrels =====
	local function pile(x, z, n, y)
		for i = 1, n do
			local px, pz = x + ((i - 1) % 3) * 5.8 + rng:NextNumber(-0.5, 0.5), z + ((i - 1) // 3) * 6 + rng:NextNumber(-0.5, 0.5)
			place(props, "Crate", px, pz, rng:NextNumber(-8, 8), y)
			if rng:NextNumber() < 0.35 then
				place(props, "Crate", px, pz, rng:NextNumber(-14, 14), y + 5, 0.9)
			end
		end
	end
	local function barrels(x, z, n, y)
		for i = 1, n do
			place(props, "Barrel", x + ((i - 1) % 4) * 3.1, z + ((i - 1) // 4) * 3.1, 0, y)
		end
	end
	pile(-432, -602, 6, 0.5)
	pile(-432, -244, 5, 0.5)
	pile(-436, -66, 4, 0.5)
	pile(500, -60, 8, 0.5)
	pile(505, 10, 6, 0.5)
	pile(420, 480, 4, 0)
	pile(510, -300, 5, 0)
	barrels(-432, -424, 8, 0.5)
	barrels(-408, 560, 8, 0.6)
	barrels(515, -95, 8, 0.5)
	barrels(-300, -640, 4, 0.5)

	-- ===== lamps and lights =====
	for _, p in ipairs({ { -436, -600, -90 }, { -436, -420, -90 }, { -436, -240, -90 }, { -436, -30, -90 }, { -436, 240, -90 }, { -110, 575, 0 }, { 322, -480, 90 }, { 322, -100, 90 }, { 322, 280, 90 }, { 322, 600, 90 }, { 545, -20, 90 } }) do
		place(props, "Lamp", p[1], p[2], p[3], 0.3)
	end
	local function light(x, z, color, y, size)
		local p = Instance.new("Part")
		p.Name = "Light"
		p.Shape = Enum.PartType.Ball
		p.Size = Vector3.one * (size or 1.6)
		p.Anchored = true
		p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = false, false, false, false
		p.Material = M.Neon
		p.Color = color
		p.CFrame = BASE * CFrame.new(x, y or 1.4, z)
		p.Parent = lights
		count += 1
		return p
	end
	for z = -1380, 1380, 60 do
		for _, side in ipairs({ -1, 1 }) do
			light(RX + side * 69, z, if math.abs(z) > 1000 then C(255, 196, 92) else C(255, 244, 214))
		end
	end
	for _, s in ipairs({ -1, 1 }) do
		for i = -5, 5 do
			light(RX + i * 12, s * 1408, C(80, 255, 120))
			light(RX + i * 12, s * 1414, C(255, 60, 50))
		end
	end
	for z = -1200, 1200, 80 do
		light(TX - 31, z, C(70, 130, 255), 1.1, 1.2)
		if math.abs(z) < 1180 and math.abs(math.abs(z) - 430) > 40 then
			light(TX + 31, z, C(70, 130, 255), 1.1, 1.2)
		end
	end
	for _, b in ipairs({ { -485, 190 + 0, 196 * 1.12 + 1.5 }, { -545, 330, 122.5 } }) do
		local l = light(b[1], b[2], C(255, 50, 40), b[3], 3)
		l.Name = "Beacon"
		CollectionService:AddTag(l, "BlinkingBeacon")
	end

	-- ===== a few trees between the buildings =====
	local trees = group("Trees")
	local FM = game.ReplicatedStorage.ForestMeshes
	local T = {
		Pine = { { "Pine_Trunk", Vector3.new(0, 31.5, 0), C(78, 62, 46) }, { "Pine_Needles", Vector3.new(1.68, 39.9, 0.63), C(36, 68, 42) } },
		Broad = { { "Broadleaf_Trunk", Vector3.new(0, 12, 0), C(82, 66, 48) }, { "Broadleaf_Canopy", Vector3.new(1.67, 29.7, 0), C(50, 88, 36) } },
	}
	local function tree(kind, x, z)
		local s = rng:NextNumber(0.6, 1)
		local cf = BASE * CFrame.new(x, -0.5, z) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0)
		for _, d in ipairs(T[kind]) do
			local p = FM[d[1]]:Clone()
			p.Size *= s
			p.CFrame = cf * CFrame.new(d[2] * s)
			p.Color = d[3]
			p.Parent = trees
			count += 1
		end
	end
	for _, a in ipairs({ { 420, 590, 560, 760, 22 }, { 330, -1300, 590, -900, 26 }, { 330, 840, 590, 1400, 30 }, { -590, 900, -200, 1400, 34 }, { -590, -1400, -200, -900, 34 }, { 520, 130, 600, 250, 7 }, { 520, 410, 600, 540, 7 }, { 500, -480, 600, -330, 9 } }) do
		for _ = 1, a[5] do
			tree(if rng:NextNumber() < 0.6 then "Pine" else "Broad", rng:NextNumber(a[1], a[3]), rng:NextNumber(math.min(a[2], a[4]), math.max(a[2], a[4])))
		end
	end
	return count
end
