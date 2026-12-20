--!strict
-- Life of the sea. The deep water is one flat part with a tiled wave material: sliding it by
-- exactly one tile and jumping back is invisible. The shore meshes swing a little and go up
-- and down, so the edge of the water runs up the beach and back.
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")

local SPEED = 11 -- studs per second
local DIRECTION = Vector3.new(0.88, 0, 0.48).Unit
local SWING, RISE = 3, 0.35

local seas: { [BasePart]: { origin: Vector3, tile: number } } = {}
local shoreParts: { BasePart } = {}
local shoreHome: { CFrame } = {}
local shoreNow: { CFrame } = {}

local function add(part: Instance)
	if part:IsA("BasePart") then
		local tile = part.Parent and part.Parent:GetAttribute("TileStuds")
		seas[part] = { origin = part.Position, tile = if typeof(tile) == "number" then tile else 420 }
	end
end
local function addShore(part: Instance)
	if part:IsA("BasePart") and not table.find(shoreParts, part) then
		table.insert(shoreParts, part)
		table.insert(shoreHome, part.CFrame)
		table.insert(shoreNow, part.CFrame)
	end
end
CollectionService:GetInstanceAddedSignal("SeaSurface"):Connect(add)
CollectionService:GetInstanceRemovedSignal("SeaSurface"):Connect(function(part)
	seas[part :: BasePart] = nil
end)
for _, part in CollectionService:GetTagged("SeaSurface") do
	add(part)
end
CollectionService:GetInstanceAddedSignal("SeaShore"):Connect(addShore)
CollectionService:GetInstanceRemovedSignal("SeaShore"):Connect(function(part)
	local i = table.find(shoreParts, part :: BasePart)
	if i then
		table.remove(shoreParts, i)
		table.remove(shoreHome, i)
		table.remove(shoreNow, i)
	end
end)
for _, part in CollectionService:GetTagged("SeaShore") do
	addShore(part)
end

RunService.PreRender:Connect(function()
	local t = time()
	local shift = DIRECTION * (t * SPEED)
	for part, sea in seas do
		part.Position = sea.origin + Vector3.new(shift.X % sea.tile, 0, shift.Z % sea.tile)
	end
	if #shoreParts > 0 then
		local move = Vector3.new(math.sin(t * 0.55) * SWING, math.sin(t * 0.9) * RISE, math.cos(t * 0.43) * SWING)
		for i, home in shoreHome do
			shoreNow[i] = home + move
		end
		workspace:BulkMoveTo(shoreParts, shoreNow, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
