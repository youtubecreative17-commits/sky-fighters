-- Edit-time: joins still parts into big meshes and swaps heavy meshes for light ones.
-- require(game.ServerStorage.MapTools.LiteBuilder:Clone()).Apply()      undo: .Revert()
-- Run after AirbaseBuilder / PortBuilder / BigCarrierBuilder / ForestPlacer, then
-- .BoxCollisions(workspace.World), .AutoDetail() and Optimizer.Apply().
-- Meshes: ServerStorage.LiteKit (assets 88759303315242, trees 106893873728003, Blender collection SkyFighters_Lite).
-- If fences, quay, markings, lights or the hill road move, the joined meshes must be made again.
-- The replaced originals wait in ServerStorage.BeforeLite.
local SS = game:GetService("ServerStorage")
local L = {}

local function store()
	local f = SS:FindFirstChild("BeforeLite")
	if not f then
		f = Instance.new("Folder")
		f.Name = "BeforeLite"
		f.Parent = SS
	end
	return f
end

local function keep(inst)
	local home = inst.Parent
	local path = home:GetFullName()
	local f = store():FindFirstChild(path)
	if not f then
		f = Instance.new("Folder")
		f.Name = path
		local v = Instance.new("ObjectValue")
		v.Name = "Home"
		v.Value = home
		v.Parent = f
		f.Parent = store()
	end
	inst.Parent = f
end

local function put(kitName, sample, cf, parent, near, name)
	local p = SS.LiteKit[kitName]:Clone()
	p.Name = name or kitName
	p.Color = sample.Color
	p.Material = sample.Material
	p.Transparency = sample.Transparency
	p.Reflectance = sample.Reflectance
	local sa = sample:FindFirstChildOfClass("SurfaceAppearance")
	if sa then
		sa:Clone().Parent = p
	end
	p.CastShadow = false
	p.CFrame = cf * CFrame.new(p:GetAttribute("At"))
	p:SetAttribute("At", nil)
	p:SetAttribute("Lite", true)
	p:SetAttribute("LiteNear", near)
	p.Parent = parent
	return p
end

local WORLD = CFrame.new()

-- every mesh of the kit whose name fits the pattern, at its place in the world
local function putAll(pattern, sample, parent, near)
	local n = 0
	for _, k in SS.LiteKit:GetChildren() do
		if k.Name:match(pattern) then
			put(k.Name, sample, WORLD, parent, near)
			n += 1
		end
	end
	assert(n > 0, "no kit mesh for " .. pattern)
end

local function models(group, name)
	local list = {}
	for _, m in group:GetChildren() do
		if m:IsA("Model") and m.Name == name then
			table.insert(list, m)
		end
	end
	return list
end

-- trees of the airbase and palms of the port go into the packed forest: the client builds
-- them near and light ones far (VegetationLOD)
local function packTrees(group, prefix)
	local RS = game:GetService("ReplicatedStorage")
	local Codec = require(RS.Shared.VegetationCodec:Clone())
	local kinds, cells = {}, {}
	for _, t in RS.ForestMeshes:GetChildren() do
		kinds[t.Name] = t
	end
	for _, p in group:GetChildren() do
		local t = p:IsA("MeshPart") and kinds[p.Name]
		if t then
			local key = `{prefix}_{p.Position.X // 600}_{p.Position.Z // 600}`
			cells[key] = cells[key] or {}
			local _, yaw = p.CFrame:ToOrientation()
			table.insert(cells[key], { kind = t:GetAttribute("Kind"), position = p.Position, yaw = yaw, scale = p.Size.Y / t.Size.Y, color = p.Color })
			keep(p)
		end
	end
	for key, items in cells do
		local mid = Vector3.zero
		for _, it in items do
			mid += it.position / #items
		end
		local v = Instance.new("StringValue")
		v.Name = key
		v.Value = Codec.Encode(items, math.round(mid.X), math.round(mid.Z))
		v:SetAttribute("CenterX", math.round(mid.X))
		v:SetAttribute("CenterZ", math.round(mid.Z))
		v:SetAttribute("Lite", true)
		v:SetAttribute("NoTerrain", true) -- they stand on parts, so there is no ground to wait for
		v.Parent = RS.ForestData
	end
end

function L.Revert()
	for _, v in game:GetService("ReplicatedStorage").ForestData:GetChildren() do
		if v:GetAttribute("Lite") then
			v:Destroy()
		end
	end
	for _, p in workspace.World:GetDescendants() do
		if p:IsA("BasePart") and p:GetAttribute("Lite") then
			p:Destroy()
		end
	end
	local f = SS:FindFirstChild("BeforeLite")
	if f then
		for _, g in f:GetChildren() do
			local home = g.Home.Value
			for _, inst in g:GetChildren() do
				if inst.Name ~= "Home" then
					inst.Parent = home
				end
			end
		end
		f:Destroy()
	end
end

function L.Apply()
	L.Revert()
	local W = workspace.World
	local air, port, ship = W.Airport, W.Port, W.AircraftCarrier
	-- fences
	for _, job in {
		{ air.Perimeter, "^FAM", "^FAD" },
		{ port.Fuel, "^FPM22", "^FPD22" },
		{ port.NavyBase, "^FPM23", "^FPD23" },
		{ port.HillRoad, "^FHM", "^FHD" },
	} do
		local list = models(job[1], "Fence")
		putAll(job[2], list[1].Metal, job[1], 1200)
		putAll(job[3], list[1].Dark, job[1], 1100)
		for _, m in list do
			keep(m)
		end
	end
	-- edge of the quay
	local quay = models(port.Quay, "WE")
	for _, n in { "ConcD", "Conc", "Dark", "Yellow", "Rubber" } do
		putAll("^W" .. n .. "%d$", quay[1][n], port.Quay, if n:sub(1, 4) == "Conc" then nil else 1150)
	end
	for _, m in quay do
		keep(m)
	end
	-- painted lines and lamps, one mesh for every colour
	local function byColour(group, names, map, near)
		local sample, old = {}, {}
		for _, p in group:GetChildren() do
			if names[p.Name] and p.Material ~= Enum.Material.Concrete then
				local key = map[p.Color:ToHex()]
				assert(key, "unknown colour " .. p.Color:ToHex())
				sample[key] = p
				table.insert(old, p)
			end
		end
		for _, key in map do
			putAll(key, sample[key], group, near)
		end
		for _, p in old do
			keep(p)
		end
	end
	byColour(air.Markings, { Mark = true }, { e8e8e2 = "^KAW", dea82e = "^KAY", ["4e4b45"] = "^KAD", be3c30 = "^KAR" })
	byColour(air.Lights, { Light = true }, { ["50ff78"] = "^LG", ["4682ff"] = "^LB", ff3c32 = "^LR", ffc45c = "^LA", fff4d6 = "^LW" })
	byColour(port.Markings, { Line = true, Lane = true, Edge = true, RailLine = true }, { e2e2dc = "^KPW", dea82e = "^KPY" }, 2300)
	-- hill road
	for _, job in { { "Edge", "^RE", 1700 }, { "Line", "^RL", 1700 }, { "Post", "^RP", 1300 } } do
		putAll(job[2], port.HillRoad[job[1]], port.HillRoad, job[3])
		for _, p in port.HillRoad:GetChildren() do
			if p.Name == job[1] then
				keep(p)
			end
		end
	end
	packTrees(air.Trees, "Airport")
	packTrees(port.Props, "Port")
	-- carrier: big rails stay far, the small ones are drawn only near
	for _, n in { "BFBow__SteelD", "BFMid__SteelD", "BFAft__SteelD", "BJMid__SteelD", "BJMid__SteelL" } do
		local p = ship.Details[n]
		put("X0_" .. n, p, p.CFrame, ship.Details, 2600, n)
		put("X1_" .. n, p, p.CFrame, ship.Details, 1000, n .. "_Small")
		keep(p)
	end
	-- port ships and cranes: rails without hidden faces
	for _, m in port:GetDescendants() do
		local mesh = m:IsA("Model") and ({ DD = { "SteelD" }, CS = { "SteelD", "White" }, TK = { "SteelD", "White" }, QC = { "SteelD" } })[m.Name]
		if mesh then
			for _, n in mesh do
				local kit = SS.LiteKit[`X0_{m.Name}d__{n}`]
				for _, p in m:GetChildren() do
					if p.Name == n and p:IsA("MeshPart") and not p:GetAttribute("Lite") and (p.Size - kit.Size).Magnitude < 0.6 then
						put(kit.Name, p, p.CFrame, m, p:GetAttribute("Near"), n)
						keep(p)
					end
				end
			end
		end
	end
end

-- RenderFidelity Automatic for the thick parts of the port. Rails, windows, lines and other
-- thin things must stay Precise: far away Automatic turns them into sparkling dots and sheets.
local THICK = {}
for _, n in { "Navy", "NavyD", "Conc", "ConcD", "DeckR", "DeckG", "Blue", "Orange", "RedP", "Steel", "Wood", "WallW", "WallC", "HullK", "HullN", "HullR", "Cont", "CorrY", "CorrB", "CorrW", "CorrG" } do
	THICK[n] = true
end
function L.AutoDetail()
	local n = 0
	for _, p in workspace.World.Port:GetDescendants() do
		if p:IsA("MeshPart") and THICK[p.Name] and not p:GetAttribute("Lite") and p.RenderFidelity == Enum.RenderFidelity.Precise then
			p:SetAttribute("HadPrecise", true)
			p.RenderFidelity = Enum.RenderFidelity.Automatic
			n += 1
			if n % 80 == 0 then
				task.wait()
			end
		end
	end
	return n
end

-- Box collision for every mesh that nothing can touch
function L.BoxCollisions(root)
	local n = 0
	for _, p in root:GetDescendants() do
		if p:IsA("MeshPart") and not p.CanCollide and p.CollisionFidelity ~= Enum.CollisionFidelity.Box then
			p.CollisionFidelity = Enum.CollisionFidelity.Box
			n += 1
			if n % 150 == 0 then
				task.wait()
			end
		end
	end
	return n
end

return L
