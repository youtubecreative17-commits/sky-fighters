-- Edit-time: workspace.World.FarView, a light copy of the islands, bases and sea that Roblox
-- draws from any distance (about 19 000 triangles, 16 draw calls; v9 adds the enemy airbase; T_ parts are the objectives, TargetFx hides them when destroyed).
-- Every mesh has tiny corners 9000 studs away, so its box covers the whole map and it is never
-- culled, also on the lowest graphics quality. The copy lies under the real ground, so near
-- the player it is hidden by the real map.
-- The shape is made from the real terrain: if islands or buildings change, make the meshes again.
-- require(game.ServerStorage.MapTools.FarViewBuilder:Clone()).Build()
-- v10 (20 Dec): the land is pressed down under the military base and the factory pads (v9 was 78717888797133)
-- v11 (20 Dec): also pressed down under the ammo depot (v10 was 90510932326149)
local MODEL, IMAGE = "rbxassetid://92136457305187", "rbxassetid://137626948480628"
-- the picture is brighter than the real ground, so every part is darkened
local TINT = { Land = Vector3.new(0.85, 0.88, 0.8), Sea = Vector3.new(0.2, 0.6, 0.85) }
local F = {}

function F.Build()
	local world = workspace.World
	local old = world:FindFirstChild("FarView")
	if old then
		old:Destroy()
	end
	local source = game:GetObjects(MODEL)[1]
	local view = Instance.new("Model")
	view.Name = "FarView"
	view.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	for _, d in source:GetDescendants() do
		if d:IsA("MeshPart") then
			local p = Instance.new("Part")
			p.Name = d.Name:gsub("SF_Far_", "")
			p.Anchored = true
			p.CanCollide = false
			p.CanQuery = false
			p.CanTouch = false
			p.CastShadow = false
			p.Size = Vector3.one
			p.Material = Enum.Material.Sand -- rough: smooth plastic shines like glass on the hills
			p.Color = Color3.new(1, 1, 1)
			p.CFrame = CFrame.Angles(0, math.pi, 0) -- the import turns the model around
			local m = Instance.new("SpecialMesh")
			m.MeshType = Enum.MeshType.FileMesh
			m.MeshId = d.MeshId
			m.TextureId = IMAGE
			m.VertexColor = TINT[p.Name] or Vector3.new(0.9, 0.9, 0.9)
			-- the mesh box is 180 units = 18 000 studs; the sea reaches four times farther
			m.Scale = Vector3.one * (18000 / d.MeshSize.X) * (if p.Name == "Sea" then 4 else 1)
			m.Parent = p
			p.Parent = view
		end
	end
	source:Destroy()
	view.Parent = world
	return view
end

return F
