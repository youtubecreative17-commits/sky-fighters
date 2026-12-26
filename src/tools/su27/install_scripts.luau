-- The changes in the four scripts of the game (run once in Studio, Edit), made on place version 265.
-- The scripts in Studio are newer than the ones on this branch; the old ones are kept as ScriptBackup.<name>_before_su27.
local SS, RS = game:GetService("ServerStorage"), game:GetService("ReplicatedStorage")
local SP, SES = game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ScriptEditorService")
local list = { PlaneConfig = RS.Shared.PlaneConfig, ShopCatalog = RS.Shared.ShopCatalog, JetParts = SP.JetParts, Hangar = SP.Hangar }
for name, s in list do
	if not SS.ScriptBackup:FindFirstChild(name .. "_before_su27") then
		local copy = s:Clone()
		copy.Name = name .. "_before_su27"
		if copy:IsA("BaseScript") then
			copy.Enabled = false
		end
		copy.Parent = SS.ScriptBackup
	end
end
local function after(s, place: string, new: string)
	local src = s.Source
	local _, stop = string.find(src, place, 1, true)
	assert(stop and not string.find(src, place, stop + 1, true), "the place must be there once: " .. s.Name)
	SES:UpdateSourceAsync(s, function()
		return string.sub(src, 1, stop) .. new .. string.sub(src, stop + 1)
	end)
end
after(list.Hangar, '\treal("SU57"),\n', '\treal("SU27"),\n')
after(list.JetParts, "GearMainR = rad(92) }, Sweep = rad(48) },\n", "\tSU27 = { Legs = { GearNose = rad(96), GearMainL = rad(92), GearMainR = rad(92) } },\n")
after(list.ShopCatalog, 'Text = "Ракеты спрятаны внутри", Price = 40000, Image = "" }, -- the same\n',
	'\t\t\t{ Id = "plane_su27", Slot = "Plane", Title = "Су-27", Text = "Быстрый дальний истребитель", Price = 40000, Image = "" }, -- the same\n')
after(list.PlaneConfig, [[		Cards = { plane_su57 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]], [[	SU27 = {
		Id = "SU27", Item = "plane_su27", Title = "Су-27", Text = "Быстрый дальний истребитель", Template = "JetTemplate_SU27", Model = "SU27",
		Nozzles = { Vector3.new(-2.09, -1.33, 14.8), Vector3.new(2.09, -1.33, 14.8) },
		Pins = {
			Sticker = Vector3.new(-0.9, -0.8, -14.3), Skin = Vector3.new(-8, -0.6, 4), Canopy = Vector3.new(0, 2.3, -10),
			Emblem = Vector3.new(-3.75, 3.5, 10.4), Trail = Vector3.new(-2.09, -1.33, 14.4),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://104017627455567",
		Cards = { plane_su27 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]])
