--!strict
-- Edit-time terrain generator for the Sky Fighters map (tropical islands), v2.
-- Ridged mountains with valleys, coastal cliffs, wide beaches, broad turquoise shallows.
-- Not used at runtime. North = -Z, East = +X. Sea level = 0.
local Terrain = workspace.Terrain

local Gen = {}

Gen.MapHalf = 10000
Gen.OuterHalf = 13000      -- sea continues past the battle zone to hide the edge
Gen.WaterDepth = 12        -- thin water layer keeps terrain memory low on phones
Gen.FloorThickness = 4     -- dark sea floor under the open sea
Gen.Voxel = 4
Gen.Chunk = 128            -- studs per WriteVoxels chunk side
Gen.Shell = 24             -- islands are hollow below this depth (invisible from outside)
Gen.SnowLine = 780

Gen.Islands = {
	{ name = "Airbase", cx = -3000, cz = 3600, rx = 2400, rz = 1450, peak = 280, shape = "hills", seed = 11, cliffs = 0.15,
		plateau = { x0 = -4200, x1 = -1800, z0 = 3050, z1 = 3900, h = 40, blend = 260 } },
	{ name = "Mountain", cx = 200, cz = -1200, rx = 2500, rz = 2200, peak = 1250, shape = "mountain", seed = 23, cliffs = 0.05,
		canyon = { baseZ = -1150, amp = 280, period = 520, width = 240, floor = 22 },
		port = { x0 = 300, x1 = 1300, z0 = 450, z1 = 900, h = 12, blend = 200 } },
	{ name = "Radar", cx = -5800, cz = -1400, rx = 1000, rz = 850, peak = 420, shape = "hills", seed = 37, cliffs = 0.25 },
	{ name = "Antenna", cx = 5400, cz = -200, rx = 1150, rz = 950, peak = 380, shape = "hills", seed = 41, cliffs = 0.1 },
	{ name = "SmallNW", cx = -7200, cz = -6400, rx = 400, rz = 320, peak = 200, shape = "hills", seed = 53, cliffs = 0.35 },
	{ name = "SmallN", cx = 2600, cz = -6900, rx = 480, rz = 400, peak = 320, shape = "mountain", seed = 59, cliffs = 0.2 },
	{ name = "SmallNE", cx = 7600, cz = -5200, rx = 360, rz = 320, peak = 160, shape = "hills", seed = 61, cliffs = 0 },
	{ name = "SmallS", cx = -1200, cz = 7600, rx = 320, rz = 280, peak = 120, shape = "hills", seed = 67, cliffs = -0.2 },
	{ name = "SmallSE", cx = 8200, cz = 7200, rx = 380, rz = 340, peak = 180, shape = "hills", seed = 71, cliffs = 0.3 },
	{ name = "SmallW", cx = -8600, cz = 2400, rx = 340, rz = 300, peak = 140, shape = "hills", seed = 73, cliffs = 0.1 },
}

Gen.CarrierPosition = Vector3.new(4600, 0, 5200)

local function fbm(x: number, z: number, seed: number, octaves: number): number
	local total, amp, freq, norm = 0, 1, 1, 0
	for _ = 1, octaves do
		total += math.noise(x * freq, z * freq, seed) * amp
		norm += amp
		amp *= 0.5
		freq *= 2.03
	end
	return total / norm
end

-- ridged multifractal in [0, 1]: sharp crests, soft valleys
local function ridged(x: number, z: number, seed: number, octaves: number): number
	local total, amp, freq, norm, weight = 0, 1, 1, 0, 1
	for _ = 1, octaves do
		local n = 1 - math.abs(math.noise(x * freq, z * freq, seed) * 1.6)
		n = math.clamp(n, 0, 1)
		n *= n
		n *= weight
		weight = math.clamp(n * 1.5, 0, 1)
		total += n * amp
		norm += amp
		amp *= 0.5
		freq *= 2.1
	end
	return total / norm
end

local function smooth(t: number): number
	t = math.clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end

local function rectWeight(r, x: number, z: number): number
	local dx = math.max(r.x0 - x, 0, x - r.x1)
	local dz = math.max(r.z0 - z, 0, z - r.z1)
	local d = math.sqrt(dx * dx + dz * dz)
	return 1 - smooth(d / r.blend)
end

local function islandHeight(isl, x: number, z: number): number?
	-- domain warp so coastlines and ridges are not circular
	local wx = x + 320 * math.noise(x / 1300, z / 1300, isl.seed + 1)
	local wz = z + 320 * math.noise(x / 1300, z / 1300, isl.seed + 2)
	local dx = (wx - isl.cx) / isl.rx
	local dz = (wz - isl.cz) / isl.rz
	local d = math.sqrt(dx * dx + dz * dz)
	d /= 1 + 0.18 * fbm(x / 700, z / 700, isl.seed, 3)
	if d >= 1.5 then
		return nil
	end
	local t = 1 - d
	local cliff = smooth((math.noise(x / 650, z / 650, isl.seed + 7) + (isl.cliffs or 0) - 0.1) / 0.3)

	local h
	if t <= 0 then
		-- broad sandy shallows (turquoise through the water), steeper under cliffs
		h = math.max(-Gen.WaterDepth - Gen.FloorThickness, -1.2 + t * (32 + 90 * cliff))
	else
		local shoreWidth = 0.09 + (0.012 - 0.09) * cliff
		local shore = smooth(t / shoreWidth)
		local base
		if isl.shape == "mountain" then
			local dome = t ^ 1.35
			local r = ridged(wx / 950, wz / 950, isl.seed + 3, 5)
			base = isl.peak * (0.3 * dome + 0.7 * dome * r)
		else
			local r = ridged(wx / 520, wz / 520, isl.seed + 3, 4)
			base = isl.peak * (0.45 * t + 0.55 * t * t) * (0.45 + 0.9 * r)
		end
		local detail = 18 * fbm(x / 120, z / 120, isl.seed + 9, 3) * math.min(1, t * 4)
		local lift = (14 + 46 * (math.noise(x / 260, z / 260, isl.seed + 17) + 0.5)) * cliff -- uneven cliff heights
		h = 1.5 + (lift + base + detail) * shore
	end

	if isl.plateau then
		local w = rectWeight(isl.plateau, x, z)
		if w > 0 then
			h = h + (isl.plateau.h - h) * w
		end
	end
	if isl.port then
		local w = rectWeight(isl.port, x, z)
		if w > 0 then
			h = h + (isl.port.h - h) * w
		end
	end
	if isl.canyon and h > isl.canyon.floor then
		local c = isl.canyon
		local centerZ = c.baseZ + c.amp * math.sin(x / c.period) + 60 * fbm(x / 300, 0, isl.seed + 13, 2)
		local dist = math.abs(z - centerZ)
		local f = 1 - math.clamp(dist / c.width, 0, 1)
		if f > 0 then
			local k = smooth(f * 1.25)
			h = h + (c.floor + 6 * fbm(x / 60, z / 60, 99, 2) - h) * k
		end
	end
	return h
end

function Gen.HeightAt(x: number, z: number): (number, any)
	local best: number = -1000
	local bestIsl = nil
	for _, isl in ipairs(Gen.Islands) do
		local h = islandHeight(isl, x, z)
		if h and h > best then
			best = h
			bestIsl = isl
		end
	end
	return best, bestIsl
end

local M = Enum.Material
local function materialFor(x: number, z: number, h: number, slope: number, isl): Enum.Material
	if h < 0 then
		return M.Sand
	end
	if isl and isl.port and rectWeight(isl.port, x, z) > 0.9 then
		return M.Pavement
	end
	if isl and isl.plateau and rectWeight(isl.plateau, x, z) > 0.9 then
		return M.Grass
	end
	if slope > 0.95 then
		return M.Rock
	end
	if h < 7 and slope < 0.5 then
		return M.Sand
	end
	if h > Gen.SnowLine + 40 * math.noise(x / 200, z / 200, 3) and slope < 1.2 then
		return M.Snow
	end
	if h > 620 and slope > 0.55 then
		return M.Rock
	end
	local n = math.noise(x / 160, z / 160, 7) + 0.3 * math.noise(x / 40, z / 40, 8)
	if n < -0.35 then
		return M.Grass
	elseif n > 0.5 and h < 400 then
		return M.Ground
	end
	return M.LeafyGrass
end

function Gen.Clear()
	Terrain:Clear()
end

function Gen.FillWater(fromIndex: number?, toIndex: number?): number
	local step = 2000
	local n = 0
	local idx = 0
	local half = Gen.OuterHalf
	for x = -half, half - step, step do
		for z = -half, half - step, step do
			idx += 1
			if (not fromIndex or idx >= fromIndex) and (not toIndex or idx <= toIndex) then
				Terrain:FillBlock(CFrame.new(x + step / 2, -Gen.WaterDepth / 2, z + step / 2), Vector3.new(step, Gen.WaterDepth, step), M.Water)
				Terrain:FillBlock(CFrame.new(x + step / 2, -Gen.WaterDepth - Gen.FloorThickness / 2, z + step / 2), Vector3.new(step, Gen.FloorThickness, step), M.Mud)
				n += 1
				task.wait()
			end
		end
	end
	return n
end

local function writeChunk(x0: number, z0: number): boolean
	local V = Gen.Voxel
	local N = Gen.Chunk // V
	local heights = table.create(N + 2)
	local isls = table.create(N + 2)
	local maxH = -1000
	for i = 0, N + 1 do
		local row = table.create(N + 2)
		local irow = table.create(N + 2)
		for k = 0, N + 1 do
			local h, isl = Gen.HeightAt(x0 + (i - 0.5) * V, z0 + (k - 0.5) * V)
			row[k + 1] = h
			irow[k + 1] = isl
			if i >= 1 and i <= N and k >= 1 and k <= N and h > maxH then
				maxH = h
			end
		end
		heights[i + 1] = row
		isls[i + 1] = irow
	end
	if maxH < -Gen.WaterDepth - Gen.FloorThickness - 1 then
		return false
	end
	local yBottom = -(Gen.WaterDepth + Gen.FloorThickness)
	local yTop = math.max(4, math.ceil((maxH + V) / V) * V)
	local ny = (yTop - yBottom) // V
	local mats = table.create(N)
	local occ = table.create(N)
	for i = 1, N do
		local mi = table.create(ny)
		local oi = table.create(ny)
		for j = 1, ny do
			mi[j] = table.create(N)
			oi[j] = table.create(N)
		end
		for k = 1, N do
			local h = heights[i + 1][k + 1]
			local slope = math.max(
				math.abs(heights[i + 2][k + 1] - heights[i][k + 1]),
				math.abs(heights[i + 1][k + 2] - heights[i + 1][k])
			) / (2 * V)
			local x = x0 + (i - 0.5) * V
			local z = z0 + (k - 0.5) * V
			local mat = materialFor(x, z, h, slope, isls[i + 1][k + 1])
			local lowest = math.min(h, heights[i + 2][k + 1], heights[i][k + 1], heights[i + 1][k + 2], heights[i + 1][k])
			local hollowBelow = lowest - Gen.Shell
			for j = 1, ny do
				local vy = yBottom + (j - 1) * V
				local o = math.clamp((h - vy) / V, 0, 1)
				if o > 0 and vy + V < hollowBelow and vy >= 0 then
					mi[j][k] = M.Air
					oi[j][k] = 0
				elseif o > 0 then
					if vy + V <= 0 and o < 1 then
						-- partly filled voxel under water: no air pockets
						if o >= 0.5 then
							mi[j][k] = mat
							oi[j][k] = 1
						elseif vy >= -Gen.WaterDepth then
							mi[j][k] = M.Water
							oi[j][k] = 1
						else
							mi[j][k] = M.Mud
							oi[j][k] = 1
						end
					else
						mi[j][k] = mat
						oi[j][k] = o
					end
				elseif vy + V <= 0 and vy >= -Gen.WaterDepth then
					mi[j][k] = M.Water
					oi[j][k] = 1
				elseif vy < -Gen.WaterDepth then
					mi[j][k] = M.Mud
					oi[j][k] = 1
				else
					mi[j][k] = M.Air
					oi[j][k] = 0
				end
			end
		end
		mats[i] = mi
		occ[i] = oi
	end
	local region = Region3.new(Vector3.new(x0, yBottom, z0), Vector3.new(x0 + Gen.Chunk, yTop, z0 + Gen.Chunk))
	Terrain:WriteVoxels(region, V, mats, occ)
	return true
end

function Gen.BuildIsland(name: string, part: number?, parts: number?): number
	local isl
	for _, it in ipairs(Gen.Islands) do
		if it.name == name then
			isl = it
		end
	end
	assert(isl, "unknown island " .. name)
	local C = Gen.Chunk
	local ex, ez = isl.rx * 1.85 + 400, isl.rz * 1.85 + 400
	local xa = math.floor((isl.cx - ex) / C) * C
	local xb = math.ceil((isl.cx + ex) / C) * C
	local za = math.floor((isl.cz - ez) / C) * C
	local zb = math.ceil((isl.cz + ez) / C) * C
	if part and parts then
		local cols = (xb - xa) // C
		local per = math.ceil(cols / parts)
		local first = xa + (part - 1) * per * C
		xb = math.min(xb, first + per * C)
		xa = first
	end
	local written = 0
	for x = xa, xb - C, C do
		for z = za, zb - C, C do
			if writeChunk(x, z) then
				written += 1
			end
			task.wait()
		end
	end
	return written
end

return Gen
