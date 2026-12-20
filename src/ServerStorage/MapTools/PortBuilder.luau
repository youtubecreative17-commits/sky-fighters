-- Edit-time builder of the port (workspace.World.Port) from ServerStorage.PortKit.
-- World axes: sea = +Z, east = +X, yard level y = TOP. Model fronts look along -Z.
-- local B = require(PortBuilder:Clone())  B.Land() B.Forest() B.Build()
local CollectionService = game:GetService("CollectionService")
local B = {}

local TOP = 17 -- concrete level; the natural plateau is at 16
local M, C = Enum.Material, Color3.fromRGB

-- road from the yard into the island: x, z, height
B.ROAD = {
	{ 2440, -905, 17 }, { 2470, -990, 19 }, { 2530, -1080, 24 }, { 2572, -1180, 46 }, { 2600, -1290, 75 }, { 2596, -1400, 98 },
	{ 2530, -1520, 120 }, { 2410, -1610, 141 }, { 2300, -1710, 149 }, { 2215, -1820, 154 }, { 2165, -1940, 168 }, { 2150, -2062, 176 },
}
B.BREAKWATER = { { 1345, -560 }, { 1300, -420 }, { 1272, -240 }, { 1262, -60 }, { 1272, 120 }, { 1300, 290 }, { 1352, 440 }, { 1430, 560 } }
local PAD = { 2150, -2125, 150, 130, 175.4 } -- outpost at the end of the road

-- smooth curve through the points, a point every `step` studs
local function curve(points, step)
	local out = {}
	for i = 1, #points - 1 do
		local p0, p1, p2, p3 = points[math.max(i - 1, 1)], points[i], points[i + 1], points[math.min(i + 2, #points)]
		local a, b, c, d = Vector3.new(p0[1], p0[3] or 0, p0[2]), Vector3.new(p1[1], p1[3] or 0, p1[2]), Vector3.new(p2[1], p2[3] or 0, p2[2]), Vector3.new(p3[1], p3[3] or 0, p3[2])
		local n = math.max(1, math.floor((c - b).Magnitude / step))
		for k = 0, n - 1 do
			local t = k / n
			table.insert(out, 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t))
		end
	end
	local last = points[#points]
	table.insert(out, Vector3.new(last[1], last[3] or 0, last[2]))
	return out
end
B.Curve = curve

-- ===== terrain =====
function B.Land()
	local T = workspace.Terrain
	-- rocks that stand where the quay and the piers are
	for _, r in workspace.World.Environment.Rocks:GetDescendants() do
		if r:IsA("BasePart") and r.Position.X > 1400 and r.Position.X < 2800 and r.Position.Z > -950 and r.Position.Z < 350 then
			r:Destroy()
		end
	end
	-- free water in front of the quay, flat yard
	T:FillBlock(CFrame.new(2080, 8, -190), Vector3.new(1340, 44, 120), M.Air)
	-- nothing under the concrete: far terrain is drawn coarsely and would cover the yard
	T:FillBlock(CFrame.new(2080, 27, -582), Vector3.new(1304, 90, 636), M.Air)
	local road = curve(B.ROAD, 8)
	for i = 5, #road - 1 do
		local p, q = road[i], road[i + 1]
		local cf = CFrame.lookAt(p, q)
		T:FillBlock(cf * CFrame.new(0, -24, -4), Vector3.new(72, 26, 14), M.LeafyGrass) -- far terrain is drawn coarsely: keep it 11 below the asphalt
	end
	for i = 3, #road - 1 do
		local p, q = road[i], road[i + 1]
		local flat = CFrame.lookAt(p, Vector3.new(q.X, p.Y, q.Z))
		T:FillBlock(CFrame.lookAt(p, q) * CFrame.new(0, 11, -4), Vector3.new(88, 44, 14), M.Air)
		T:FillBlock(flat * CFrame.new(0, 40, -4), Vector3.new(112, 60, 14), M.Air)
		T:FillBlock(flat * CFrame.new(0, 56, -4), Vector3.new(140, 60, 14), M.Air)
		if i % 20 == 0 then
			task.wait()
		end
	end
	T:FillBlock(CFrame.new(PAD[1], PAD[5] - 21, PAD[2]), Vector3.new(PAD[3] + 20, 24, PAD[4] + 20), M.Ground)
	T:FillBlock(CFrame.new(PAD[1], PAD[5] + 22, PAD[2]), Vector3.new(PAD[3] + 20, 62, PAD[4] + 20), M.Air)
	-- breakwater
	local rng = Random.new(4)
	local line = curve(B.BREAKWATER, 14)
	for _, p in line do -- clear an older, wider one
		if p.Z > -400 then
			T:FillBall(Vector3.new(p.X, -13, p.Z), 31, M.Air)
		end
	end
	for i, p in line do
		T:FillBall(Vector3.new(p.X, -7, p.Z), 17 + rng:NextNumber(-1.5, 1.5), M.Rock)
		if i % 10 == 0 then
			task.wait()
		end
	end
	local e = line[#line]
	T:FillBall(Vector3.new(e.X, -22, e.Z), 38, M.Rock)
end

-- ===== no trees on the road, the outpost and in the yard =====
function B.Forest()
	local RS = game:GetService("ReplicatedStorage")
	local Codec = require(RS.Shared.VegetationCodec:Clone())
	local road = curve(B.ROAD, 12)
	local removed = 0
	for _, cell in RS.ForestData:GetChildren() do
		local cx, cz = cell:GetAttribute("CenterX"), cell:GetAttribute("CenterZ")
		if cx < 900 or cx > 3300 or cz > 500 or cz < -2700 then
			continue
		end
		local b, n = Codec.Open(cell.Value)
		local keep = {}
		for i = 1, n do
			local kind, cf, scale, color = Codec.Read(b, i, cx, cz)
			local p = cf.Position
			local bad = p.X > 1400 and p.X < 2780 and p.Z > -935 and p.Z < -200
			bad = bad or (math.abs(p.X - PAD[1]) < PAD[3] / 2 + 22 and math.abs(p.Z - PAD[2]) < PAD[4] / 2 + 22)
			if not bad then
				for _, r in road do
					if (p.X - r.X) ^ 2 + (p.Z - r.Z) ^ 2 < 62 ^ 2 then
						bad = true
						break
					end
				end
			end
			if bad then
				removed += 1
			else
				table.insert(keep, { kind = kind, position = p, yaw = select(2, cf:ToOrientation()), scale = scale, color = color })
			end
		end
		if #keep < n then
			cell.Value = Codec.Encode(keep, cx, cz)
		end
	end
	return removed
end

-- ===== collision boxes in model axes: x, y, z, size =====
local SOLID = {
	DD = { { 0, 11, 0, 50, 26, 430 }, { 0, 38, -12, 46, 28, 130 }, { 0, 74, -24, 12, 48, 12 }, { 0, 34, 90, 42, 22, 72 } },
	CS = { { 0, 16, 10, 90, 40, 590 }, { 0, 54, -64, 84, 40, 356 }, { 0, 66, 158, 74, 66, 46 }, { 0, 46, 232, 70, 24, 78 } },
	TK = { { 0, 12, 0, 84, 28, 520 }, { 0, 54, 196, 70, 60, 42 } },
	TB = { { 0, 5, 0, 27, 14, 74 }, { 0, 17, -4, 18, 22, 28 } },
	PB = { { 0, 5, 0, 20, 14, 98 }, { 0, 16, 0, 14, 14, 32 } },
	QC = {
		{ 31, 56, 42, 8, 112, 8 }, { -31, 56, 42, 8, 112, 8 }, { 31, 56, -42, 8, 112, 8 }, { -31, 56, -42, 8, 112, 8 },
		{ 0, 112, 42, 68, 8, 8 }, { 0, 112, -42, 68, 8, 8 }, { 31, 112, 0, 8, 8, 84 }, { -31, 112, 0, 8, 8, 84 },
		{ 0, 132, 41, 56, 34, 8 }, { 0, 132, -41, 56, 34, 8 }, { 0, 143, -44, 20, 12, 236 }, { 0, 172, -36, 18, 50, 14 }, { 0, 154, 50, 24, 14, 34 },
	},
	YC = { { 44, 28, 0, 6, 56, 46 }, { -44, 28, 0, 6, 56, 46 }, { 0, 58, 0, 96, 10, 34 } },
	WA = { { 0, 17, 0, 98, 34, 172 }, { 0, 39, 0, 56, 12, 172 } },
	WB = { { 0, 14, 0, 72, 28, 122 }, { 0, 32, 0, 42, 9, 122 } },
	WC = { { 0, 11, 0, 68, 22, 142 }, { 0, 30, 0, 46, 18, 142 } },
	WD = { { 0, 13, 0, 62, 26, 82 }, { 0, 30, 0, 34, 8, 82 } },
	OF = { { 0, 14, 0, 122, 28, 56 }, { 14, 34, 4, 78, 15, 42 } },
	PT = { { 0, 10, 10, 86, 21, 64 }, { 0, 28, 12, 54, 15, 40 }, { 0, 76, 0, 28, 112, 28 }, { 0, 142, 0, 48, 32, 48 } },
	LH = { { 0, -2, 0, 46, 18, 46 }, { 0, 58, 0, 22, 100, 22 }, { 0, 118, 0, 15, 26, 15 } },
	SA = { { 0, 12, 0, 34, 24, 36 } }, SB = { { 0, 16, 0, 34, 32, 36 } }, SC = { { 0, 16, 0, 51, 32, 36 } }, SD = { { 0, 8, 0, 17, 16, 36 } }, SE = { { 0, 8, 0, 51, 16, 36 } },
	TR = { { 0, 7, 0, 9, 13, 50 } }, TS = { { 0, 5, 0, 9, 9, 50 } }, TU = { { 0, 7, 0, 9, 13, 50 } }, RS = { { 0, 8, 4, 10, 16, 32 } },
	PH = { { 0, 8, 0, 32, 17, 22 } }, LP = { { 0, 46, 0, 4, 92, 4 } }, LA = { { 0, 16, 0, 46, 32, 6 } }, PR = { { 0, 8, 0, 13, 9, 40 } },
}
-- things that can become targets later: kind and strength
local TARGET = {
	QC = { "Crane", 400 }, YC = { "Crane", 200 }, OT = { "FuelTank", 250 }, WA = { "Warehouse", 400 }, WB = { "Warehouse", 300 }, WC = { "Warehouse", 300 }, WD = { "Warehouse", 250 },
	DD = { "Warship", 1200 }, PB = { "Warship", 250 }, CS = { "CargoShip", 1000 }, TK = { "TankerShip", 800 }, TB = { "Boat", 150 }, PT = { "Tower", 400 }, OF = { "Building", 400 },
	SA = { "Containers", 80 }, SB = { "Containers", 80 }, SC = { "Containers", 100 }, SD = { "Containers", 50 }, SE = { "Containers", 80 }, PH = { "Building", 120 }, TR = { "Vehicle", 40 }, TS = { "Vehicle", 40 }, TU = { "Vehicle", 40 }, RS = { "Vehicle", 50 },
}

function B.Build()
	local world = workspace.World
	local kit, air = game.ServerStorage.PortKit, game.ServerStorage.AirbaseKit
	local old = world:FindFirstChild("Port")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Folder")
	root.Name = "Port"
	local rng = Random.new(8)
	local count = 0
	local function group(name)
		local f = Instance.new("Folder")
		f.Name = name
		f.Parent = root
		return f
	end
	local ground, marks, quay, buildings, ships, cargo, cranes, fuel, vehicles, props, navy =
		group("Ground"), group("Markings"), group("Quay"), group("Buildings"), group("Ships"), group("Cargo"), group("Cranes"), group("Fuel"), group("Vehicles"), group("Props"), group("NavyBase")

	local function part(parent, name, cf, size, color, material, solid)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.Size, p.CFrame, p.Color, p.Material = name, true, size, cf, color, material
		p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = solid ~= false, solid ~= false, solid ~= false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Parent = parent
		count += 1
		return p
	end
	-- x0, x1, z0, z1 and the top of a flat piece
	local function slab(parent, name, x0, x1, z0, z1, top, th, color, material, solid)
		return part(parent, name, CFrame.new((x0 + x1) / 2, top - th / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, th, z1 - z0), color, material, solid)
	end
	local function place(parent, name, x, z, yaw, y, scale)
		local cf = CFrame.new(x, y or TOP, z) * CFrame.Angles(0, math.rad(yaw or 0), 0)
		local own = kit:FindFirstChild(name)
		local m = Instance.new("Model")
		m.Name = name
		local s = scale or 1
		for _, f in if own then { own, kit:FindFirstChild(name .. "d") or Instance.new("Folder"), kit:FindFirstChild(name .. "h") or Instance.new("Folder") } else { air[name] } do
			for _, src in f:GetChildren() do
				local p = src:Clone()
				p.Size *= s
				p.CFrame = cf * (CFrame.new(src.Position * s) * src.CFrame.Rotation)
				p.Parent = m
				count += 1
			end
		end
		for _, b in SOLID[name] or {} do
			local p = part(m, "Solid", cf * CFrame.new(b[1], b[2], b[3]), Vector3.new(b[4], b[5], b[6]), C(120, 120, 120), M.SmoothPlastic)
			p.Transparency = 1
		end
		if name == "OT" then
			local p = part(m, "Solid", cf * CFrame.new(0, 26, 0) * CFrame.Angles(0, 0, math.rad(90)), Vector3.new(54, 80, 80), C(120, 120, 120), M.SmoothPlastic)
			p.Shape = Enum.PartType.Cylinder
			p.Transparency = 1
		end
		local t = TARGET[name]
		if t then
			m:SetAttribute("TargetType", t[1])
			m:SetAttribute("Health", t[2])
			CollectionService:AddTag(m, "PortTarget")
		end
		m.WorldPivot = cf
		m.Parent = parent
		return m
	end

	local CONC, CONC2, CONC3, ASPH, WHITE, YELLOW = C(126, 122, 112), C(112, 109, 101), C(92, 90, 84), C(50, 50, 52), C(226, 226, 220), C(222, 168, 46)

	-- ===== yard =====
	slab(ground, "Yard", 1420, 2060, -905, -400, TOP, 12, CONC, M.Concrete)
	slab(ground, "Yard", 2060, 2740, -905, -400, TOP, 12, CONC, M.Concrete)
	slab(ground, "Wharf", 1420, 2080, -400, -224, TOP, 6, CONC2, M.Concrete)
	slab(ground, "Wharf", 2080, 2740, -400, -224, TOP, 6, CONC2, M.Concrete)
	slab(quay, "BackWall", 1420, 2740, -262, -256, TOP - 1, 34, C(58, 56, 52), M.Concrete)
	slab(quay, "NorthWall", 1420, 2740, -911, -903, TOP, 40, CONC3, M.Concrete)
	slab(quay, "SideWall", 1414, 1422, -905, -222, TOP, 34, CONC3, M.Concrete)
	slab(quay, "SideWall", 2738, 2746, -905, -222, TOP, 34, CONC3, M.Concrete)
	-- darker and lighter repaired slabs
	for _ = 1, 70 do
		local x, z = 1440 + 40 * rng:NextInteger(0, 31), -890 + 40 * rng:NextInteger(0, 16)
		local k = rng:NextInteger(-12, 8)
		slab(marks, "Patch", x, x + 39.4, z, z + 39.4, TOP + 0.06, 0.12, C(122 + k, 118 + k, 109 + k), M.Concrete, false)
	end
	-- roads
	local R = TOP + 0.35
	local function road(x0, x1, z0, z1)
		slab(ground, "Road", x0, x1, z0, z1, R, 0.5, ASPH, M.Asphalt)
		local alongX = x1 - x0 > z1 - z0
		local a, b = if alongX then x0 else z0, if alongX then x1 else z1
		local mid = if alongX then (z0 + z1) / 2 else (x0 + x1) / 2
		for s = a + 8, b - 20, 30 do
			if alongX then
				slab(marks, "Line", s, s + 14, mid - 0.5, mid + 0.5, R + 0.1, 0.12, WHITE, M.SmoothPlastic, false)
			else
				slab(marks, "Line", mid - 0.5, mid + 0.5, s, s + 14, R + 0.1, 0.12, WHITE, M.SmoothPlastic, false)
			end
		end
		for _, e in if alongX then { z0 + 1.6, z1 - 1.6 } else { x0 + 1.6, x1 - 1.6 } do
			if alongX then
				slab(marks, "Edge", x0, x1, e - 0.4, e + 0.4, R + 0.09, 0.12, YELLOW, M.SmoothPlastic, false)
			else
				slab(marks, "Edge", e - 0.4, e + 0.4, z0, z1, R + 0.09, 0.12, YELLOW, M.SmoothPlastic, false)
			end
		end
	end
	road(1426, 2734, -640, -604)
	road(1426, 2734, -396, -360)
	for _, x in { 1684, 2036 } do
		road(x - 16, x + 16, -604, -396)
		road(x - 16, x + 16, -900, -640)
	end
	road(2424, 2456, -905, -640)

	-- ===== quay edges =====
	local function edge(x, z, yaw)
		place(quay, "WE", x, z, yaw, TOP)
	end
	for x = 1440, 2720, 40 do
		edge(x, -220, 180)
	end
	local function pier(name, x0, x1, z0, z1)
		slab(quay, name, x0, x1, z0, z1, TOP, 5, CONC2, M.Concrete)
		for z = z0 + 24, z1 - 20, 40 do
			edge(x1 - 4.5, z, -90)
			edge(x0 + 4.5, z, 90)
		end
		for x = x0 + 20, x1 - 12, 40 do
			edge(x, z1 - 4.5, 180)
		end
		for z = z0 + 44, z1 - 30, 60 do
			place(quay, "PL", (x0 + x1) / 2, z, 0, TOP - 5)
		end
	end
	pier("NavyPier", 1500, 1560, -222, 276)
	pier("CargoPier", 1956, 2034, -222, 76)
	slab(quay, "Pontoon", 1752, 1772, -222, -96, 6, 4, CONC3, M.Concrete)
	slab(quay, "Ramp", 1757, 1767, -226, -196, 8, 2, CONC3, M.Concrete).CFrame *= CFrame.Angles(math.rad(18), 0, 0)
	for z = -206, -100, 34 do
		for _, x in { 1751, 1773 } do
			slab(quay, "Pile", x - 1.6, x + 1.6, z - 1.6, z + 1.6, 11, 30, C(60, 48, 36), M.Wood)
		end
	end
	-- crane rails and quay lines
	for _, z in { -242, -326 } do
		for _, d in { -1.6, 1.6 } do
			slab(marks, "Rail", 2080, 2730, z + d - 0.35, z + d + 0.35, TOP + 0.35, 0.5, C(70, 66, 62), M.Metal, false)
		end
		slab(marks, "RailLine", 2080, 2730, z - 5.4, z - 4.8, TOP + 0.1, 0.14, YELLOW, M.SmoothPlastic, false)
		slab(marks, "RailLine", 2080, 2730, z + 4.8, z + 5.4, TOP + 0.1, 0.14, YELLOW, M.SmoothPlastic, false)
	end
	for i = 0, 5 do
		slab(marks, "Lane", 2090, 2724, -318 + i * 14, -317.4 + i * 14, TOP + 0.08, 0.12, WHITE, M.SmoothPlastic, false)
	end

	-- ===== ships =====
	place(ships, "DD", 1595, 26, 180, 0)
	place(ships, "CS", 2388, -164, -90, 0)
	place(ships, "TK", 3014, -600, 0, 0)
	place(ships, "PB", 1482, 60, 180, 0)
	place(ships, "PB", 1482, 190, 180, 0)
	place(ships, "PB", 1738, -150, 180, 0)
	place(ships, "PB", 1786, -158, 0, 0)
	place(ships, "TB", 1937, -110, 180, 0)
	place(ships, "TB", 1937, 6, 180, 0)
	place(ships, "TB", 2700, 60, 60, 0)
	place(ships, "TB", 2210, 330, 130, 0)

	-- ===== cranes =====
	for _, x in { 2190, 2366, 2548 } do
		place(cranes, "QC", x, -284, 180)
	end
	-- ===== container yard =====
	local kinds = { "SC", "SC", "SC", "SE", "SB", "SA", "SC" }
	for i = 0, 5 do
		local x = 2108 + i * 110
		slab(marks, "YardBox", x - 34, x + 34, -596, -404, TOP + 0.07, 0.12, CONC3, M.Concrete, false)
		for _, z in { -574, -532, -490, -448 } do
			if rng:NextNumber() < 0.9 then
				place(cargo, kinds[rng:NextInteger(1, #kinds)], x, z, if rng:NextNumber() < 0.5 then 0 else 180)
			end
		end
	end
	place(cranes, "YC", 2111, -510, 0)
	place(cranes, "YC", 2331, -468, 0)
	place(cranes, "YC", 2551, -552, 0)
	place(cargo, "SE", 1995, -60, 90)
	place(cargo, "SA", 1995, 6, 90)
	place(cargo, "SD", 1984, 44, 0)
	place(cargo, "SX", 2100, -350 + 6, 90)
	place(cargo, "SD", 1905, -330, 90)
	place(cargo, "SX", 1830, -290, 90)
	place(cargo, "SB", 1890, -280, 0)
	place(cargo, "SA", 1640, -290, 0)
	place(cargo, "SD", 1590, -290, 0)
	place(vehicles, "RS", 1940, -290, 70)
	place(vehicles, "RS", 2274, -424, 180)

	-- ===== buildings =====
	place(buildings, "WA", 1486, -776, 180)
	place(buildings, "WA", 1606, -776, 180)
	place(buildings, "PT", 1790, -800, 180)
	place(buildings, "OF", 1935, -800, 180)
	place(buildings, "WC", 2106, -776, 180)
	place(buildings, "WC", 2192, -776, 180)
	place(buildings, "WB", 2286, -768, 180)
	place(buildings, "WB", 2372, -768, 180)
	place(buildings, "WA", 1800, -550, 90)
	place(buildings, "WB", 1786, -450, 90)
	place(buildings, "WD", 1940, -548, 180)
	place(buildings, "WD", 1970, -448, 90)
	place(buildings, "PH", 1880, -690, 180)

	-- ===== navy corner =====
	place(navy, "WD", 1476, -540, 180)
	place(navy, "WD", 1552, -540, 180)
	place(navy, "Barracks", 1476, -452, 180)
	place(navy, "Barracks", 1560, -452, 180)
	place(navy, "GuardTower", 1442, -420, 180)
	place(navy, "GuardTower", 1640, -578, 0)
	place(navy, "Checkpoint", 1646, -430, 90)
	place(navy, "Flag", 1612, -470, 180)
	for i = 0, 3 do
		place(navy, "Truck", 1612 + i * 13, -520, 0, TOP, 1.15)
	end
	for i = 0, 2 do
		place(navy, "Jeep", 1604 + i * 12, -412, 180, TOP, 1.15)
	end
	for z = -590, -420, 40 do
		place(navy, "Fence", 1662, z, -90)
	end
	place(navy, "Truck", 1520, -150, 180, TOP, 1.15)
	place(navy, "Truck", 1540, 60, 0, TOP, 1.15)
	for _, q in { { 1512, -60 }, { 1512, 110 }, { 1546, 190 } } do
		for k = 0, 2 do
			place(navy, "Crate", q[1] + k * 6, q[2], k * 9)
		end
		place(navy, "Crate", q[1] + 3, q[2], 12, TOP + 5)
	end

	-- ===== fuel depot and pier =====
	slab(ground, "FuelPad", 2476, 2734, -900, -668, TOP + 0.1, 0.4, CONC3, M.Concrete)
	for _, t in { { 2538, -842 }, { 2644, -842 }, { 2538, -738 }, { 2644, -738 } } do
		place(fuel, "OT", t[1], t[2], rng:NextInteger(0, 3) * 90)
	end
	for _, w in { { 2478, 2708, -901, -898 }, { 2478, 2708, -684, -681 }, { 2478, 2481, -901, -681 }, { 2705, 2708, -901, -681 }, { 2478, 2708, -792, -789 } } do
		slab(fuel, "Dike", w[1], w[2], w[3], w[4], TOP + 6, 7, CONC, M.Concrete)
	end
	place(fuel, "PH", 2723, -740, 90)
	for z = -870, -640, 40 do
		place(fuel, "Fence", 2470, z, 90)
	end
	slab(quay, "FuelPier", 2740, 2936, -614, -586, TOP, 5, CONC2, M.Concrete)
	slab(quay, "FuelHead", 2930, 2966, -700, -500, TOP, 5, CONC2, M.Concrete)
	for x = 2770, 2920, 50 do
		place(quay, "PL", x, -600, 90, TOP - 5, 0.66)
	end
	for _, z in { -680, -620, -560, -514 } do
		place(quay, "PL", 2948, z, 0, TOP - 5, 0.8)
	end
	for x = 2760, 2920, 40 do
		place(fuel, "PR", x, -607, 90)
	end
	for z = -660, -650, 40 do
		place(fuel, "PR", 2723, z, 0)
	end
	place(fuel, "LA", 2956, -632, -90)
	place(fuel, "LA", 2956, -574, -90)
	for _, z in { -780, -430 } do -- mooring islands
		slab(quay, "Dolphin", 2936, 2964, z - 14, z + 14, TOP - 2, 34, CONC3, M.Concrete)
	end
	place(vehicles, "Tanker", 2715, -700, 180, TOP, 1.15)
	place(vehicles, "Tanker", 2690, -660, 90, TOP, 1.15)

	-- ===== traffic =====
	for _, v in {
		{ "TR", 1500, -630, 90 }, { "TU", 1870, -613, -90 }, { "TS", 2150, -630, 90 }, { "TR", 2380, -613, -90 }, { "TU", 2620, -630, 90 },
		{ "TS", 1600, -386, 90 }, { "TR", 1780, -369, -90 }, { "TU", 2240, -386, 90 }, { "TR", 2470, -369, -90 }, { "TR", 2190, -296, -90 }, { "TS", 2300, -310, -90 }, { "TU", 2366, -282, -90 }, { "TR", 2548, -296, -90 }, { "TS", 2650, -268, -90 },
		{ "TR", 1692, -760, 180 }, { "TS", 2028, -500, 0 }, { "TU", 2432, -770, 180 }, { "TR", 2005, -150, 0 },
	} do
		place(vehicles, v[1], v[2], v[3], v[4], R)
	end
	for i = 0, 2 do
		place(vehicles, "TS", 2060 + i * 14, -672, 0)
	end
	for _, f in { { 1730, -495, 40 }, { 1860, -500, 200 }, { 1566, -668, 120 }, { 2120, -668, 10 }, { 2250, -690, 260 }, { 2010, -20, 60 }, { 2335, -690, 90 }, { 1920, -350, 300 }, { 2700, -340, 20 } } do
		place(vehicles, "FK", f[1], f[2], f[3])
	end
	for _, d in { { 2170, -330 }, { 2386, -336 }, { 2530, -232 }, { 1985, -100 }, { 1532, 20 }, { 1740, -490 }, { 2110, -662 }, { 2940, -640 }, { 1900, -660 }, { 2290, -420 }, { 1600, -240 }, { 2690, -232 } } do
		place(props, "DW", d[1], d[2], rng:NextInteger(0, 359))
	end
	for _, d in { { 1570, -672 }, { 1640, -672 }, { 2135, -690 }, { 2226, -684 }, { 2318, -690 }, { 1712, -520 }, { 1905, -470 }, { 1860, -340 }, { 1700, -300 }, { 2010, 30 }, { 1966, -190 }, { 1722, -280 } } do
		place(props, "DL", d[1], d[2], rng:NextInteger(0, 359))
	end
	for _, l in { { 1580, -650 }, { 1860, -650 }, { 2160, -650 }, { 2400, -650 }, { 2164, -410 }, { 2384, -410 }, { 2604, -410 }, { 1660, -410 }, { 1440, -250 }, { 1800, -250 }, { 2060, -250 }, { 2460, -346 }, { 2276, -346 }, { 2728, -346 }, { 1530, 262 }, { 1995, 62 }, { 2462, -780 } } do
		place(props, "LP", l[1], l[2], 0)
	end

	-- ===== green islands with palms =====
	local meshes = game.ReplicatedStorage.ForestMeshes
	local function palm(x, z, s, y)
		local cf = CFrame.new(x, (y or TOP) - 0.5, z) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0)
		for _, d in { { "Palm_Trunk", Vector3.new(0, 20, 0), C(112, 94, 72) }, { "Palm_Leaves", Vector3.new(-1.99, 39.3, 0.07), C(66, 104, 42) } } do
			local p = meshes[d[1]]:Clone()
			p.Size *= s
			p.CFrame = cf * CFrame.new(d[2] * s)
			p.Color = d[3]
			p.Anchored, p.CanCollide = true, false
			p.Parent = props
			count += 1
		end
	end
	for _, g in { { 1870, 2010, -754, -728 }, { 1714, 1842, -754, -734 }, { 1870, 2010, -896, -842 }, { 1430, 1660, -900, -876 }, { 1710, 1860, -900, -846 }, { 2060, 2416, -900, -860 } } do
		slab(ground, "Curb", g[1] - 1, g[2] + 1, g[3] - 1, g[4] + 1, TOP + 0.5, 0.9, CONC3, M.Concrete)
		slab(ground, "Lawn", g[1], g[2], g[3], g[4], TOP + 0.7, 0.9, C(84, 112, 54), M.LeafyGrass)
		for x = g[1] + 12, g[2] - 8, 34 do
			palm(x + rng:NextNumber(-6, 6), (g[3] + g[4]) / 2 + rng:NextNumber(-1, 1) * ((g[4] - g[3]) / 2 - 8), rng:NextNumber(0.8, 1.2), TOP + 0.6)
		end
	end

	-- ===== breakwater: path, boulders, lighthouse =====
	local line = curve(B.BREAKWATER, 24)
	local rocks = game.ServerStorage.RockTemplates
	for i = 1, #line - 1 do
		local p, q = line[i], line[i + 1]
		p, q = Vector3.new(p.X, 12.4, p.Z), Vector3.new(q.X, 12.4, q.Z)
		part(quay, "BreakwaterPath", CFrame.lookAt((p + q) / 2, q), Vector3.new(13, 2.4, (q - p).Magnitude + 2), CONC2, M.Concrete)
		local side = CFrame.lookAt(p, q).RightVector
		for _, s in { -1, 1 } do
			local r = rocks[if rng:NextNumber() < 0.5 then "SF_Boulder_A" else "SF_Boulder_B"]:Clone()
			r.Size *= rng:NextNumber(0.6, 1.05)
			r.CFrame = CFrame.new(p + side * s * rng:NextNumber(12, 18) + Vector3.new(0, -10 + rng:NextNumber(-2, 3), 0)) * CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0)
			r.Anchored = true
			r.Parent = quay
			count += 1
		end
	end
	local e = line[#line]
	local light = place(props, "LH", e.X, e.Z, 150, 12)
	light.Name = "Lighthouse"
	CollectionService:AddTag(light.LightW, "BlinkingBeacon")
	for _, b in { { 1660, 420 }, { 1860, 520 }, { 2080, 420 }, { 2500, 220 }, { 2760, 180 }, { 2900, -60 } } do
		place(props, "BY", b[1], b[2], 0, 0)
	end

	-- ===== road into the island and the outpost =====
	local hill = group("HillRoad")
	local way = curve(B.ROAD, 18)
	for i = 1, #way - 1 do
		local p, q = way[i], way[i + 1]
		local len = (q - p).Magnitude
		local cf = CFrame.lookAt((p + q) / 2, q)
		part(hill, "Road", cf * CFrame.new(0, -0.5, 0), Vector3.new(32, 2, len + 2), ASPH, M.Asphalt)
		part(hill, "RoadBase", cf * CFrame.new(0, -9.5, 0), Vector3.new(35, 16, len + 4), CONC2, M.Concrete)
		for _, x in { -14.4, 14.4 } do
			part(hill, "Edge", cf * CFrame.new(x, 0.56, 0), Vector3.new(0.8, 0.14, len + 1), YELLOW, M.SmoothPlastic, false)
		end
		if i % 2 == 0 then
			part(hill, "Line", cf * CFrame.new(0, 0.57, 0), Vector3.new(1, 0.14, len * 0.8), WHITE, M.SmoothPlastic, false)
		end
		if i > 6 then -- guard rails
			part(hill, "Rail", cf * CFrame.new(17.2, 2.6, 0), Vector3.new(0.5, 1.2, len + 1), C(170, 174, 178), M.Metal)
			part(hill, "Post", cf * CFrame.new(17, 1, 0), Vector3.new(0.7, 4, 0.7), C(120, 124, 128), M.Metal, false)
			part(hill, "Rail", cf * CFrame.new(-17, 2.6, 0), Vector3.new(0.5, 1.2, len + 1), C(170, 174, 178), M.Metal)
			part(hill, "Post", cf * CFrame.new(-17.2, 1, 0), Vector3.new(0.7, 4, 0.7), C(120, 124, 128), M.Metal, false)
		end
	end
	local py = PAD[5] + 0.6
	slab(hill, "Pad", PAD[1] - 75, PAD[1] + 75, PAD[2] - 65, PAD[2] + 65, py, 16, CONC2, M.Concrete)
	place(hill, "Radome", PAD[1] - 40, PAD[2] - 30, 180, py)
	place(hill, "Barracks", PAD[1] + 30, PAD[2] - 42, 180, py)
	place(hill, "GuardTower", PAD[1] + 58, PAD[2] + 48, 180, py)
	place(hill, "Truck", PAD[1] + 10, PAD[2] + 5, 60, py, 1.15)
	place(hill, "Jeep", PAD[1] + 34, PAD[2] + 12, 20, py, 1.15)
	place(hill, "FuelTank", PAD[1] - 44, PAD[2] + 36, 0, py, 0.7)
	for x = -55, 55, 40 do
		place(hill, "Fence", PAD[1] + x, PAD[2] - 64, 0, py)
	end

	root.Parent = world
	return count
end

return B
