-- Edit-time: the sea. World.Ocean.Sea.Sea is one flat part (deep water), World.Ocean.Shore are
-- light meshes along the coasts: foam, turquoise shallows, then exactly the colour of the deep
-- water (vertex colours made from the real depth of the ground). No transparency, so it is cheap.
-- If the coast changes, the meshes must be made again (mesh.py of Claude, scan of the terrain).
-- require(game.ServerStorage.MapTools.SeaBuilder:Clone()).Build()
local CollectionService = game:GetService("CollectionService")
local MODEL = "rbxassetid://93129448751800"
local S = {}
S.Deep = Color3.fromRGB(11, 69, 112) -- matched by eye and numbers to the edge of the shore meshes
S.Tile = 420

function S.Build()
	local MS = game:GetService("MaterialService")
	local v = MS:FindFirstChild("SeaWaves2") or Instance.new("MaterialVariant")
	v.Name = "SeaWaves2"
	v.BaseMaterial = Enum.Material.SmoothPlastic
	v.ColorMap = "rbxassetid://103599412273224"
	v.NormalMap = "rbxassetid://96640377630931"
	v.RoughnessMap = "rbxassetid://122161971268960"
	v.StudsPerTile = S.Tile
	v.Parent = MS

	local ocean = workspace.World.Ocean
	local sea = ocean.Sea.Sea
	sea.MaterialVariant = "SeaWaves2"
	sea.Color = S.Deep
	sea.Position = Vector3.new(0, -1.7, 0) -- top at -1.2; the outer edge of the shore meshes dives under it
	ocean.Sea:SetAttribute("TileStuds", S.Tile)

	local old = ocean:FindFirstChild("Shore")
	if old then
		old:Destroy()
	end
	local shore = Instance.new("Model")
	shore.Name = "Shore"
	local src = game:GetObjects(MODEL)[1]
	local n = 0
	for _, p in src:GetDescendants() do
		if p:IsA("MeshPart") then
			local c = p:Clone()
			c:ClearAllChildren()
			c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow = true, false, false, false, false
			c.Material, c.MaterialVariant, c.Color, c.TextureID = Enum.Material.SmoothPlastic, "SeaWaves2", Color3.new(1, 1, 1), ""
			c.RenderFidelity = Enum.RenderFidelity.Precise
			c.CollisionFidelity = Enum.CollisionFidelity.Box
			-- files made by Claude come in turned around
			c.CFrame = CFrame.Angles(0, math.pi, 0) * p.CFrame
			CollectionService:AddTag(c, "SeaShore")
			c.Parent = shore
			n += 1
		end
	end
	shore.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	shore.Parent = ocean
	return n
end

return S
