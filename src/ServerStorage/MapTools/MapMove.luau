-- Edit-time: moved the islands closer together (2026-12-15). ALREADY RUN, do not run twice:
-- workspace.World has the attribute MapMoved. Place version 71 is the map before the move.
-- Old builders (WorldGen, RockPlacer, ForestPlacer, AirbaseBuilder, BigCarrierBuilder) still use
-- the old coordinates: after running them, add the offset of the group below.
local M = {}

-- name, x0, x1, z0, z1 of the old place (first match wins), offset x, z
M.Groups = {
	{ "i55", -1840, -1072, 5328, 6096, 1256, -1352 },
	{ "i3", -3248, -2096, -8112, -6704, 1352, 1720 },
	{ "i8", 3536, 5072, -7344, -5808, -280, 2104 },
	{ "i18", -6704, -5424, -5552, -4272, 2408, 2200 },
	{ "i40", 7536, 8752, -1424, -336, -2104, -488 },
	{ "i44", -8752, -7728, -48, 976, 3176, 280 },
	{ "i48", 3824, 4656, 240, 1200, -1048, 280 },
	{ "i52", 496, 1328, 3184, 4016, 104, -1160 },
	{ "i53", 3560, 4272, 3952, 4660, -1336, -776 },
	{ "small", 1648, 4016, 3952, 6080, -1240, -1832 },
	{ "air", -7088, -1584, 208, 6752, 2688, -672 }, -- the airbase island
	{ "west", -8880, -5552, -4016, -560, 3176, 2104 },
}
M.East = { "east", 3700, 9100, -5800, 1300, -856, 3832 }
M.Carrier = Vector3.new(-4500, 0, -952)

-- border between the main island and the east one: z, x
local LINE = { { -5280, 4144 }, { -5024, 4176 }, { -4768, 4048 }, { -4512, 3920 }, { -4256, 3952 }, { -4000, 4080 }, { -3488, 4080 }, { -3232, 4304 }, { -2976, 4304 }, { -2720, 4272 }, { -2464, 4176 }, { -1952, 4144 }, { -1696, 4048 }, { -1440, 4048 }, { -1184, 3952 }, { -928, 3760 }, { -384, 3792 } }
local function lineX(z)
	if z <= LINE[1][1] then
		return LINE[1][2]
	end
	for i = 2, #LINE do
		if z <= LINE[i][1] then
			local a, b = LINE[i - 1], LINE[i]
			return a[2] + (b[2] - a[2]) * (z - a[1]) / (b[1] - a[1])
		end
	end
	return LINE[#LINE][2]
end

-- group of a point of the old map, nil = stays
function M.GroupAt(x, z)
	for _, g in M.Groups do
		if x >= g[2] and x <= g[3] and z >= g[4] and z <= g[5] then
			return g
		end
	end
	if z > -5800 and z < 1300 and x > lineX(z) and x < 9100 then
		return M.East
	end
	return nil
end

local CELL, TILE = 32, 512
local ORIGIN = -9008 -- a multiple of 4
local Y0, Y1 = -64, 832

-- pieces of terrain {x, z, size, group}: whole tiles where one owner, small columns at borders
local function pieces()
	local list = {}
	for tx = 0, 35 do
		for tz = 0, 35 do
			local ox, oz = ORIGIN + tx * TILE, ORIGIN + tz * TILE
			local first = M.GroupAt(ox + 16, oz + 16)
			local same = true
			local own = {}
			for i = 0, 15 do
				for j = 0, 15 do
					local g = M.GroupAt(ox + i * CELL + 16, oz + j * CELL + 16)
					own[i * 16 + j] = g
					if g ~= first then
						same = false
					end
				end
			end
			if same then
				if first then
					table.insert(list, { ox, oz, TILE, first })
				end
			else
				for i = 0, 15 do
					for j = 0, 15 do
						local g = own[i * 16 + j]
						if g then
							table.insert(list, { ox + i * CELL, oz + j * CELL, CELL, g })
						end
					end
				end
			end
		end
	end
	return list
end

function M.Terrain(report)
	local T = workspace.Terrain
	local list = pieces()
	local kept = {}
	for n, p in list do
		local a = Vector3int16.new(p[1] / 4, Y0 / 4, p[2] / 4)
		local b = Vector3int16.new((p[1] + p[3]) / 4 - 1, Y1 / 4 - 1, (p[2] + p[3]) / 4 - 1)
		local r = T:CopyRegion(Region3int16.new(a, b))
		if not r.IsSmooth or r.SizeInCells.Magnitude > 0 then
			table.insert(kept, { r, p })
		end
		if n % (if p[3] == TILE then 4 else 40) == 0 then
			report(`copy {n}/{#list}`)
			task.wait()
		end
	end
	for n, p in list do
		T:FillRegion(Region3.new(Vector3.new(p[1], Y0, p[2]), Vector3.new(p[1] + p[3], Y1, p[2] + p[3])), 4, Enum.Material.Air)
		if n % (if p[3] == TILE then 4 else 40) == 0 then
			report(`clear {n}/{#list}`)
			task.wait()
		end
	end
	for n, k in kept do
		local p = k[2]
		T:PasteRegion(k[1], Vector3int16.new((p[1] + p[4][6]) / 4, Y0 / 4, (p[2] + p[4][7]) / 4), false)
		k[1]:Destroy()
		if n % (if p[3] == TILE then 4 else 40) == 0 then
			report(`paste {n}/{#kept}`)
			task.wait()
		end
	end
end

local function offset(g)
	return Vector3.new(g[6], 0, g[7])
end

local function shift(inst, by)
	if inst:IsA("PVInstance") then
		inst:PivotTo(inst:GetPivot() + by)
	end
end

function M.Rocks()
	local root = workspace.World.Environment.Rocks
	local n = 0
	local fresh = {}
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			local g = M.GroupAt(d.Position.X, d.Position.Z)
			if g then
				local p = d.Position + offset(g)
				local key = `Rocks_{p.X // 1000}_{p.Z // 1000}`
				if not fresh[key] then
					local m = d.Parent:Clone()
					m:ClearAllChildren()
					m.Name = key
					fresh[key] = m
				end
				d.Parent = fresh[key]
				d.CFrame += offset(g)
				n += 1
			end
		end
	end
	for _, m in root:GetChildren() do
		if #m:GetChildren() == 0 then
			m:Destroy()
		end
	end
	for _, m in fresh do
		m.Parent = root
	end
	return n
end

function M.Forest()
	local RS = game:GetService("ReplicatedStorage")
	local Codec = require(RS.Shared.VegetationCodec:Clone())
	local moved, split = 0, 0
	for _, v in RS.ForestData:GetChildren() do
		local cx, cz = v:GetAttribute("CenterX"), v:GetAttribute("CenterZ")
		local b, count = Codec.Open(v.Value)
		local by, order = {}, {}
		local last = nil
		for i = 1, count do
			local kind, cf, scale, color = Codec.Read(b, i, cx, cz)
			local g = M.GroupAt(cf.Position.X, cf.Position.Z) or "stay"
			-- a crown follows its trunk
			if last and (kind == 2 or kind == 4 or kind == 6 or kind == 9) then
				g = last
			end
			last = if kind == 1 or kind == 3 or kind == 5 or kind == 8 then g else nil
			if not by[g] then
				by[g] = {}
				table.insert(order, g)
			end
			local _, yaw = cf:ToOrientation()
			table.insert(by[g], { kind = kind, position = cf.Position, yaw = yaw, scale = scale, color = color })
		end
		if #order == 1 then
			if order[1] ~= "stay" then
				v:SetAttribute("CenterX", cx + order[1][6])
				v:SetAttribute("CenterZ", cz + order[1][7])
				v.Name ..= "_" .. order[1][1]
				moved += count
			end
		else
			split += 1
			for _, g in order do
				local c = v:Clone()
				c.Value = Codec.Encode(by[g], cx, cz)
				if g ~= "stay" then
					c:SetAttribute("CenterX", cx + g[6])
					c:SetAttribute("CenterZ", cz + g[7])
					c.Name ..= "_" .. g[1]
					moved += #by[g]
				end
				c.Parent = v.Parent
			end
			v:Destroy()
		end
	end
	return moved, split
end

function M.Bases()
	local W, SS = workspace.World, game:GetService("ServerStorage")
	local air
	for _, g in M.Groups do
		if g[1] == "air" then
			air = offset(g)
		end
	end
	local function area(root, by)
		if root:IsA("Model") then
			root:PivotTo(root:GetPivot() + by)
		else
			for _, c in root:GetChildren() do
				if c:IsA("PVInstance") then
					shift(c, by)
				else
					area(c, by)
				end
			end
		end
		for name, value in root:GetAttributes() do
			if typeof(value) == "CFrame" then
				root:SetAttribute(name, value + by)
			end
		end
	end
	area(W.Airport, air)
	area(W.AircraftCarrier, M.Carrier)
	workspace.SpawnLocation.CFrame += air
	-- the stored originals and the kit of LiteBuilder
	for _, f in SS.BeforeLite:GetChildren() do
		local by = if f.Name:find("World.Airport", 1, true) then air elseif f.Name:find("AircraftCarrier", 1, true) then M.Carrier else nil
		if by then
			for _, c in f:GetChildren() do
				shift(c, by)
			end
		end
	end
	for _, k in SS.LiteKit:GetChildren() do
		if k.Name:match("^FA") or k.Name:match("^KA") or k.Name:match("^L%u%d$") then
			k:SetAttribute("At", k:GetAttribute("At") + air)
		end
	end
end

function M.Run(report)
	assert(not workspace.World:GetAttribute("MapMoved"), "the map is already moved")
	workspace.World:SetAttribute("MapMoved", true)
	local rocks = M.Rocks()
	local trees, split = M.Forest()
	M.Bases()
	report(`rocks {rocks} trees {trees} split {split}`)
	M.Terrain(report)
	report(`done, rocks {rocks} trees {trees} split {split}`)
end

return M
