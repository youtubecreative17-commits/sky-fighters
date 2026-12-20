-- Edit-time forest placement for the WorldGen islands. Writes packed cells straight into
-- ReplicatedStorage.ForestData; the client (VegetationLOD) builds the trees near the camera.
-- Usage: require(ForestPlacer:Clone())(G) where G = WorldGen with computed data.
return function(G)
	local RS = game:GetService("ReplicatedStorage")
	local Codec = require(RS.Shared.VegetationCodec:Clone())
	local data = RS.ForestData
	local CELL = 600
	local kinds, size = {}, {}
	for _, m in ipairs(RS.ForestMeshes:GetChildren()) do
		kinds[m.Name] = m:GetAttribute("Kind")
		size[m.Name] = m.Size
	end
	-- parts of every plant: mesh, centre above the ground, sideways offset, colour
	local C = Color3.fromRGB
	local P = {
		Palm = {
			{ "Palm_Trunk", Vector3.new(0, 20, 0), C(112, 94, 72) },
			{ "Palm_Leaves", Vector3.new(-1.99, 39.3, 0.07), C(66, 104, 42) },
		},
		Broadleaf = {
			{ "Broadleaf_Trunk", Vector3.new(0, 12, 0), C(82, 66, 48) },
			{ "Broadleaf_Canopy", Vector3.new(1.67, 29.7, 0), C(46, 84, 34) },
		},
		Jungle = {
			{ "Jungle_Trunk", Vector3.new(0, 20, 0), C(86, 70, 54) },
			{ "Jungle_Canopy", Vector3.new(2.88, 46.6, 0.97), C(38, 74, 32) },
		},
		Pine = {
			{ "Pine_Trunk", Vector3.new(0, 31.5, 0), C(78, 62, 46) },
			{ "Pine_Needles", Vector3.new(1.68, 39.9, 0.63), C(34, 64, 40) },
		},
		Bush = { { "Bush", Vector3.new(0, 2.6, 0), C(54, 92, 38) } },
	}
	local cells, counts = {}, { Palm = 0, Broadleaf = 0, Jungle = 0, Pine = 0, Bush = 0 }
	local rng = Random.new(31)
	local parts = 0

	local function plant(kind, x, y, z, scale)
		local yaw = rng:NextNumber(0, math.pi * 2)
		local rot = CFrame.Angles(0, yaw, 0)
		local shade = rng:NextNumber(-0.16, 0.16)
		local yellow = rng:NextNumber(-0.03, 0.05)
		local cx, cz = x // CELL, z // CELL
		local key = cx .. "_" .. cz
		local cell = cells[key]
		if not cell then
			cell = { cx = (cx + 0.5) * CELL, cz = (cz + 0.5) * CELL, items = {} }
			cells[key] = cell
		end
		for _, p in ipairs(P[kind]) do
			local c = p[3]
			table.insert(cell.items, {
				kind = kinds[p[1]],
				position = Vector3.new(x, y, z) + rot:VectorToWorldSpace(p[2] * scale),
				yaw = yaw,
				scale = scale,
				color = Color3.new(math.clamp(c.R * (1 + shade) + yellow, 0, 1), math.clamp(c.G * (1 + shade) + yellow * 0.5, 0, 1), math.clamp(c.B * (1 + shade), 0, 1)),
			})
			parts += 1
		end
		counts[kind] += 1
	end

	-- big rocks occupy space: do not grow trees inside them
	local rockParams = OverlapParams.new()
	rockParams.FilterType = Enum.RaycastFilterType.Include
	rockParams.FilterDescendantsInstances = { workspace.World.Environment }

	local noise = math.noise
	local t0 = os.clock()
	for _, name in ipairs(G.Order) do
		local isl = G.Islands[name]
		local S = if name == "Main" then 43 elseif name == "Airfield" then 41 else 37
		local seed = isl.seed
		for gx = isl.cx - isl.hx, isl.cx + isl.hx, S do
			for gz = isl.cz - isl.hz, isl.cz + isl.hz, S do
				local x = gx + rng:NextNumber(-0.5, 0.5) * S
				local z = gz + rng:NextNumber(-0.5, 0.5) * S
				local h, water = G.Height(x, z)
				if h < 3 or h > 1000 or water ~= 0 then
					continue
				end
				if x < 0 and z > 0 and G.RunwayWeight(x, z) > 0.45 then
					continue
				end
				if x > 900 and z < 0 and z > -1400 and G.PortWeight(x, z) > 0.4 then
					continue
				end
				local slope = math.max(math.abs(G.Height(x + 8, z) - G.Height(x - 8, z)), math.abs(G.Height(x, z + 8) - G.Height(x, z - 8))) / 16
				if slope > 0.95 then
					continue
				end
				local mat = G.Material(x, z, h, slope, water)
				if mat == Enum.Material.Snow or mat == Enum.Material.Rock or mat == Enum.Material.Slate or mat == Enum.Material.Basalt then
					-- a few lone trees on rocky ground
					if mat ~= Enum.Material.Snow and h > 60 and slope < 0.8 and rng:NextNumber() < 0.06 then
						plant("Pine", x, h - 1, z, rng:NextNumber(0.5, 0.8))
					end
					continue
				end
				-- forest patches with clearings; valleys are denser than ridges
				local around = (G.Height(x + 120, z) + G.Height(x - 120, z) + G.Height(x, z + 120) + G.Height(x, z - 120)) / 4
				local valley = math.clamp((around - h) / 40, -1, 1)
				local f = noise(x / 520, z / 520, seed + 31) + 0.45 * noise(x / 150, z / 150, seed + 32) + 0.22 * valley - 0.25 * math.max(slope - 0.5, 0)
				local r = rng:NextNumber()
				local kind, scale
				if mat == Enum.Material.Sand or h < 13 then
					-- beach palms in groups
					local g = noise(x / 130, z / 130, seed + 40)
					if g > -0.14 and r < 0.8 and h > 3.4 then
						kind, scale = "Palm", rng:NextNumber(0.85, 1.35)
					end
				else
					local density = math.clamp((f + 0.22) * 2.6, 0.03, 0.97)
					-- conifers replace the jungle with height
					local pine = math.clamp((h - 190 + 90 * noise(x / 300, z / 300, seed + 50)) / 170, 0, 1)
					if h > 620 then
						density *= math.clamp((900 - h) / 280, 0, 1) * 0.7
					end
					if r < density then
						local q = rng:NextNumber()
						if rng:NextNumber() < pine then
							kind, scale = "Pine", rng:NextNumber(0.75, 1.45) * (if h > 600 then 0.75 else 1)
						elseif h < 40 and q < 0.42 then
							kind, scale = "Palm", rng:NextNumber(0.9, 1.4)
						elseif q < 0.62 then
							kind, scale = "Jungle", rng:NextNumber(0.85, 1.55)
						else
							kind, scale = "Broadleaf", rng:NextNumber(0.95, 1.6)
						end
					elseif r < density + 0.10 then
						kind, scale = "Bush", rng:NextNumber(0.8, 1.7)
					end
				end
				if kind then
					local blocked = #workspace:GetPartBoundsInRadius(Vector3.new(x, h + 6, z), 4, rockParams) > 0
					if not blocked then
						plant(kind, x, h - 1 - slope * 3, z, scale)
					end
				end
			end
			if os.clock() - t0 > 0.15 then
				task.wait()
				t0 = os.clock()
			end
		end
	end

	data:ClearAllChildren()
	local bytes, n, biggest = 0, 0, 0
	for key, c in pairs(cells) do
		local v = Instance.new("StringValue")
		v.Name = "Cell_" .. key
		v.Value = Codec.Encode(c.items, c.cx, c.cz)
		v:SetAttribute("CenterX", c.cx)
		v:SetAttribute("CenterZ", c.cz)
		v.Parent = data
		bytes += #v.Value
		n += 1
		biggest = math.max(biggest, #c.items)
	end
	counts.parts, counts.bytes, counts.cells, counts.biggestCell = parts, bytes, n, biggest
	return counts
end
