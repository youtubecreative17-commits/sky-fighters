--!native
-- Edit-time builder of the far copy of the world.
-- At low graphics quality Roblox hides everything farther than ~2000 studs from the
-- bounding box of an object. Every far mesh therefore gets tiny corner triangles that
-- stretch its box over the whole map: the camera is always inside, so it is never hidden.
-- The copy lies slightly below the real terrain, which covers it near the player.
local AssetService = game:GetService("AssetService")

local F = {}
F.UNIT = 20 -- studs per mesh unit (SpecialMesh.Scale)
F.HALF = 32000
F.TOP = 6000
F.SEA = -27
F.DEEP = Color3.fromRGB(14, 74, 122)
F.SHALLOW = Color3.fromRGB(58, 178, 186)

local min, max, clamp, floor, noise = math.min, math.max, math.clamp, math.floor, math.noise

local function corners(mesh, v)
	local U = F.UNIT
	for _, c in ipairs({ Vector3.new(-F.HALF, F.SEA - 3, -F.HALF), Vector3.new(F.HALF, F.TOP, F.HALF) }) do
		local p = c / U
		local a = mesh:AddVertex(p)
		local b = mesh:AddVertex(p - Vector3.new(0.01 * math.sign(c.X), 0, 0))
		local d = mesh:AddVertex(p - Vector3.new(0, 0, 0.01 * math.sign(c.Z)))
		local f = mesh:AddTriangle(a, b, d)
		local n = mesh:AddNormal(Vector3.yAxis)
		mesh:SetFaceNormals(f, { n, n, n })
		local uv = mesh:AddUV(Vector2.new(0.001, 0.001))
		mesh:SetFaceUVs(f, { uv, uv, uv })
	end
end

-- grid patch over rect; skips cells that are completely deep water
local function patch(mesh, G, rect, step, uvOf)
	local U = F.UNIT
	local nx, nz = math.ceil((rect.x1 - rect.x0) / step), math.ceil((rect.z1 - rect.z0) / step)
	local H = table.create((nx + 3) * (nz + 3))
	local function h(i, k)
		return H[(k + 1) * (nx + 3) + i + 2]
	end
	for k = -1, nz + 1 do
		for i = -1, nx + 1 do
			local x, z = rect.x0 + i * step, rect.z0 + k * step
			local c = G.Height(x, z)
			local m = c
			for a = -1, 1 do
				for b = -1, 1 do
					if a ~= 0 or b ~= 0 then
						m = min(m, (G.Height(x + a * step * 0.45, z + b * step * 0.45)))
					end
				end
			end
			H[(k + 1) * (nx + 3) + i + 2] = max(c + (m - c) * 0.8 - 4, F.SEA - 1)
		end
		if k % 8 == 0 then
			task.wait()
		end
	end
	local vid, nid, uid = {}, {}, {}
	local function vertex(i, k)
		local q = k * (nx + 1) + i
		if not vid[q] then
			local x, z = rect.x0 + i * step, rect.z0 + k * step
			vid[q] = mesh:AddVertex(Vector3.new(x, h(i, k), z) / U)
			nid[q] = mesh:AddNormal(Vector3.new(h(i - 1, k) - h(i + 1, k), 2 * step, h(i, k - 1) - h(i, k + 1)).Unit)
			uid[q] = mesh:AddUV(uvOf(x, z))
		end
		return q
	end
	local tris = 0
	local function tri(a, b, c)
		local f = mesh:AddTriangle(vid[a], vid[b], vid[c])
		mesh:SetFaceNormals(f, { nid[a], nid[b], nid[c] })
		mesh:SetFaceUVs(f, { uid[a], uid[b], uid[c] })
		tris += 1
	end
	for k = 0, nz - 1 do
		for i = 0, nx - 1 do
			if max(h(i, k), h(i + 1, k), h(i, k + 1), h(i + 1, k + 1)) > F.SEA + 0.5 then
				local a, b, c, d = vertex(i, k), vertex(i + 1, k), vertex(i, k + 1), vertex(i + 1, k + 1)
				-- split along the flatter diagonal
				if math.abs(h(i, k) - h(i + 1, k + 1)) < math.abs(h(i + 1, k) - h(i, k + 1)) then
					tri(a, c, d)
					tri(a, d, b)
				else
					tri(a, c, b)
					tri(b, c, d)
				end
			end
		end
		if k % 12 == 0 then
			task.wait()
		end
	end
	return tris
end

-- bakes the terrain colours of rect into an image
function F.Bake(G, rect, size, forest)
	local img = AssetService:CreateEditableImage({ Size = Vector2.new(size, size) })
	local b = buffer.create(size * size * 4)
	local sx, sz = (rect.x1 - rect.x0) / size, (rect.z1 - rect.z0) / size
	local colors = {}
	local T = workspace.Terrain
	local dr, dg, db = F.DEEP.R * 255, F.DEEP.G * 255, F.DEEP.B * 255
	local wr, wg, wb = F.SHALLOW.R * 255, F.SHALLOW.G * 255, F.SHALLOW.B * 255
	local t0 = os.clock()
	for py = 0, size - 1 do
		local z = rect.z0 + (py + 0.5) * sz
		for px = 0, size - 1 do
			local x = rect.x0 + (px + 0.5) * sx
			local h, w = G.Height(x, z)
			local r, g, bl = dr, dg, db
			if h > -24 then
				local hx, hz = G.Height(x + sx, z), G.Height(x, z + sz)
				local slope = max(math.abs(hx - h) / sx, math.abs(hz - h) / sz)
				if h < 0 then
					local d = clamp(-h / 22, 0, 1) ^ 0.7
					r, g, bl = wr + (dr - wr) * d, wg + (dg - wg) * d, wb + (db - wb) * d
					if h > -3 then
						local f = (h + 3) / 3 * 0.5
						r, g, bl = r + (225 - r) * f, g + (225 - g) * f, bl + (205 - bl) * f
					end
				elseif h < w then
					r, g, bl = 30, 110, 140
				else
					local m = G.Material(x, z, h, slope, w)
					local c = colors[m]
					if not c then
						c = T:GetMaterialColor(m)
						colors[m] = c
					end
					local sh = clamp(0.94 + 0.10 * noise(x / 40, z / 40, 5) + 0.10 * noise(x / 13, z / 13, 6) - 0.10 * min(slope, 1.5), 0.6, 1.1)
					r, g, bl = c.R * 255 * sh, c.G * 255 * sh, c.B * 255 * sh
					if forest then
						local f = forest(x, z, h, slope, m)
						if f > 0 then
							local s = 0.85 + 0.5 * noise(x / 17, z / 17, 8)
							r, g, bl = r + (34 * s - r) * f, g + (70 * s - g) * f, bl + (28 * s - bl) * f
						end
					end
				end
			end
			buffer.writeu32(b, (py * size + px) * 4, bit32.bor(clamp(r, 0, 255) // 1, bit32.lshift(clamp(g, 0, 255) // 1, 8), bit32.lshift(clamp(bl, 0, 255) // 1, 16), 0xFF000000))
		end
		if os.clock() - t0 > 0.2 then
			task.wait()
			t0 = os.clock()
		end
	end
	img:WritePixelsBuffer(Vector2.zero, Vector2.new(size, size), b)
	return img
end

function F.IslandMesh(G, rect, step)
	local mesh = AssetService:CreateEditableMesh()
	local w, d = rect.x1 - rect.x0, rect.z1 - rect.z0
	local tris = patch(mesh, G, rect, step, function(x, z)
		return Vector2.new(clamp((x - rect.x0) / w, 0.001, 0.999), clamp((z - rect.z0) / d, 0.001, 0.999))
	end)
	corners(mesh)
	return mesh, tris
end

-- sea plane out to the horizon + the small rocks
function F.SeaMesh(G, rect)
	local mesh = AssetService:CreateEditableMesh()
	local U = F.UNIT
	local w, d = rect.x1 - rect.x0, rect.z1 - rect.z0
	local function uvOf(x, z)
		return Vector2.new(clamp((x - rect.x0) / w, 0.002, 0.998), clamp((z - rect.z0) / d, 0.002, 0.998))
	end
	local xs = { -F.HALF, -20000, rect.x0, rect.x0 / 2, 0, rect.x1 / 2, rect.x1, 20000, F.HALF }
	local n = mesh:AddNormal(Vector3.yAxis)
	local V, T = {}, {}
	for i, x in ipairs(xs) do
		for k, z in ipairs(xs) do
			V[i * 100 + k] = mesh:AddVertex(Vector3.new(x, F.SEA, z) / U)
			T[i * 100 + k] = mesh:AddUV(uvOf(x, z))
		end
	end
	local function tri(a, b, c)
		local f = mesh:AddTriangle(V[a], V[b], V[c])
		mesh:SetFaceNormals(f, { n, n, n })
		mesh:SetFaceUVs(f, { T[a], T[b], T[c] })
	end
	for i = 1, #xs - 1 do
		for k = 1, #xs - 1 do
			local a, b, c, e = i * 100 + k, (i + 1) * 100 + k, i * 100 + k + 1, (i + 1) * 100 + k + 1
			tri(a, c, e)
			tri(a, e, b)
		end
	end
	local tris = 128
	for _, s in ipairs(G.Stacks) do
		local r = s[3] * 2
		tris += patch(mesh, G, { x0 = s[1] - r, x1 = s[1] + r, z0 = s[2] - r, z1 = s[2] + r }, r / 7, uvOf)
	end
	corners(mesh)
	return mesh, tris
end

function F.Upload(object, kind, name)
	local ok, result, id = pcall(function()
		return AssetService:CreateAssetAsync(object, kind, { Name = name, Description = "Sky Fighters far world" })
	end)
	return ok, result, id
end

function F.Place(parent, name, meshId, textureId)
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	p.Material = Enum.Material.SmoothPlastic
	p.Size = Vector3.one
	p.CFrame = CFrame.identity
	local m = Instance.new("SpecialMesh")
	m.MeshType = Enum.MeshType.FileMesh
	m.MeshId = "rbxassetid://" .. meshId
	m.TextureId = "rbxassetid://" .. textureId
	m.Scale = Vector3.one * F.UNIT
	m.Parent = p
	p.Parent = parent
	return p
end

return F
