-- Edit-time placement of the Blender rocks (ServerStorage.RockTemplates) on the
-- terrain made by WorldGen. Usage: require(RockPlacer:Clone())(G) where G = WorldGen with data.
return function(G)
	local templates = game.ServerStorage.RockTemplates
	local env = workspace.World.Environment
	local old = env:FindFirstChild("Rocks")
	if old then
		old:Destroy()
	end
	local root = Instance.new("Folder")
	root.Name = "Rocks"
	local cells, counts = {}, {}
	local rng = Random.new(2026)
	local taken = {}

	local function grad(x, z)
		local gx = (G.Height(x + 10, z) - G.Height(x - 10, z)) / 20
		local gz = (G.Height(x, z + 10) - G.Height(x, z - 10)) / 20
		return gx, gz, math.sqrt(gx * gx + gz * gz)
	end
	local function blocked(x, z)
		if x < 0 and z > 0 and G.RunwayWeight(x, z) > 0.05 then
			return true
		end
		if x > 900 and z < 0 and z > -1400 and G.PortWeight(x, z) > 0.05 then
			return true
		end
		local _, w = G.Height(x, z)
		return w ~= 0
	end
	local function inCanyon(x, z)
		return z > -7000 and z < 500 and math.abs(x - G.CanyonX(z)) < 190
	end
	-- keeps rocks of one kind apart
	local function free(kind, x, z, d)
		for _, p in ipairs(taken[kind] or {}) do
			if (p[1] - x) ^ 2 + (p[2] - z) ^ 2 < d * d then
				return false
			end
		end
		taken[kind] = taken[kind] or {}
		table.insert(taken[kind], { x, z })
		return true
	end
	local function put(name, cf, scale, shadow)
		local p = templates[name]:Clone()
		p.Size *= scale
		p.CFrame = cf
		p.CastShadow = shadow
		local k = rng:NextNumber(-0.09, 0.04)
		local warm = rng:NextNumber(-0.025, 0.005)
		p.Color = Color3.new(math.clamp(0.45 + k + warm, 0, 1), math.clamp(0.43 + k, 0, 1), math.clamp(0.39 + k - warm, 0, 1))
		p.Material = Enum.Material.Rock
		local key = (cf.X // 1000) .. "_" .. (cf.Z // 1000)
		local cell = cells[key]
		if not cell then
			cell = Instance.new("Model")
			cell.Name = "Rocks_" .. key
			cell.Parent = root
			cells[key] = cell
		end
		p.Parent = cell
		counts[name] = (counts[name] or 0) + 1
	end
	local function cliff(x, z, gx, gz, s, scale, sink)
		local h = G.Height(x, z)
		local name = if rng:NextNumber() < 0.5 then "SF_Cliff_A" else "SF_Cliff_B"
		local size = templates[name].Size * scale
		-- average slope over the footprint, so the slab lies in the wall instead of hanging on it
		local r = size.Y * 0.35
		local ax = (G.Height(x + r, z) - G.Height(x - r, z)) / (2 * r)
		local az = (G.Height(x, z + r) - G.Height(x, z - r)) / (2 * r)
		local n = Vector3.new(-(gx + ax) / 2, 1, -(gz + az) / 2).Unit
		local pos = Vector3.new(x, h - size.Y * sink, z) - n * size.Z * 0.30
		local cf = CFrame.lookAt(pos, pos + n) * CFrame.Angles(0, 0, math.rad(rng:NextNumber(-9, 9)))
		-- every point of the back side must be under the ground: push the slab in, or skip it
		local function gap()
			local worst = -1e9
			for u = -1, 1 do
				for v = -1, 1 do
					local p = cf:PointToWorldSpace(Vector3.new(u * size.X * 0.36, v * size.Y * 0.38, size.Z * 0.12))
					worst = math.max(worst, p.Y - G.Height(p.X, p.Z))
				end
			end
			return worst
		end
		local pushed = 0
		for _ = 1, 6 do
			local g = gap()
			if g <= 2 then
				break
			end
			local d = math.min(g * 0.6, size.Z * 0.15)
			cf -= n * d
			pushed += d
		end
		if gap() > 4 or pushed > size.Z * 0.45 then
			return
		end
		if rng:NextNumber() < 0.5 then
			cf *= CFrame.Angles(0, math.pi, 0)
		end
		put(name, cf, scale, true)
	end

	-- canyon walls
	for side = -1, 1, 2 do
		local z = -300
		while z > -6400 do
			local target = rng:NextNumber(60, 130)
			local off = 100
			while off < 420 and G.Height(G.CanyonX(z) + side * off, z) < target do
				off += 6
			end
			local x = G.CanyonX(z) + side * off
			local gx, gz, s = grad(x, z)
			if off < 420 and s > 0.7 and not blocked(x, z) and not blocked(x + side * 60, z) then
				cliff(x, z, gx, gz, s, rng:NextNumber(0.8, 1.25), 0.02)
			end
			z -= rng:NextNumber(110, 230)
		end
		task.wait()
	end

	local t0 = os.clock()
	for _, name in ipairs(G.Order) do
		local isl = G.Islands[name]
		local area = isl.hx * isl.hz * 4
		for _ = 1, area // 2600 do
			local x = isl.cx + rng:NextNumber(-isl.hx, isl.hx)
			local z = isl.cz + rng:NextNumber(-isl.hz, isl.hz)
			local h = G.Height(x, z)
			if h > -23 and not inCanyon(x, z) then
				local gx, gz, s = grad(x, z)
				local r = rng:NextNumber()
				if h > 12 and h < 75 and s > 0.95 and r < 0.5 then
					if not blocked(x, z) and free("cliff", x, z, 105) then
						cliff(x, z, gx, gz, s, rng:NextNumber(0.42, 0.72), 0.12)
					end
				-- no big rocks high in the mountains: from afar they load before the terrain and seem to float
				elseif h > 1e6 and s > 1.25 and r < 0.25 then
					if not blocked(x, z) and free("cliff", x, z, 210) then
						cliff(x, z, gx, gz, s, rng:NextNumber(0.9, 1.7), 0.1)
					end
				elseif h < -7 and h > -20 and s > 0.16 and r < 0.10 then
					if not blocked(x, z) and math.noise(x / 1500, z / 1500, 77) > 0.02 and free("stack", x, z, 560) then
						local sc = rng:NextNumber(0.55, 1.15)
						-- one big rock and one or two smaller companions, all with different proportions
						local dirA = rng:NextNumber(0, 6.28)
						for i = 1, rng:NextInteger(1, 3) do
							local k = if i == 1 then sc else sc * rng:NextNumber(0.35, 0.65)
							local v = Vector3.new(k * rng:NextNumber(0.85, 1.6), k * rng:NextNumber(0.6, 1.15), k * rng:NextNumber(0.85, 1.5))
							local d = if i == 1 then 0 else rng:NextNumber(55, 85) * sc
							local sx, sz = x + math.cos(dirA + i) * d, z + math.sin(dirA + i) * d
							local sy = templates.SF_SeaRock.Size.Y * v.Y
							put("SF_SeaRock", CFrame.new(sx, h + sy * 0.36, sz) * CFrame.Angles(math.rad(rng:NextNumber(-9, 9)), rng:NextNumber(0, 6.28), math.rad(rng:NextNumber(-9, 9))), v, true)
						end
						-- fallen rocks around the foot
						for _ = 1, rng:NextInteger(2, 4) do
							local a, d = rng:NextNumber(0, 6.28), rng:NextNumber(38, 75) * sc
							local bx, bz = x + math.cos(a) * d, z + math.sin(a) * d
							put("SF_Boulder_A", CFrame.new(bx, rng:NextNumber(-5, 2), bz) * CFrame.Angles(rng:NextNumber(0, 6), rng:NextNumber(0, 6), 0), rng:NextNumber(0.8, 1.7), false)
						end
					end
				elseif h > -5 and h < 10 and s < 0.5 and r < 0.12 then
					-- groups of beach rocks
					if not blocked(x, z) and free("beach", x, z, 170) then
						for _ = 1, rng:NextInteger(2, 6) do
							local bx, bz = x + rng:NextNumber(-38, 38), z + rng:NextNumber(-38, 38)
							local bh = G.Height(bx, bz)
							if bh > -10 then
								local pick = rng:NextNumber()
								local nm = if pick < 0.4 then "SF_Boulder_A" elseif pick < 0.75 then "SF_Boulder_B" else "SF_Slab"
								local sc = rng:NextNumber(0.35, 1.2)
								local tilt = if nm == "SF_Slab" then 0.15 else 0.6
								put(nm, CFrame.new(bx, bh + templates[nm].Size.Y * sc * 0.18, bz) * CFrame.Angles(rng:NextNumber(-tilt, tilt), rng:NextNumber(0, 6.28), rng:NextNumber(-tilt, tilt)), sc, false)
							end
						end
					end
				elseif h > 40 and s > 0.35 and s < 0.9 and r < 0.006 then
					if not blocked(x, z) then
						local sc = rng:NextNumber(0.6, 1.6)
						put(if r < 0.003 then "SF_Boulder_A" else "SF_Boulder_B", CFrame.new(x, h + 2 * sc, z) * CFrame.Angles(rng:NextNumber(-0.6, 0.6), rng:NextNumber(0, 6.28), rng:NextNumber(-0.6, 0.6)), sc, false)
					end
				end
			end
			if os.clock() - t0 > 0.15 then
				task.wait()
				t0 = os.clock()
			end
		end
	end
	root.Parent = env
	return counts
end
