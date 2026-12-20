--!strict
-- Builds forest cells near the camera from packed data (ReplicatedStorage.ForestData).
-- Close cells get the full trees, far cells get light ones: one mesh of 60-120 triangles
-- for a whole tree (ReplicatedStorage.ForestMeshesFar). Far islands stay green from the terrain.
-- Trees are not stored in the map: 90 000 instances made the game load for minutes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

if not game:IsLoaded() then
	game.Loaded:Wait()
end

local Codec = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("VegetationCodec"))
local meshFolder = ReplicatedStorage:WaitForChild("ForestMeshes")
local farFolder = ReplicatedStorage:WaitForChild("ForestMeshesFar")
local dataFolder = ReplicatedStorage:WaitForChild("ForestData")

local SHOW_DISTANCE = 2600
local HIDE_DISTANCE = 2900 -- hysteresis so cells don't flicker at the edge
-- closer than this: full trees with trunks, bushes and shadows. Only phones get the
-- light trees; on a computer 3000 is beyond HIDE_DISTANCE, so every tree is full there
local FULL_DISTANCE = if game:GetService("UserInputService").PreferredInput == Enum.PreferredInput.Touch then 700 else 3000
local FULL_HIDE = FULL_DISTANCE + 130
local UPDATE_EVERY = 0.4
local BUILD_BUDGET = 0.003 -- seconds per frame spent on creating trees

type Level = "full" | "far"
type Cell = {
	name: string,
	data: string,
	cx: number,
	cz: number,
	noTerrain: boolean, -- trees on the concrete of the bases
	want: Level?, -- what the distance asks for
	shown: Level?, -- what is in the world now
	models: { [string]: Model }, -- finished models by level
}
type Build = { cell: Cell, level: Level, model: Model, bytes: buffer, count: number, next: number }

local templates: { [string]: { [number]: MeshPart } } = { full = {}, far = {} }
for _, t in ipairs(meshFolder:GetChildren()) do
	templates.full[t:GetAttribute("Kind") :: number] = t :: MeshPart
end
for _, t in ipairs(farFolder:GetChildren()) do
	templates.far[t:GetAttribute("Kind") :: number] = t :: MeshPart
end

local cells: { Cell } = {}
for _, v in ipairs(dataFolder:GetChildren()) do
	table.insert(cells, {
		name = v.Name,
		data = (v :: StringValue).Value,
		cx = v:GetAttribute("CenterX") :: number,
		cz = v:GetAttribute("CenterZ") :: number,
		noTerrain = v:GetAttribute("NoTerrain") == true,
		want = nil,
		shown = nil,
		models = {},
	})
end

local forest = Instance.new("Folder")
forest.Name = "Forest"
forest.Parent = workspace

local function distanceTo(c: Cell): number
	local p = (workspace.CurrentCamera :: Camera).CFrame.Position
	return (Vector2.new(c.cx, c.cz) - Vector2.new(p.X, p.Z)).Magnitude
end

-- With streaming the trees could appear before the ground under them. A cell is
-- shown only when the terrain at its first tree has arrived.
local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
groundParams.FilterDescendantsInstances = { workspace.Terrain }
groundParams.IgnoreWater = true
local probes: { [Cell]: Vector3 } = {}

local function groundLoaded(c: Cell): boolean
	if c.noTerrain then
		return true
	end
	local probe = probes[c]
	if not probe then
		local bytes = Codec.Open(c.data)
		local _, cf = Codec.Read(bytes, 1, c.cx, c.cz)
		probe = cf.Position
		probes[c] = probe
	end
	return workspace:Raycast(probe + Vector3.new(0, 150, 0), Vector3.new(0, -320, 0), groundParams) ~= nil
end

-- puts the wanted level into the world; until it is built the other level stays
local function refresh(c: Cell)
	local level: Level? = nil
	if c.want then
		if c.models[c.want] then
			level = c.want
		else
			local other: Level = if c.want == "full" then "far" else "full"
			level = if c.models[other] then other else nil
		end
	end
	if level == c.shown then
		return
	end
	local before = c.shown
	if level then
		c.models[level].Parent = forest
	end
	if before then
		c.models[before].Parent = nil
	end
	c.shown = level
end

local current: Build? = nil

local function nextBuild(): Build?
	local best: Cell? = nil
	local bestDist = math.huge
	for _, c in ipairs(cells) do
		if c.want and not c.models[c.want] then
			-- an empty place on the map matters more than a better tree
			local d = distanceTo(c) + (if c.shown then SHOW_DISTANCE else 0)
			if d < bestDist then
				best, bestDist = c, d
			end
		end
	end
	if not best then
		return nil
	end
	local bytes, count = Codec.Open(best.data)
	local model = Instance.new("Model")
	model.Name = best.name
	return { cell = best, level = best.want :: Level, model = model, bytes = bytes, count = count, next = 1 }
end

local function buildSome()
	local b = current
	if not b then
		return
	end
	local set = templates[b.level]
	local stopAt = os.clock() + BUILD_BUDGET
	while b.next <= b.count and os.clock() < stopAt do
		local kind, cf, scale, color = Codec.Read(b.bytes, b.next, b.cell.cx, b.cell.cz)
		local template = set[kind] -- far: only the crowns, their mesh holds the trunk too
		if template then
			local part = template:Clone()
			part.Size = template.Size * scale
			local at = template:GetAttribute("At") -- middle of the far mesh from the crown
			part.CFrame = if typeof(at) == "Vector3" then cf * CFrame.new(at * scale) else cf
			-- the far mesh is painted (brown trunk, grey crown), so its colour is made brighter
			local tint = (template:GetAttribute("Tint") or 1) :: number
			part.Color = Color3.new(math.min(color.R * tint, 1), math.min(color.G * tint, 1), math.min(color.B * tint, 1))
			part.Parent = b.model
		end
		b.next += 1
	end
	if b.next > b.count then
		b.cell.models[b.level] = b.model
		refresh(b.cell)
		current = nextBuild()
	end
end

local acc = UPDATE_EVERY
RunService.Heartbeat:Connect(function(dt)
	buildSome()
	acc += dt
	if acc < UPDATE_EVERY then
		return
	end
	acc = 0
	for _, c in ipairs(cells) do
		local d = distanceTo(c)
		local limit = if c.want then HIDE_DISTANCE else SHOW_DISTANCE
		if d < limit and groundLoaded(c) then
			c.want = if d < (if c.want == "full" then FULL_HIDE else FULL_DISTANCE) then "full" else "far"
		else
			c.want = nil
		end
		refresh(c)
	end
	if not current then
		current = nextBuild()
	end
end)
