--!native
-- Edit-time generator of the Sky Fighters world, stage 3.1 (five islands).
-- Not used at runtime. North = -Z, East = +X, sea level = 0.
-- 1) Compute(name): macro shape on a 16-stud grid + hydraulic erosion
-- 2) Height(x, z): smooth sample + small detail + runway / port / river / lakes
-- 3) WriteIsland(name): voxels (hollow below Shell, water up to y = 0)
local G = {}

G.Grid = 16
G.Shell = 24
G.SeaFloor = -24
G.SnowLine = 830
G.Chunk = 128

-- canyon centre line: wide sea-level gorge through the main island, south to north,
-- right in front of the player spawn (x = 0, z = 7000, flying north)
G.Canyon = { x = 700, amp = 170, period = 430, width = 130, wall = 120, floor = -15 }
function G.CanyonX(z)
	return G.Canyon.x + G.Canyon.amp * math.sin(z / G.Canyon.period)
end

-- runway axis is turned 30 degrees from north to north-east
G.Runway = { cx = -4300, cz = 3300, yaw = math.rad(30), halfLength = 1600, halfWidth = 640, h = 42, blend = 320 }
G.Port = { x0 = 1450, x1 = 2650, z0 = -900, z1 = -420, h = 14, blend = 260 }
G.Lakes = {
	{ x = 1950, z = -2450, r = 240, level = 172 },
	{ x = -500, z = -1550, r = 200, level = 120 },
}
-- flat river from the first lake to the canyon rim (the waterfall starts there)
G.River = { level = 172, half = 26, points = { {1950,-2450}, {1650,-2610}, {1400,-2510}, {1160,-2690}, {930,-2700} } }

G.Islands = {
	Main = { cx = 300, cz = -3000, rx = 3500, rz = 2650, yaw = 0, hx = 5000, hz = 4000, seed = 11, cliffs = 0.05, coast = 0.30,
		hills = 120, ridge = 170, norm = 1400, drops = 0.9,
		peaks = {
			{ x = -1500, z = -3700, h = 1400, r = 1900 },
			{ x = -2150, z = -2150, h = 1020, r = 1250 },
			{ x = -800, z = -4750, h = 720, r = 1000 },
			{ x = 2250, z = -4000, h = 880, r = 1350 },
			{ x = 3050, z = -2500, h = 520, r = 1000 },
		},
		bays = { { x = -3100, z = -1150, r = 520 }, { x = 4000, z = -3500, r = 560 }, { x = -600, z = -350, r = 420 }, { x = 1600, z = -5900, r = 560 } } },
	Airfield = { cx = -4300, cz = 3300, rx = 1900, rz = 2650, yaw = math.rad(30), hx = 3700, hz = 3900, seed = 23, cliffs = 0.22, coast = 0.22,
		hills = 60, ridge = 90, norm = 700, drops = 0.6,
		peaks = { { x = -5750, z = 2150, h = 300, r = 900 }, { x = -5900, z = 3900, h = 210, r = 800 }, { x = -2850, z = 4500, h = 240, r = 800 } },
		bays = { { x = -2350, z = 3100, r = 420 }, { x = -4650, z = 5950, r = 380 } } },
	Radar = { cx = -7200, cz = -2300, rx = 1150, rz = 1350, yaw = math.rad(-20), hx = 2300, hz = 2300, seed = 37, cliffs = 0.3, coast = 0.26,
		hills = 50, ridge = 120, norm = 700, drops = 0.8,
		peaks = { { x = -7250, z = -2500, h = 520, r = 1050, top = 150 }, { x = -6900, z = -1600, h = 250, r = 600 } },
		bays = { { x = -8250, z = -1700, r = 330 } } },
	East = { cx = 6500, cz = -3700, rx = 1650, rz = 1150, yaw = math.rad(15), hx = 2700, hz = 2400, seed = 41, cliffs = 0.1, coast = 0.34,
		hills = 70, ridge = 150, norm = 800, drops = 0.9,
		peaks = { { x = 6100, z = -3900, h = 640, r = 1100 }, { x = 7150, z = -3450, h = 460, r = 900 } },
		bays = { { x = 6650, z = -2750, r = 400 } } },
	Small = { cx = 2700, cz = 5100, rx = 620, rz = 500, yaw = math.rad(35), hx = 1500, hz = 1400, seed = 53, cliffs = 0.15, coast = 0.30,
		hills = 30, ridge = 60, norm = 400, drops = 0.6,
		peaks = { { x = 2600, z = 5050, h = 170, r = 420 } },
		bays = { { x = 3150, z = 5700, r = 260 } } },
}
G.Order = { "Main", "Airfield", "Radar", "East", "Small" }
-- small rocks in the sea (terrain only): x, z, radius, height
G.Stacks = {
	{ -2300, 600, 110, 70 }, { -1900, 780, 70, 45 }, { 4700, -1500, 170, 110 }, { 4980, -1250, 90, 60 }, { 4250, 700, 130, 80 },
	{ 900, 3600, 120, 55 }, { -1500, 5700, 100, 60 }, { 3900, 4300, 90, 50 }, { -8300, 500, 150, 95 }, { -6100, -4900, 200, 120 },
	{ 4300, -6600, 220, 130 }, { 4550, -6350, 100, 70 }, { 8200, -900, 180, 100 }, { -2700, -7400, 190, 110 },
}

local noise, sqrt, abs, floor, min, max, clamp = math.noise, math.sqrt, math.abs, math.floor, math.min, math.max, math.clamp

local function smooth(t)
	t = clamp(t, 0, 1)
	return t * t * (3 - 2 * t)
end
local function fbm(x, z, s, o)
	local t, a, f, n = 0, 1, 1, 0
	for _ = 1, o do
		t += noise(x * f, z * f, s) * a
		n += a
		a *= 0.5
		f *= 2.03
	end
	return t / n
end
local function ridged(x, z, s, o)
	local t, a, f, n, w = 0, 1, 1, 0, 1
	for _ = 1, o do
		local v = clamp(1 - abs(noise(x * f, z * f, s) * 1.7), 0, 1)
		v *= v * w
		w = clamp(v * 1.6, 0, 1)
		t += v * a
		n += a
		a *= 0.5
		f *= 2.1
	end
	return t / n
end
local function smax(a, b, k)
	local h = clamp(0.5 + 0.5 * (a - b) / k, 0, 1)
	return b + (a - b) * h + k * h * (1 - h)
end
G.fbm, G.smooth = fbm, smooth

local function runwayWeight(x, z)
	local r = G.Runway
	local dx, dz = x - r.cx, z - r.cz
	local c, s = math.cos(r.yaw), math.sin(r.yaw)
	local along = dx * s - dz * c
	local across = dx * c + dz * s
	local ex, ez = max(abs(along) - r.halfLength, 0), max(abs(across) - r.halfWidth, 0)
	return 1 - smooth(sqrt(ex * ex + ez * ez) / r.blend)
end
local function portWeight(x, z)
	local r = G.Port
	local dx, dz = max(r.x0 - x, 0, x - r.x1), max(r.z0 - z, 0, z - r.z1)
	return 1 - smooth(sqrt(dx * dx + dz * dz) / r.blend)
end
-- 0 inside the approach corridor beyond both runway ends, 1 far from it
local function approachKeep(x, z)
	local r = G.Runway
	local dx, dz = x - r.cx, z - r.cz
	local c, s = math.cos(r.yaw), math.sin(r.yaw)
	local along = abs(dx * s - dz * c)
	local across = abs(dx * c + dz * s - 130) -- the runway is 130 studs right of the axis
	if along < 1300 or across > 620 then
		return 1
	end
	return smooth((across - 220) / 400)
end
G.RunwayWeight, G.PortWeight, G.ApproachKeep = runwayWeight, portWeight, approachKeep

-- macro height before erosion
local function macro(isl, x, z)
	local s = isl.seed
	local wx = x + 260 * noise(x / 1100, z / 1100, s + 1.3) + 90 * noise(x / 330, z / 330, s + 2.3)
	local wz = z + 260 * noise(x / 1100, z / 1100, s + 3.3) + 90 * noise(x / 330, z / 330, s + 4.3)
	local dx, dz = wx - isl.cx, wz - isl.cz
	local c, sn = math.cos(isl.yaw), math.sin(isl.yaw)
	local ex, ez = (dx * c + dz * sn) / isl.rx, (-dx * sn + dz * c) / isl.rz
	local d = sqrt(ex * ex + ez * ez) / (1 + isl.coast * 1.6 * fbm(x / 1000, z / 1000, s + 5.1, 4))
	-- approximate distance to the coast in studs, + = inland
	local coast = (1 - d) * min(isl.rx, isl.rz)
	for _, b in ipairs(isl.bays) do
		local bd = sqrt((wx - b.x) ^ 2 + (wz - b.z) ^ 2) - b.r
		coast = -smax(-coast, -bd, 160)
	end
	local cliff = smooth((noise(x / 620, z / 620, s + 7.7) + isl.cliffs) / 0.28)
	if coast < 0 then
		return max(G.SeaFloor - 2, -1.5 + coast * (0.05 + 0.25 * cliff) + 2.5 * noise(x / 140, z / 140, s + 8)), coast
	end
	local inland = smooth(coast / 900)
	local land = 22 + isl.hills * (0.75 + fbm(x / 800, z / 800, s + 9.9, 4)) * (0.35 + 0.65 * inland)
	local mountain = 0
	for i, p in ipairs(isl.peaks) do
		local px, pz = wx - p.x, wz - p.z
		local r = sqrt(px * px + pz * pz)
		local k = r + 1
		-- spurs and ravines radiating from the summit
		local spur = 1 + 0.42 * noise(px / k * 1.9, pz / k * 1.9, i * 3.1 + s + r / 1500)
		local m = max(0, 1 - r / (p.r * spur))
		local v = p.h * (m ^ 1.55)
		if p.top then
			v = min(v, p.h * 0.80 + 0.06 * v)
		end
		mountain = smax(mountain, v, 60)
	end
	local mk = smooth(mountain / 420)
	local rd = ridged(wx / 760, wz / 760, s + 12.5, 5)
	land += mountain * (0.72 + 0.42 * rd) + isl.ridge * rd * inland * (0.6 + 0.6 * mk)
	if isl == G.Islands.Main then
		-- high plateau around the canyon so that the gorge has tall walls
		local off = abs(x - G.CanyonX(z))
		local p = smooth(1 - (off - 300) / 1300) * smooth(coast / 620)
		land = smax(land, p * (255 + 190 * fbm(x / 620, z / 620, s + 15, 4)), 50)
	end
	local width = 380 + (45 - 380) * cliff
	local up = smooth((coast - 85 * (1 - cliff)) / width)
	local beach = 0.6 + min(coast * 0.055, 10)
	local lift = cliff * (16 + 50 * (0.5 + noise(x / 240, z / 240, s + 17)))
	return beach + (land + lift - beach) * up, coast
end

local function carve(x, z, h)
	local k = G.Canyon
	if z > 600 or z < -7000 then
		return h
	end
	local off = abs(x - G.CanyonX(z) + 34 * noise(z / 170, x / 400, 71))
	local w = k.width + 34 * noise(z / 520, 3.3, 72)
	if off >= w + k.wall * 2.4 then
		return h
	end
	if off <= w then
		return min(h, k.floor)
	end
	local t = clamp((off - w) / (k.wall * (1 + 1.4 * max(0, noise(x / 300, z / 300, 73)))), 0, 1)
	-- steep face with two ledges
	local f = t + 0.10 * math.sin(t * math.pi * 4)
	if h <= k.floor then
		return h
	end
	return k.floor + (h - k.floor) * clamp(f, 0, 1)
end

G.Data = {}

-- hydraulic erosion with droplets
local function erode(b, w, d, norm, drops, seed, tick)
	local rng = Random.new(seed)
	local R = 3
	local bo, bw, sum = {}, {}, 0
	for dz = -R, R do
		for dx = -R, R do
			local l = sqrt(dx * dx + dz * dz)
			if l < R then
				table.insert(bo, dz * w + dx)
				table.insert(bw, 1 - l / R)
				sum += 1 - l / R
			end
		end
	end
	for i = 1, #bw do
		bw[i] /= sum
	end
	local nb = #bo
	local rf, wf = buffer.readf32, buffer.writef32
	local sea = 4 / norm
	for n = 1, drops do
		local px, pz = rng:NextNumber(R + 1, w - R - 3), rng:NextNumber(R + 1, d - R - 3)
		local i0 = floor(pz) * w + floor(px)
		if rf(b, i0 * 4) > sea * 4 then
			local dirx, dirz, speed, water, sed = 0, 0, 1, 1, 0
			for _ = 1, 42 do
				local nx, nz = floor(px), floor(pz)
				local idx = nz * w + nx
				local u, v = px - nx, pz - nz
				local a, b1, c, e = rf(b, idx * 4), rf(b, idx * 4 + 4), rf(b, (idx + w) * 4), rf(b, (idx + w) * 4 + 4)
				local gx = (b1 - a) * (1 - v) + (e - c) * v
				local gz = (c - a) * (1 - u) + (e - b1) * u
				local h = a * (1 - u) * (1 - v) + b1 * u * (1 - v) + c * (1 - u) * v + e * u * v
				dirx = dirx * 0.06 - gx * 0.94
				dirz = dirz * 0.06 - gz * 0.94
				local l = sqrt(dirx * dirx + dirz * dirz)
				if l < 1e-9 then
					break
				end
				dirx /= l
				dirz /= l
				px += dirx
				pz += dirz
				if px < R + 1 or pz < R + 1 or px > w - R - 3 or pz > d - R - 3 then
					break
				end
				local mx, mz = floor(px), floor(pz)
				local j = mz * w + mx
				local u2, v2 = px - mx, pz - mz
				local h2 = rf(b, j * 4) * (1 - u2) * (1 - v2) + rf(b, j * 4 + 4) * u2 * (1 - v2) + rf(b, (j + w) * 4) * (1 - u2) * v2 + rf(b, (j + w) * 4 + 4) * u2 * v2
				if h2 < sea then
					break
				end
				local dh = h2 - h
				local cap = max(-dh * speed * water * 5, 0.0004)
				if sed > cap or dh > 0 then
					local dep = dh > 0 and min(dh, sed) or (sed - cap) * 0.3
					sed -= dep
					wf(b, idx * 4, a + dep * (1 - u) * (1 - v))
					wf(b, idx * 4 + 4, b1 + dep * u * (1 - v))
					wf(b, (idx + w) * 4, c + dep * (1 - u) * v)
					wf(b, (idx + w) * 4 + 4, e + dep * u * v)
				else
					local er = min((cap - sed) * 0.35, -dh)
					for q = 1, nb do
						local o = (idx + bo[q]) * 4
						wf(b, o, rf(b, o) - er * bw[q])
					end
					sed += er
				end
				speed = sqrt(max(0, speed * speed - dh * 4))
				water *= 0.985
			end
		end
		if n % 4000 == 0 then
			tick(n / drops)
		end
	end
end

function G.Compute(name, progress)
	local isl = G.Islands[name]
	local S = G.Grid
	local w, d = isl.hx * 2 // S + 1, isl.hz * 2 // S + 1
	local x0, z0 = isl.cx - isl.hx, isl.cz - isl.hz
	local b = buffer.create(w * d * 4)
	local norm = isl.norm
	for k = 0, d - 1 do
		for i = 0, w - 1 do
			local x, z = x0 + i * S, z0 + k * S
			local h = macro(isl, x, z)
			if name == "Main" then
				h = carve(x, z, h)
			end
			buffer.writef32(b, (k * w + i) * 4, h / norm)
		end
		if k % 16 == 0 then
			task.wait()
		end
	end
	erode(b, w, d, norm, floor(w * d * isl.drops), isl.seed, function(f)
		if progress then
			progress(f)
		end
		task.wait()
	end)
	for i = 0, w * d - 1 do
		buffer.writef32(b, i * 4, buffer.readf32(b, i * 4) * norm)
	end
	G.Data[name] = { b = b, w = w, d = d, x0 = x0, z0 = z0 }
	return w, d
end

local function cr(a, b, c, d, t)
	return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
end
local function sample(D, x, z)
	local S = G.Grid
	local fx, fz = (x - D.x0) / S, (z - D.z0) / S
	local i, k = floor(fx), floor(fz)
	if i < 1 or k < 1 or i > D.w - 3 or k > D.d - 3 then
		return -100
	end
	local u, v = fx - i, fz - k
	local b, w = D.b, D.w
	local rf = buffer.readf32
	local o = ((k - 1) * w + i - 1) * 4
	local p = w * 4
	local r0 = cr(rf(b, o), rf(b, o + 4), rf(b, o + 8), rf(b, o + 12), u)
	o += p
	local r1 = cr(rf(b, o), rf(b, o + 4), rf(b, o + 8), rf(b, o + 12), u)
	o += p
	local r2 = cr(rf(b, o), rf(b, o + 4), rf(b, o + 8), rf(b, o + 12), u)
	o += p
	local r3 = cr(rf(b, o), rf(b, o + 4), rf(b, o + 8), rf(b, o + 12), u)
	return cr(r0, r1, r2, r3, v)
end

local function riverDistance(x, z)
	local best = 1e9
	local P = G.River.points
	for i = 1, #P - 1 do
		local ax, az, bx, bz = P[i][1], P[i][2], P[i + 1][1], P[i + 1][2]
		local vx, vz = bx - ax, bz - az
		local t = clamp(((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz), 0, 1)
		local dx, dz = x - ax - vx * t, z - az - vz * t
		best = min(best, dx * dx + dz * dz)
	end
	return sqrt(best)
end

-- final height; second value: water level above the ground (0 = sea, nil = dry)
function G.Height(x, z)
	local h = -100
	for _, D in pairs(G.Data) do
		local v = sample(D, x, z)
		if v > h then
			h = v
		end
	end
	for _, r in ipairs(G.Stacks) do
		local dx, dz = x - r[1], z - r[2]
		if abs(dx) < r[3] * 3 and abs(dz) < r[3] * 3 then
			local dd = sqrt(dx * dx + dz * dz) / (r[3] * (1 + 0.9 * noise(x / 70, z / 70, r[1])))
			local v = if dd < 1 then -4 + r[4] * (1 - dd ^ 3) * (0.8 + 0.7 * noise(x / 45, z / 45, r[2])) + 6 else max(-30, 2 - (dd - 1) * 26)
			h = max(h, v)
		end
	end
	if h <= G.SeaFloor - 1 then
		return h, 0
	end
	local water = 0
	local flat = 0
	if x < 0 and z > 0 then
		local w = runwayWeight(x, z)
		if w > 0 then
			h += (G.Runway.h - h) * w
			flat = w
		end
		if h > 34 then
			h = 34 + (h - 34) * max(approachKeep(x, z), w)
		end
	elseif x > 900 and z < 0 then
		local w = portWeight(x, z)
		if w > 0 then
			h += (G.Port.h - h) * w
			flat = w
		end
	end
	-- small detail, stronger on high ground
	if h > 3 then
		local amp = min(1, (h - 3) / 40) * (1 - flat)
		h += amp * (9 * noise(x / 58, z / 58, 91) + 4 * noise(x / 21, z / 21, 92) + min(h / 900, 1) * 14 * noise(x / 95, z / 95, 93))
	end
	for _, l in ipairs(G.Lakes) do
		local dx, dz = x - l.x, z - l.z
		local dd = sqrt(dx * dx + dz * dz)
		if dd < l.r * 2 then
			dd += 55 * noise(x / 130, z / 130, l.x)
			if dd < l.r then
				h = l.level + 2 - 20 * smooth((l.r - dd) / 70)
				water = l.level
			else
				local t = smooth((dd - l.r) / 170)
				h = (l.level + 3) * (1 - t) + h * t
				if t < 0.5 then
					h = max(h, l.level + 3)
				end
			end
		end
	end
	if x > 800 and x < 2200 and z > -2950 and z < -2200 then
		local rv = G.River
		local rd = riverDistance(x, z) + 8 * noise(x / 60, z / 60, 95)
		if rd < rv.half + 170 and water == 0 and h > rv.level - 70 then
			if rd < rv.half then
				h = rv.level + 2 - 13 * smooth((rv.half - rd) / 14)
				water = rv.level
			else
				local t = smooth((rd - rv.half) / 170)
				local v = (rv.level + 3) * (1 - t) + h * t
				h = if t < 0.35 then max(v, rv.level + 3) else v
			end
		end
	end
	return h, water
end

local M = Enum.Material
function G.Material(x, z, h, slope, water)
	local n = noise(x / 170, z / 170, 101) + 0.45 * noise(x / 52, z / 52, 102)
	local f = noise(x / 23, z / 23, 103)
	if water > 0 and h < water + 3 then
		return if n > 0.1 then M.Sand else M.Ground
	end
	if h < -13 + 5 * n then
		return M.Mud
	end
	if h < 0 then
		return if n + f * 0.5 > 0.42 then M.Slate else M.Sand
	end
	if portWeight(x, z) > 0.96 and x > 900 then
		return M.Pavement
	end
	if slope > 0.98 + 0.28 * n then
		local s = noise(h / 46, x / 700, z / 700) + 0.4 * n + 0.3 * f
		if s > 0.28 then
			return M.Slate
		elseif s < -0.34 then
			return M.Basalt
		end
		return M.Rock
	end
	if h > G.SnowLine + 110 * n - 90 * min(slope, 1) * f then
		return M.Snow
	end
	if h < 9 + 6 * n and slope < 0.6 then
		return M.Sand
	end
	if slope > 0.70 + 0.25 * f then
		return if n > 0.05 then M.Grass elseif n < -0.3 then M.Rock else M.Ground
	end
	if h > 560 + 130 * n then
		return if f > 0.12 then M.Rock elseif n > 0 then M.Grass else M.Ground
	end
	if h < 17 + 8 * f and slope < 0.3 and n > -0.1 then
		return M.Grass
	end
	if n < -0.42 then
		return M.Ground
	elseif n > 0.24 then
		return M.Grass
	end
	return M.LeafyGrass
end

-- returns false when the chunk is open sea
function G.WriteChunk(x0, z0)
	local V = 4
	local N = G.Chunk // V
	local H, W = table.create(N + 2), table.create(N + 2)
	local hi, lo = -1000, 1000
	local wet, wetTop = false, 0
	for i = 0, N + 1 do
		local a, c = table.create(N + 2), table.create(N + 2)
		for k = 0, N + 1 do
			local h, w = G.Height(x0 + (i - 0.5) * V, z0 + (k - 0.5) * V)
			if h < G.SeaFloor then
				h = G.SeaFloor
			end
			a[k + 1] = h
			c[k + 1] = w
			hi = max(hi, h)
			lo = min(lo, h)
			if h < w then
				wet = true
				wetTop = max(wetTop, w)
			end
		end
		H[i + 1] = a
		W[i + 1] = c
	end
	if hi <= G.SeaFloor then
		return false
	end
	local bottom = max(G.SeaFloor - V, floor((lo - G.Shell) / V) * V - V)
	local top = math.ceil(hi / V) * V + V
	if wet then
		top = max(top, wetTop + V)
	end
	local ny = (top - bottom) // V
	local mats, occ, liq = table.create(N), table.create(N), table.create(N)
	for i = 1, N do
		local mi, oi, li = table.create(ny), table.create(ny), table.create(ny)
		for j = 1, ny do
			mi[j] = table.create(N, M.Air)
			oi[j] = table.create(N, 0)
			li[j] = table.create(N, 0)
		end
		for k = 1, N do
			local h, w = H[i + 1][k + 1], W[i + 1][k + 1]
			local a, c, d, e = H[i + 2][k + 1], H[i][k + 1], H[i + 1][k + 2], H[i + 1][k]
			local slope = max(abs(a - c), abs(d - e)) / (2 * V)
			local mat = G.Material(x0 + (i - 0.5) * V, z0 + (k - 0.5) * V, h, slope, w)
			local low = max(bottom, min(h, a, c, d, e) - G.Shell)
			local j0 = max(1, (low - bottom) // V + 1)
			local j1 = min(ny, math.ceil((h - bottom) / V))
			for j = j0, j1 do
				mi[j][k] = mat
				oi[j][k] = clamp((h - (bottom + (j - 1) * V)) / V, 0, 1)
			end
			if h < w then
				-- sea water is 16 studs deep everywhere: thinner layers vanish in terrain LODs
				local from = if w == 0 then max(j1, (-16 - bottom) // V + 1) else j1
				for j = max(1, from), (w - bottom) // V do
					if oi[j][k] < 1 then
						li[j][k] = 1
					end
				end
			end
		end
		mats[i], occ[i], liq[i] = mi, oi, li
	end
	local region = Region3.new(Vector3.new(x0, bottom, z0), Vector3.new(x0 + G.Chunk, top, z0 + G.Chunk))
	workspace.Terrain:WriteVoxelChannels(region, V, { SolidMaterial = mats, SolidOccupancy = occ, LiquidOccupancy = liq })
	return true, hi
end

return G
