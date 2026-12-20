--!strict
-- Edit-time helper. The forest is stored in ReplicatedStorage.ForestData and is
-- built by the client near the camera. To see all trees in the editor, run in
-- the command bar:  require(game.ServerStorage.MapTools.ForestUnpack:Clone())()
-- The preview is not needed by the game: delete workspace.ForestPreview before
-- saving, otherwise loading becomes very slow again.
local RS = game:GetService("ReplicatedStorage")
local Codec = require(RS.Shared.VegetationCodec)

return function()
	local meshes = {}
	for _, t in ipairs(RS.ForestMeshes:GetChildren()) do
		meshes[t:GetAttribute("Kind")] = t
	end
	local root = Instance.new("Folder")
	root.Name = "ForestPreview"
	root.Parent = workspace
	for _, cell in ipairs(RS.ForestData:GetChildren()) do
		local cx, cz = cell:GetAttribute("CenterX"), cell:GetAttribute("CenterZ")
		local model = Instance.new("Model")
		model.Name = cell.Name
		local b, n = Codec.Open(cell.Value)
		for i = 1, n do
			local kind, cf, scale, color = Codec.Read(b, i, cx, cz)
			local p = meshes[kind]:Clone()
			p.Size = meshes[kind].Size * scale
			p.CFrame = cf
			p.Color = color
			p.Parent = model
		end
		model.Parent = root
		task.wait()
	end
end
