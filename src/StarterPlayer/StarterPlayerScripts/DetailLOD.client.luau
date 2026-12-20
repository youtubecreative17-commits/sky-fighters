--!strict
-- Draws small things (tag NearDetail, attribute Near = distance in studs) only near the
-- camera. The map sets the tags with ServerStorage.MapTools.Optimizer. Works with streaming.
local CollectionService = game:GetService("CollectionService")

local CELL = 260
local UPDATE_EVERY = 0.25
local HYSTERESIS = 1.08 -- hide a little farther than show, so nothing flickers
-- a computer draws the small things 1.6 times farther than a phone
local FAR = if game:GetService("UserInputService").PreferredInput == Enum.PreferredInput.Touch then 1 else 1.6

type Group = { center: Vector3, distance: number, shown: boolean, parts: { [BasePart]: boolean }, count: number }
local groups: { [string]: Group } = {}
local groupOf: { [BasePart]: string } = {}

local function add(inst: Instance)
	if not inst:IsA("BasePart") or groupOf[inst] then
		return
	end
	local distance = inst:GetAttribute("Near")
	if typeof(distance) ~= "number" or not inst:IsDescendantOf(workspace) then
		return
	end
	local p = inst.Position
	local cx, cy, cz = p.X // CELL, p.Y // CELL, p.Z // CELL
	local key = `{distance}:{cx}:{cy}:{cz}`
	local g = groups[key]
	if not g then
		g = { center = Vector3.new(cx + 0.5, cy + 0.5, cz + 0.5) * CELL, distance = distance, shown = true, parts = {}, count = 0 }
		groups[key] = g
	end
	g.parts[inst] = true
	g.count += 1
	groupOf[inst] = key
	inst.LocalTransparencyModifier = if g.shown then 0 else 1
end

local function remove(inst: Instance)
	local part = inst :: BasePart
	local key = groupOf[part]
	if not key then
		return
	end
	groupOf[part] = nil
	local g = groups[key]
	g.parts[part] = nil
	g.count -= 1
	if g.count <= 0 then
		groups[key] = nil
	end
end

CollectionService:GetInstanceAddedSignal("NearDetail"):Connect(add)
CollectionService:GetInstanceRemovedSignal("NearDetail"):Connect(remove)
for _, inst in CollectionService:GetTagged("NearDetail") do
	add(inst)
end

while true do
	local camera = workspace.CurrentCamera
	if camera then
		local eye = camera.CFrame.Position
		for _, g in groups do
			local d = (g.center - eye).Magnitude
			local show = d < (if g.shown then g.distance * FAR * HYSTERESIS else g.distance * FAR)
			if show ~= g.shown then
				g.shown = show
				for part in g.parts do
					part.LocalTransparencyModifier = if show then 0 else 1
				end
			end
		end
	end
	task.wait(UPDATE_EVERY)
end
