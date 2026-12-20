--!strict
-- Edit-time forest placement on the generated islands.
local Gen = require(game.ServerStorage.MapTools.MapGenerator:Clone())
local templates = game.ServerStorage.TreeTemplates

local Veg = {}

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Include
params.FilterDescendantsInstances = { workspace.Terrain }
params.IgnoreWater = true

local M = Enum.Material
local noTrees = { [M.Snow] = true, [M.Rock] = true, [M.Pavement] = true, [M.Slate] = true, [M.Mud] = true }

local function inRect(r, x, z, pad)
	return x > r.x0 - pad and x < r.x1 + pad and z > r.z0 - pad and z < r.z1 + pad
end

local function folderFor(name: string): Folder
	local map = workspace:FindFirstChild("Map") or Instance.new("Folder")
	map.Name = "Map"
	map.Parent = workspace
	local veg = map:FindFirstChild("Vegetation") or Instance.new("Folder")
	veg.Name = "Vegetation"
	veg.Parent = map
	local f = veg:FindFirstChild(name)
	if f then
		f:Destroy()
	end
	f = Instance.new("Folder")
	f.Name = name
	f.Parent = veg
	return f :: Folder
end

local function place(kind: string, pos: Vector3, rng: Random, parent: Instance)
	local t = templates[kind]:Clone()
	local scale = rng:NextNumber(0.8, 1.3)
	if kind == "SF_Bush" then
		scale = rng:NextNumber(0.7, 1.4)
	end
	t:ScaleTo(scale)
	t:PivotTo(CFrame.new(pos - Vector3.new(0, 1.5 * scale, 0)) * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0))
	for _, p in ipairs(t:GetDescendants()) do
		if p:IsA("BasePart") then
			local k = rng:NextNumber(-0.12, 0.12)
			local c = p.Color
			p.Color = Color3.new(math.clamp(c.R * (1 + k), 0, 1), math.clamp(c.G * (1 + k * 0.7), 0, 1), math.clamp(c.B * (1 + k), 0, 1))
		end
	end
	t.Parent = parent
end

-- Returns counts. Spacing ~ distance between candidate points.
function Veg.Populate(islandName: string, spacing: number?): { [string]: number }
	local isl
	for _, it in ipairs(Gen.Islands) do
		if it.name == islandName then
			isl = it
		end
	end
	assert(isl, "unknown island")
	local S = spacing or 32
	local rng = Random.new(isl.seed * 1000 + 7)
	local parent = folderFor(islandName)
	local counts = { SF_Palm = 0, SF_Broadleaf = 0, SF_JungleTree = 0, SF_Bush = 0 }
	local ex, ez = isl.rx * 1.3, isl.rz * 1.3
	local n = 0
	for x = isl.cx - ex, isl.cx + ex, S do
		for z = isl.cz - ez, isl.cz + ez, S do
			local px = x + rng:NextNumber(-S * 0.45, S * 0.45)
			local pz = z + rng:NextNumber(-S * 0.45, S * 0.45)
			if isl.plateau and inRect(isl.plateau, px, pz, 120) then
				continue
			end
			if isl.port and inRect(isl.port, px, pz, 80) then
				continue
			end
			local hit = workspace:Raycast(Vector3.new(px, 2000, pz), Vector3.new(0, -2100, 0), params)
			if not hit or hit.Position.Y < 2.5 or noTrees[hit.Material] or hit.Normal.Y < 0.72 then
				continue
			end
			local y = hit.Position.Y
			if y > 640 then
				continue
			end
			if isl.canyon then
				local c = isl.canyon
				local centerZ = c.baseZ + c.amp * math.sin(px / c.period)
				if math.abs(pz - centerZ) < c.width * 0.75 and y < 160 then
					continue
				end
			end
			-- forest patches with clearings
			local forest = math.noise(px / 420, pz / 420, isl.seed + 31) + 0.25 * math.noise(px / 90, pz / 90, isl.seed + 32)
			local kind: string? = nil
			if y < 16 or hit.Material == M.Sand then
				if rng:NextNumber() < 0.55 then
					kind = "SF_Palm"
				end
			elseif y < 60 then
				local r = rng:NextNumber()
				if forest > -0.35 and r < 0.9 then
					kind = if rng:NextNumber() < 0.45 then "SF_Palm" elseif rng:NextNumber() < 0.6 then "SF_Broadleaf" else "SF_JungleTree"
				elseif r < 0.2 then
					kind = "SF_Bush"
				end
			else
				local r = rng:NextNumber()
				local density = if y > 450 then 0.45 else 0.95
				if forest > -0.3 and r < density then
					kind = if rng:NextNumber() < 0.55 then "SF_JungleTree" else "SF_Broadleaf"
				elseif r < 0.25 then
					kind = "SF_Bush"
				end
			end
			if kind then
				place(kind, hit.Position, rng, parent)
				counts[kind] += 1
				-- undergrowth next to forest trees
				if kind ~= "SF_Palm" and kind ~= "SF_Bush" and rng:NextNumber() < 0.35 then
					local off = Vector3.new(rng:NextNumber(-14, 14), 0, rng:NextNumber(-14, 14))
					local h2 = workspace:Raycast(hit.Position + off + Vector3.new(0, 60, 0), Vector3.new(0, -120, 0), params)
					if h2 and not noTrees[h2.Material] and h2.Position.Y > 3 then
						place("SF_Bush", h2.Position, rng, parent)
						counts.SF_Bush += 1
					end
				end
			end
			n += 1
			if n % 150 == 0 then
				task.wait()
			end
		end
	end
	return counts
end

return Veg
