-- Edit-time builder of the destructible objectives (workspace.World.Targets) from ServerStorage.TargetKit.
-- local B = require(TargetBuilder:Clone())  B.Kit() B.Land() B.Forest() B.Build()
-- Every target: Pad (always there), State (the look that is shown now), Solid (invisible collision boxes).
-- The looks Intact / Damaged / Destroyed lie in ReplicatedStorage.TargetStates.<name>.
-- Model axes are Blender axes: x right, y to the back, z up; the front looks along -Z in Roblox.
local CollectionService = game:GetService("CollectionService")
local B = {}
local M, C = Enum.Material, Color3.fromRGB

B.LIST = {
	{ name = "Refinery", kit = "RF", asset = 136701156188608, title = "Нефтезавод", size = "Large", coins = 600, health = 600, pos = Vector3.new(1892, 180, -2130), yaw = 180, pad = { 300, 240 },
		solid = {
			{ "c", -62, 44, 9.5, 0, 120, 0.45 }, { "c", -34, 54, 7, 0, 152, 0.5 }, { "c", -8, 42, 11, 0, 104, 0.4 }, { "c", 20, 54, 6, 0, 134, 0.45 }, { "c", 44, 44, 8, 0, 88, 1 },
			{ "c", -112, -34, 23, 0, 36, 0.5 }, { "c", -112, -88, 23, 0, 36, 0.5 }, { "c", -56, -34, 21, 0, 33, 0.4 }, { "c", 98, -40, 16, 0, 42, 0.6 }, { "c", 98, -86, 16, 0, 42, 0.6 },
			{ "b", 84, 52, 38, 28, 0, 56, 0.4 }, { "b", 126, 42, 36, 26, 0, 42, 0.5 }, { "c", 126, 42, 4.6, 42, 86, 0 }, { "b", -110, 58, 64, 20, 0, 21, 0.3 }, { "b", 0, 6, 284, 18, 0, 29, 0.6 },
			{ "b", 62, 54, 18, 92, 0, 29, 0.6 }, { "b", -30, -92, 54, 28, 0, 26, 0.5 }, { "b", 36, -40, 36, 26, 0, 16, 0.5 }, { "c", 130, 98, 5, 0, 156, 0.3 },
		} },
	{ name = "PowerPlant", kit = "PP", asset = 116266488235898, title = "Электростанция", size = "Large", coins = 500, health = 500, pos = Vector3.new(-240, 213, -2104), yaw = 180, pad = { 350, 264 },
		solid = {
			{ "c", -118, 62, 40, 0, 50, 1 }, { "c", -18, 72, 40, 0, 50, 1 }, { "c", 82, 62, 40, 0, 50, 1 }, { "c", -118, 62, 30, 50, 134, 0.3 }, { "c", -18, 72, 30, 50, 134, 0.3 }, { "c", 82, 62, 30, 50, 134, 0.8 },
			{ "c", 150, 20, 7, 0, 200, 0.3 }, { "c", 150, -30, 7, 0, 200, 0.3 }, { "b", -72, -40, 152, 48, 0, 46, 0.5 }, { "b", -110, -98, 58, 30, 0, 26, 0.5 }, { "b", 50, -34, 66, 52, 0, 88, 0.45 },
			{ "b", 115, -15, 66, 46, 22, 54, 0 }, { "b", -12, -95, 84, 18, 0, 16, 0.4 }, { "c", 132, -108, 16, 0, 11, 1 },
		} },
	{ name = "OilRig", kit = "OP", asset = 88609309643511, title = "Морская платформа", size = "Large", coins = 500, health = 500, pos = Vector3.new(4700, 0, 2700), yaw = 150,
		solid = {
			{ "b", 0, 0, 160, 124, 44, 52, 1 }, { "b", 18, 4, 112, 100, 71, 88, 0 }, { "c", -62, -46, 12, -40, 46, 1 }, { "c", 62, -46, 12, -40, 46, 0.75 }, { "c", -62, 46, 12, -40, 46, 1 }, { "c", 62, 46, 12, -40, 46, 0.75 },
			{ "b", -60, -18, 34, 56, 52, 88, 0.5 }, { "c", -66, -18, 32, 95, 98, 0 }, { "b", 20, 10, 20, 20, 88, 180, 0 },
		} },
	{ name = "RadarStation", kit = "RS", asset = 75934903249273, title = "Радарная станция", size = "Medium", coins = 300, health = 300, pos = Vector3.new(-4116, 458, -380), yaw = 180, pad = { 180, 154 },
		solid = {
			{ "c", -30, 18, 32, 0, 24, 0.7 }, { "s", -30, 18, 36, 47, 0, 0 }, { "c", 44, 38, 15, 0, 15, 0.7 }, { "s", 44, 38, 17, 26.5, 0, 0 }, { "b", 18, -40, 66, 30, 0, 29, 0.5 }, { "b", -52, -42, 32, 24, 0, 14, 0.5 },
			{ "b", 66, 1, 18, 24, 0, 11, 0.4 }, { "b", 2, 52, 20, 20, 0, 60, 0.3 }, { "b", 74, 62, 8, 8, 0, 134, 0.2 },
		} },
}
B.RESPAWN = { Small = 180, Medium = 300, Large = 480 }

-- ===== enemy airbase (second group): one model with many parts, every part is its own target =====
-- Blender coordinates of the base: x to the east, y to the north; world = centre + (x, 0, -y)
-- asset v2 = restyle with props and people (v1 was 93637147988546)
B.AIRBASE = { name = "EnemyAirbase", kit = "AB", static = true, asset = 105274638731099, pos = Vector3.new(2564, 230, -2960), yaw = 180, pad = { 900, 500 } }
do
	local A = B.AIRBASE
	table.insert(B.LIST, A)
	local function add(name, kit, title, size, coins, health, x, y, solid)
		table.insert(B.LIST, { name = name, kit = kit, asset = A.asset, title = title, size = size, coins = coins, health = health, pos = A.pos + Vector3.new(x, 0, -y), yaw = 180, solid = solid, base = A })
	end
	local HANGAR = { { "b", 0, 0, 110, 96, 0, 44, 0.3 } }
	add("AirbaseHangar1", "AH", "Ангар", "Medium", 300, 600, -230, 40, HANGAR)
	add("AirbaseHangar2", "AH", "Ангар", "Medium", 300, 600, -100, 40, HANGAR)
	add("AirbaseTower", "AT", "Диспетчерская вышка", "Medium", 300, 500, 40, 30, { { "b", 0, -6, 36, 26, 0, 15, 0.8 }, { "c", 6, 10, 8, 0, 67, 0.45 }, { "c", 6, 10, 13, 67, 84, 0 } })
	add("AirbaseStore", "AW", "Склад", "Small", 150, 300, 150, 50, { { "b", -14, 6, 56, 30, 0, 14, 0.4 }, { "b", 30, 0, 16, 40, 0, 16, 0.3 } })
	add("AirbaseFuel", "AF", "Топливные баки", "Small", 250, 400, -360, 70, { { "c", -34, 0, 14, 0, 22, 0.3 }, { "c", 0, 0, 14, 0, 22, 0.3 }, { "c", 34, 0, 14, 0, 22, 0.3 } })
	add("AirbaseRadar", "AR", "Радар авиабазы", "Small", 200, 300, 330, 140, { { "b", 0, 0, 16, 16, 0, 47, 0.3 }, { "s", 0, 0, 13, 58.4 } })
	for i, x in { -260, -200, -140, -80 } do
		add("AirbaseJet" .. i, "AJ", "Самолёт на стоянке", "Small", 50, 100, x, -60, { { "b", 0, 0, 22, 30, 0, 7, 0.4 } })
	end
end
-- ===== military base (third group), East island: one model, every building / vehicle is its own target =====
-- asset v2 = restyle with props and people (v1 was 91630318419486)
B.MILBASE = { name = "MilitaryBase", kit = "MB", static = true, asset = 140308816319429, pos = Vector3.new(6200, 200, -220), yaw = 180, pad = { 600, 460 } }
do
	local A = B.MILBASE
	table.insert(B.LIST, A)
	local function add(name, kit, title, size, coins, health, x, y, solid)
		table.insert(B.LIST, { name = name, kit = kit, asset = A.asset, title = title, size = size, coins = coins, health = health, pos = A.pos + Vector3.new(x, 0, -y), yaw = 180, solid = solid, base = A })
	end
	add("MilHQ", "MH", "Штаб", "Large", 400, 700, 0, 140, { { "b", 0, 0, 116, 56, 0, 22, 0.4 }, { "b", 0, 6, 46, 34, 21, 42, 0.3 }, { "s", -8, 6, 7, 52 } })
	local BARR = { { "b", 0, 0, 96, 26, 0, 19, 0.5 } }
	add("MilBarracks1", "MK", "Казарма", "Medium", 150, 300, -212, 182, BARR)
	add("MilBarracks2", "MK", "Казарма", "Medium", 150, 300, -212, 132, BARR)
	add("MilGarage", "MG", "Гараж техники", "Medium", 250, 500, 200, 165, { { "b", 0, 0, 120, 46, 0, 22, 0.4 } })
	add("MilRadio", "MR", "Радиовышка", "Small", 150, 250, 98, 192, { { "c", 0, 0, 7, 0, 96, 0.35 } })
	add("MilRadome", "MD", "Радар базы", "Small", 200, 300, -118, 180, { { "c", 0, 0, 13, 0, 13, 0.7 }, { "s", 0, 0, 10, 21 } })
	add("MilFuel", "MF", "Топливные баки", "Small", 250, 400, 205, -160, { { "c", -17, 0, 12, 0, 23, 0.3 }, { "c", 17, 0, 12, 0, 23, 0.3 } })
	add("MilStore", "MW", "Склад", "Small", 150, 300, -200, -160, { { "b", -14, 6, 60, 34, 0, 20, 0.4 }, { "b", 32, 0, 16, 40, 0, 17, 0.3 } })
	for i, x in { 158, 188, 218 } do
		add("MilTank" .. i, "MT", "Танк", "Small", 60, 100, x, 94, { { "b", 0, 0, 8, 16, 0, 6, 0.5 } })
	end
	for i, x in { 250, 278 } do
		add("MilApc" .. i, "MA", "БТР", "Small", 50, 100, x, 94, { { "b", 0, 0, 8, 16, 0, 5.5, 0.5 } })
	end
	for i, x in { 30, -95 } do
		add("MilHeli" .. i, "MC", "Вертолёт", "Small", 80, 150, x, 0, { { "b", 0, 2, 6, 30, 0, 9, 0.4 } })
	end
end
-- ===== military factory (fourth group), south coast of the main island =====
-- asset v2 = restyle with props and workers (v1 was 73508114082138)
B.FACTORY = { name = "MilitaryFactory", kit = "FB", static = true, asset = 127079716581152, pos = Vector3.new(155, 240, -4750), yaw = 180, pad = { 780, 640 } }
do
	local A = B.FACTORY
	table.insert(B.LIST, A)
	local function add(name, kit, title, size, coins, health, x, y, solid)
		table.insert(B.LIST, { name = name, kit = kit, asset = A.asset, title = title, size = size, coins = coins, health = health, pos = A.pos + Vector3.new(x, 0, -y), yaw = 180, solid = solid, base = A })
	end
	add("FacMain", "FM", "Главный корпус завода", "Large", 450, 800, 0, 40, { { "b", 0, 0, 150, 80, 0, 41, 0.45 }, { "b", 0, -4, 60, 58, 41, 72, 0.3 }, { "b", 0, -38, 44, 6, 0, 71, 0.3 } })
	add("FacBoiler", "FC", "Котельная с трубами", "Large", 350, 700, 0, 200, { { "b", 0, -16, 86, 40, 0, 35, 0.4 }, { "c", -20, 26, 8, 0, 201, 0.3 }, { "c", 20, 26, 8, 0, 201, 0.3 } })
	local HALL = { { "b", 0, 0, 170, 70, 0, 38, 0.35 } }
	add("FacHall1", "FH", "Цех", "Medium", 300, 600, -235, 40, HALL)
	add("FacHall2", "FH", "Цех", "Medium", 300, 600, 235, 40, HALL)
	add("FacHall3", "FH", "Цех", "Medium", 300, 600, -225, -215, HALL)
	add("FacTanks", "FS", "Резервуары", "Medium", 300, 500, -240, 215, { { "c", -42, 0, 16, 0, 37, 0.3 }, { "c", 0, 0, 16, 0, 37, 0.3 }, { "c", 42, 0, 16, 0, 37, 0.3 } })
	local STORE = { { "b", 0, 0, 130, 60, 0, 29, 0.35 } }
	add("FacStore1", "FW", "Склад завода", "Small", 200, 400, 235, 210, STORE)
	add("FacStore2", "FW", "Склад завода", "Small", 200, 400, 225, -205, STORE)
	local GEN = { { "b", -8, 0, 26, 10, 0, 12, 0.5 }, { "b", 14, 0, 14, 10, 0, 13, 0.5 } }
	add("FacGen1", "FG", "Генератор", "Small", 120, 200, 130, 205, GEN)
	add("FacGen2", "FG", "Генератор", "Small", 120, 200, -130, -150, GEN)
	for i, x in { 60, 80, 100 } do
		add("FacTruck" .. i, "FV", "Грузовик", "Small", 60, 100, x, -150, { { "b", 0, 0, 8, 19, 0, 9.6, 0.4 } })
	end
end
-- ===== ammo depot (fifth group), west coast of the radar island; magazines, hall and crate stacks blow up in a chain =====
-- asset v2 = restyle with berms, props and people (v1 was 140230168621865)
B.AMMO = { name = "AmmoDepot", kit = "DB", static = true, asset = 113779632798047, pos = Vector3.new(-4880, 124, -250), yaw = 180, pad = { 420, 320 } }
do
	local A = B.AMMO
	table.insert(B.LIST, A)
	local function add(name, kit, title, size, coins, health, x, y, solid, chain)
		table.insert(B.LIST, { name = name, kit = kit, asset = A.asset, title = title, size = size, coins = coins, health = health, pos = A.pos + Vector3.new(x, 0, -y), yaw = 180, solid = solid, base = A, chain = chain })
	end
	add("AmmoHall", "DH", "Арочное хранилище", "Large", 350, 700, 0, 70, { { "b", 0, 0, 58, 104, 0, 27, 0.35 } }, true)
	for i, x in { -150, -90, 90, 150 } do
		add("AmmoMag" .. i, "DM", "Хранилище боеприпасов", "Medium", 250, 450, x, 90, { { "b", 0, -2, 58, 64, 0, 21, 0.4 } }, true)
	end
	for i, x in { -140, 140 } do
		add("AmmoShed" .. i, "DW", "Склад", "Small", 150, 300, x, -60, { { "b", 0, 0, 72, 36, 0, 22, 0.4 }, { "b", 48, -4, 24, 30, 0, 12, 0.3 } })
	end
	for i, p in { { -60, -30 }, { 60, -30 }, { -60, -95 }, { 60, -95 } } do
		add("AmmoStack" .. i, "DC", "Штабель ящиков", "Small", 150, 200, p[1], p[2], { { "b", 0, 0, 44, 30, 0, 10.5, 0.4 } }, true)
	end
	for i, x in { -16, 16 } do
		add("AmmoTruck" .. i, "DT", "Грузовик с боеприпасами", "Small", 100, 100, x, -118, { { "b", 0, 0, 8, 19, 0, 10, 0.4 } }, true)
	end
end
local STATES = { I = "Intact", D = "Damaged", X = "Destroyed" }

-- colour, material, texture set (steel / corrugated / container), only for the big shapes
local LOOK = {
	White = { C(219, 219, 215), "steel" }, SteelL = { C(168, 173, 179), "steel" }, Steel = { C(128, 134, 142), "steel" }, SteelD = { C(97, 102, 109), "steel" }, Navy = { C(147, 155, 162), "steel" }, NavyD = { C(107, 112, 116), "steel" },
	RigY = { C(220, 168, 52), "steel" }, HullR = { C(147, 55, 47), "steel" }, DeckG = { C(89, 113, 97), "steel" }, Blue = { C(59, 104, 160), "steel" }, PipeG = { C(90, 147, 104), "steel" }, PipeO = { C(205, 133, 52), "steel" },
	WallW = { C(222, 222, 215), nil, M.Concrete }, WallC = { C(194, 186, 164), nil, M.Concrete }, Conc = { C(160, 158, 151), nil, M.Concrete }, ConcD = { C(122, 121, 116), nil, M.Concrete }, ConcL = { C(196, 194, 188), nil, M.Concrete },
	CorrB = { C(100, 140, 179), "corr" }, CorrW = { C(211, 213, 213), "corr" }, CorrG = { C(154, 158, 160), "corr" }, CorrY = { C(205, 180, 128), "corr" }, Cont = { C(255, 255, 255), "cont" },
	Burnt = { C(66, 58, 50), nil, M.Concrete }, Rust = { C(118, 76, 54), nil, M.CorrodedMetal }, Coal = { C(32, 32, 34), nil, M.Slate }, Metal = { C(147, 149, 151), nil, M.Metal },
	Asph = { C(58, 60, 63), nil, M.Asphalt }, Mark = { C(205, 205, 196) }, EnBody = { C(112, 120, 104), "steel" }, EnBody2 = { C(80, 88, 74), "steel" }, Wood = { C(140, 104, 66), nil, M.WoodPlanks },
	RedP = { C(171, 51, 47) }, Yellow = { C(216, 171, 59) }, Orange = { C(209, 110, 43) }, Green = { C(59, 100, 66) }, Dark = { C(47, 49, 51) }, Glass = { C(43, 68, 76) }, Rubber = { C(43, 43, 43) },
	GreyF = { C(150, 151, 149), nil, M.Concrete }, GreyFD = { C(104, 105, 105), nil, M.Concrete },
	Olive = { C(84, 90, 60), "steel" }, OliveD = { C(58, 62, 42), "steel" }, Sand = { C(156, 140, 104), nil, M.Fabric }, Turf = { C(86, 112, 60), nil, M.Grass },
	-- restyle (20 Dec): living military colours, props, people
	Tan = { C(176, 150, 108), nil, M.Concrete }, Khaki = { C(140, 128, 92), nil, M.Concrete }, Brick = { C(140, 72, 52), nil, M.Brick }, Stain = { C(122, 118, 108), nil, M.Concrete }, Joint = { C(112, 110, 104), nil, M.Concrete },
	RoofR = { C(122, 62, 46), "corr" }, RoofG = { C(70, 84, 62), "corr" }, OliveP = { C(96, 104, 70), "corr" }, Drum = { C(52, 74, 52), "steel" }, DrumR = { C(128, 52, 40), "steel" }, DrumB = { C(48, 70, 108), "steel" },
	Tarp = { C(92, 98, 66), nil, M.Fabric }, Camo = { C(70, 78, 50), nil, M.Fabric }, Leaf = { C(58, 82, 40), nil, M.LeafyGrass }, LeafD = { C(44, 64, 32), nil, M.LeafyGrass }, Bark = { C(70, 56, 42), nil, M.Wood }, Skin = { C(176, 132, 100) },
	LightR = { C(255, 89, 70), nil, M.Neon }, LightG = { C(89, 255, 158), nil, M.Neon }, LightW = { C(255, 246, 223), nil, M.Neon }, Fire = { C(255, 150, 50), nil, M.Neon },
}
local NO_SHADOW = { Stain = true, Joint = true, Glass = true, Dark = true, Metal = true, Yellow = true, LightR = true, LightG = true, LightW = true, Fire = true, Rust = true }

-- ===== kit: loads the models, paints them, sorts by target and state =====
function B.Kit(only)
	local SS = game:GetService("ServerStorage")
	local root = SS:FindFirstChild("TargetKit") or Instance.new("Folder")
	root.Name = "TargetKit"
	root.Parent = SS
	local tex = {}
	for _, p in SS.PortKit:GetDescendants() do
		local sa = p:IsA("SurfaceAppearance") and p
		if sa then
			local n = sa.Parent.Name
			if n == "Cont" then tex.cont = sa elseif n:sub(1, 4) == "Corr" then tex.corr = sa elseif n == "Navy" then tex.steel = sa end
		end
	end
	local info, cache, done = {}, {}, {}
	for _, t in B.LIST do
		if (only and not table.find(only, t.kit)) or done[t.kit] then
			continue
		end
		done[t.kit] = true
		local old = root:FindFirstChild(t.kit)
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = t.kit
		cache[t.asset] = cache[t.asset] or game:GetObjects("rbxassetid://" .. t.asset)[1]
		local src = cache[t.asset]
		local n = 0
		for _, p in src:GetDescendants() do
			if not p:IsA("MeshPart") or p.Name:sub(1, 3) ~= t.kit .. "_" then
				continue
			end
			local st, det, mat = p.Name:match("^%u%u_(%u)(%l)__(%w+)")
			if not st then
				warn("strange name", p.Name)
				continue
			end
			local f = folder:FindFirstChild(st) or Instance.new("Folder")
			f.Name = st
			f.Parent = folder
			local c = p:Clone()
			c:ClearAllChildren()
			local look = LOOK[mat] or { C(160, 160, 160) }
			c.Name = mat
			if det == "d" then -- small things are drawn only near the camera (DetailLOD)
				c:SetAttribute("LiteNear", 1700)
				c:SetAttribute("Near", 1700)
				CollectionService:AddTag(c, "NearDetail")
			end
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
			c.Color, c.Material, c.TextureID = look[1], look[3] or M.SmoothPlastic, ""
			c.RenderFidelity = Enum.RenderFidelity.Precise
			c.CollisionFidelity = Enum.CollisionFidelity.Box
			c.CastShadow = det == "m" and not NO_SHADOW[mat]
			if look[2] and (det == "m" or look[2] == "cont") then
				local sa = tex[look[2]]:Clone()
				sa.Color = if look[2] == "cont" then Color3.new(1, 1, 1) else look[1]
				sa.Parent = c
			end
			c.Parent = f
			n += 1
		end
		folder.Parent = root
		info[t.kit] = n
		task.wait()
	end
	return info
end

local function frame(t)
	return CFrame.new(t.pos) * CFrame.Angles(0, math.rad(t.yaw), 0)
end
local function inside(t, p, margin)
	local l = frame(t):PointToObjectSpace(Vector3.new(p.X, t.pos.Y, p.Z))
	return t.pad and math.abs(l.X) < t.pad[1] / 2 + margin and math.abs(l.Z) < t.pad[2] / 2 + margin
end

-- ===== ground: flat place, soft banks, no rocks =====
function B.Land()
	local T = workspace.Terrain
	local rocks = 0
	for _, t in B.LIST do
		if not t.pad or t.static then
			continue
		end
		for _, r in workspace.World.Environment.Rocks:GetDescendants() do
			if r:IsA("BasePart") and inside(t, r.Position, 26) then
				r:Destroy()
				rocks += 1
			end
		end
		local cf, w, l = frame(t), t.pad[1], t.pad[2]
		-- banks: the higher, the wider
		for i, m in { 6, 14, 24, 36, 50, 66 } do
			T:FillBlock(cf * CFrame.new(0, (i - 1) * 7 + 40, 0), Vector3.new(w + m * 2, 80, l + m * 2), M.Air)
		end
		T:FillBlock(cf * CFrame.new(0, 0, 0), Vector3.new(w + 10, 10, l + 10), M.Air) -- the rim
		-- nothing close under the concrete: far terrain is drawn coarsely and would cover the yard
		T:FillBlock(cf * CFrame.new(0, -8, 0), Vector3.new(w - 24, 16, l - 24), M.Air)
		task.wait()
	end
	return rocks
end

function B.Forest()
	local RS = game:GetService("ReplicatedStorage")
	local Codec = require(RS.Shared.VegetationCodec:Clone())
	local removed = 0
	for _, cell in RS.ForestData:GetChildren() do
		local cx, cz = cell:GetAttribute("CenterX"), cell:GetAttribute("CenterZ")
		local near = false
		for _, t in B.LIST do
			near = near or (t.pad and math.abs(cx - t.pos.X) < 900 and math.abs(cz - t.pos.Z) < 900)
		end
		if not near then
			continue
		end
		local b, n = Codec.Open(cell.Value)
		local keep = {}
		for i = 1, n do
			local kind, cf, scale, color = Codec.Read(b, i, cx, cz)
			local bad = false
			for _, t in B.LIST do
				bad = bad or inside(t, cf.Position, 34)
			end
			if bad then
				removed += 1
			else
				table.insert(keep, { kind = kind, position = cf.Position, yaw = select(2, cf:ToOrientation()), scale = scale, color = color })
			end
		end
		if #keep < n then
			cell.Value = Codec.Encode(keep, cx, cz)
		end
	end
	return removed
end

-- ===== objects =====
local function put(src, parent, cf)
	for _, p in src:GetChildren() do
		local c = p:Clone()
		c.CFrame = cf * p.CFrame
		c.Parent = parent
	end
end
local function solids(t, cf, parent, destroyed)
	for _, s in t.solid do
		local p = Instance.new("Part")
		local kind, x, y = s[1], s[2], s[3]
		if kind == "s" then
			if destroyed then
				continue
			end
			p.Shape, p.Size = Enum.PartType.Ball, Vector3.one * s[4] * 2
			p.CFrame = cf * CFrame.new(-x, s[5], y)
		else
			local z0, z1, k = s[#s - 2], s[#s - 1], if destroyed then s[#s] else 1
			local h = (z1 - z0) * k
			if h < 1 then
				continue
			end
			if kind == "c" then
				p.Shape, p.Size = Enum.PartType.Cylinder, Vector3.new(h, s[4] * 2, s[4] * 2)
				p.CFrame = cf * CFrame.new(-x, z0 + h / 2, y) * CFrame.Angles(0, 0, math.rad(90))
			else
				p.Size = Vector3.new(s[4], h, s[5])
				p.CFrame = cf * CFrame.new(-x, z0 + h / 2, y)
			end
		end
		p.Name, p.Anchored, p.Transparency, p.CastShadow = "Solid", true, 1, false
		p.Parent = parent
	end
end

-- flat grass a little under the paving, soft banks up and down, no rocks
function B.AirbaseLand(A)
	local T = workspace.Terrain
	A = A or B.AIRBASE
	-- terrain cells are 4 studs and the drawn surface lies 2 studs over the filled cells: grass at 228, two studs under the paving
	local cf, w, l = CFrame.new(A.pos.X, A.pos.Y - 4, A.pos.Z), A.pad[1], A.pad[2]
	local rocks = 0
	for _, r in workspace.World.Environment.Rocks:GetDescendants() do
		if r:IsA("BasePart") and inside(A, r.Position, 40) then
			r:Destroy()
			rocks += 1
		end
	end
	-- fill the hollows: the lower, the wider
	for i, m in { 66, 50, 36, 24, 14, 6, 0 } do
		local h = 12 + i * 8
		T:FillBlock(cf * CFrame.new(0, -h / 2 - (7 - i) * 6, 0), Vector3.new(w + m * 2, h, l + m * 2), M.Grass)
		task.wait()
	end
	-- cut the hills: the higher, the wider
	for i, m in { 6, 14, 24, 36, 50, 66, 84 } do
		T:FillBlock(cf * CFrame.new(0, (i - 1) * 8 + 50, 0), Vector3.new(w + m * 2, 100, l + m * 2), M.Air)
		task.wait()
	end
	T:FillBlock(cf * CFrame.new(0, -6, 0), Vector3.new(w, 12, l), M.Grass)
	return rocks
end

-- the base itself: paving, wall, gate, guard towers, barracks (never destroyed)
function B.Airbase()
	local A, kit = B.AIRBASE, game.ServerStorage.TargetKit.AB
	local old = workspace.World:FindFirstChild(A.name)
	if old then
		old:Destroy()
	end
	local m = Instance.new("Model")
	m.Name = A.name
	local cf = frame(A)
	put(kit.P, m, cf)
	local function solid(x, y, sx, sy, h)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.Transparency, p.CastShadow = "Solid", true, 1, false
		p.Size, p.CFrame = Vector3.new(sx, h, sy), cf * CFrame.new(-x, h / 2, y)
		p.Parent = m
	end
	for _, x in { 70, 140, 210 } do
		solid(x, 180, 54, 22, 14)
	end
	solid(260, 180, 34, 40, 13)
	for _, p in { { -385, 200, 42, 18, 9 }, { -330, 200, 42, 18, 9 }, { -275, 200, 42, 18, 9 }, { 372, -62, 40, 24, 11 } } do
		solid(p[1], p[2], p[3], p[4], p[5])
	end
	for _, p in { { -425, 225 }, { 425, 225 }, { -425, -225 }, { 425, -225 }, { -40, 225 }, { 150, -225 }, { -200, -225 } } do
		solid(p[1], p[2], 10, 10, 28)
	end
	m.WorldPivot = cf
	m.Parent = workspace.World
	return #m:GetChildren()
end

-- the military base itself: roads, wall, gate, watch towers, sheds (never destroyed)
function B.MilBase(A, solids)
	A = A or B.MILBASE
	local kit = game.ServerStorage.TargetKit[A.kit]
	local old = workspace.World:FindFirstChild(A.name)
	if old then
		old:Destroy()
	end
	local m = Instance.new("Model")
	m.Name = A.name
	local cf = frame(A)
	put(kit.P, m, cf)
	local function solid(x, y, sx, sy, h)
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.Transparency, p.CastShadow = "Solid", true, 1, false
		p.Size, p.CFrame = Vector3.new(sx, h, sy), cf * CFrame.new(-x, h / 2, y)
		p.Parent = m
	end
	solids = solids or {
		{ -60, -140, 44, 26, 10 }, { 70, -140, 40, 24, 10 }, { -110, -200, 30, 18, 8 }, { 110, -200, 34, 18, 8 }, { 262, -60, 40, 60, 11 }, { -262, -60, 40, 60, 11 }, { -255, 40, 30, 40, 9 }, { 36, -216, 14, 12, 9 },
		{ -294, -224, 12, 12, 30 }, { 294, -224, 12, 12, 30 }, { -294, 224, 12, 12, 30 }, { 294, 224, 12, 12, 30 }, { -50, -224, 12, 12, 30 }, { 50, -224, 12, 12, 30 },
		{ -294, 0, 12, 12, 30 }, { 294, 0, 12, 12, 30 }, { -120, 224, 12, 12, 30 }, { 120, 224, 12, 12, 30 }, { -18, -230, 9, 9, 16 }, { 18, -230, 9, 9, 16 },
	}
	for _, s in solids do
		solid(s[1], s[2], s[3], s[4], s[5])
	end
	m.WorldPivot = cf
	m.Parent = workspace.World
	return #m:GetChildren()
end

-- the factory grounds: wall, towers, sheds, pipe racks, process frames (never destroyed)
function B.Factory()
	local s = {
		{ -130, 262, 22, 16, 8 }, { -60, -200, 30, 18, 8 }, { 60, -230, 30, 18, 8 }, { 300, -80, 30, 20, 9 }, { -300, -80, 30, 20, 9 }, { 40, -306, 16, 12, 9 },
		{ 110, 130, 26, 22, 52 }, { -110, 135, 22, 20, 36 }, { -111, 200, 122, 14, 22 }, { -113, 70, 63, 14, 22 }, { 113, 70, 63, 14, 22 }, { 81, 232, 62, 14, 22 },
		{ -20, -320, 9, 9, 16 }, { 20, -320, 9, 9, 16 },
	}
	for _, p in { { -384, -314 }, { 384, -314 }, { -384, 314 }, { 384, 314 }, { -60, -314 }, { 60, -314 }, { -384, 0 }, { 384, 0 }, { -384, -160 }, { 384, -160 }, { -160, 314 }, { 160, 314 } } do
		table.insert(s, { p[1], p[2], 12, 12, 30 })
	end
	return B.MilBase(B.FACTORY, s)
end

-- the ammo depot grounds: wall, towers, radar, sheds (never destroyed)
function B.Ammo()
	local s = { { 180, -125, 24, 24, 30 }, { -180, -125, 26, 18, 10 }, { -120, -135, 20, 14, 8 }, { 40, -148, 14, 10, 8 }, { -20, -160, 9, 9, 16 }, { 20, -160, 9, 9, 16 } }
	for _, p in { { -204, -154 }, { 204, -154 }, { -204, 154 }, { 204, 154 }, { -60, -154 }, { 60, -154 }, { -204, 0 }, { 204, 0 } } do
		table.insert(s, { p[1], p[2], 12, 12, 30 })
	end
	for _, x in { -120, 120, -50, 50 } do
		table.insert(s, { x, 91, 12, 54, 7 })
	end
	return B.MilBase(B.AMMO, s)
end

function B.Build()
	local RS = game:GetService("ReplicatedStorage")
	local world, kit = workspace.World, game.ServerStorage.TargetKit
	for _, old in { world:FindFirstChild("Targets") or false, RS:FindFirstChild("TargetStates") or false } do
		if old then
			old:Destroy()
		end
	end
	local root, looks = Instance.new("Folder"), Instance.new("Folder")
	root.Name, looks.Name = "Targets", "TargetStates"
	for _, t in B.LIST do
		if t.static then
			continue
		end
		local cf, k = frame(t), kit[t.kit]
		local m = Instance.new("Model")
		m.Name = t.name
		m.ModelStreamingMode = Enum.ModelStreamingMode.Persistent -- marks on the screen need it from afar
		local function folder(name, parent)
			local f = Instance.new("Folder")
			f.Name, f.Parent = name, parent
			return f
		end
		if t.pad then
			put(k.P, folder("Pad", m), cf)
			local p = Instance.new("Part")
			p.Name, p.Anchored, p.Transparency, p.CastShadow = "PadSolid", true, 1, false
			p.Size, p.CFrame = Vector3.new(t.pad[1], 60, t.pad[2]), cf * CFrame.new(0, -30, 0)
			p.Parent = m
		end
		local set = folder(t.name, looks)
		for s, name in STATES do
			local f = folder(name, set)
			put(k[s], f, cf)
			solids(t, cf, f, s == "X")
			if s == "I" and k:FindFirstChild("R") then -- the turning aerial
				local d = Instance.new("Model")
				d.Name = "Dish"
				put(k.R, d, cf * CFrame.new(-2, 45.3, 52)) -- its meshes are stored around the axis
				d.WorldPivot = cf * CFrame.new(-2, 45.3, 52)
				CollectionService:AddTag(d, "SpinningRadar")
				d.Parent = f
			end
		end
		local now = set.Intact:Clone()
		now.Name = "State"
		now.Parent = m
		m:SetAttribute("Title", t.title)
		m:SetAttribute("SizeClass", t.size)
		m:SetAttribute("Coins", t.coins)
		m:SetAttribute("MaxHealth", t.health)
		m:SetAttribute("Health", t.health)
		m:SetAttribute("Respawn", B.RESPAWN[t.size])
		m:SetAttribute("Condition", "Intact")
		if t.chain then
			m:SetAttribute("Chain", true)
		end
		m.WorldPivot = cf
		CollectionService:AddTag(m, "CoinTarget")
		m.Parent = root
		task.wait()
	end
	looks.Parent = RS
	root.Parent = world
	return #root:GetChildren()
end

return B
