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
local STATES = { I = "Intact", D = "Damaged", X = "Destroyed" }

-- colour, material, texture set (steel / corrugated / container), only for the big shapes
local LOOK = {
	White = { C(219, 219, 215), "steel" }, SteelL = { C(168, 173, 179), "steel" }, Steel = { C(128, 134, 142), "steel" }, SteelD = { C(97, 102, 109), "steel" }, Navy = { C(147, 155, 162), "steel" }, NavyD = { C(107, 112, 116), "steel" },
	RigY = { C(220, 168, 52), "steel" }, HullR = { C(147, 55, 47), "steel" }, DeckG = { C(89, 113, 97), "steel" }, Blue = { C(59, 104, 160), "steel" }, PipeG = { C(90, 147, 104), "steel" }, PipeO = { C(205, 133, 52), "steel" },
	WallW = { C(222, 222, 215), nil, M.Concrete }, WallC = { C(194, 186, 164), nil, M.Concrete }, Conc = { C(160, 158, 151), nil, M.Concrete }, ConcD = { C(122, 121, 116), nil, M.Concrete }, ConcL = { C(196, 194, 188), nil, M.Concrete },
	CorrB = { C(100, 140, 179), "corr" }, CorrW = { C(211, 213, 213), "corr" }, CorrG = { C(154, 158, 160), "corr" }, CorrY = { C(205, 180, 128), "corr" }, Cont = { C(255, 255, 255), "cont" },
	Burnt = { C(66, 58, 50), nil, M.Concrete }, Rust = { C(118, 76, 54), nil, M.CorrodedMetal }, Coal = { C(32, 32, 34), nil, M.Slate }, Metal = { C(147, 149, 151), nil, M.Metal },
	RedP = { C(171, 51, 47) }, Yellow = { C(216, 171, 59) }, Orange = { C(209, 110, 43) }, Green = { C(59, 100, 66) }, Dark = { C(47, 49, 51) }, Glass = { C(43, 68, 76) }, Rubber = { C(43, 43, 43) },
	LightR = { C(255, 89, 70), nil, M.Neon }, LightG = { C(89, 255, 158), nil, M.Neon }, LightW = { C(255, 246, 223), nil, M.Neon }, Fire = { C(255, 150, 50), nil, M.Neon },
}
local NO_SHADOW = { Glass = true, Dark = true, Metal = true, Yellow = true, LightR = true, LightG = true, LightW = true, Fire = true, Rust = true }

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
	local info = {}
	for _, t in B.LIST do
		if only and not table.find(only, t.kit) then
			continue
		end
		local old = root:FindFirstChild(t.kit)
		if old then
			old:Destroy()
		end
		local folder = Instance.new("Folder")
		folder.Name = t.kit
		local src = game:GetObjects("rbxassetid://" .. t.asset)[1]
		local n = 0
		for _, p in src:GetDescendants() do
			if not p:IsA("MeshPart") then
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
		if not t.pad then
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
