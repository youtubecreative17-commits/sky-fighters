-- Adds the MiG-21 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_mig21.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
-- puts text before the only place of mark that comes after start
local function add(s: LuaSourceContainer, start: string, mark: string, text: string)
	local src = SES:GetEditorSource(s)
	assert(not string.find(src, text, 1, true), s.Name .. ": already there")
	local _, from = string.find(src, start, 1, true)
	assert(from, s.Name .. ": no start")
	local at = string.find(src, mark, from + 1, true)
	assert(at, s.Name .. ": no mark")
	table.insert(jobs, { s, string.sub(src, 1, at - 1) .. text .. string.sub(src, at) })
end
local shared, client = game:GetService("ReplicatedStorage").Shared, game:GetService("StarterPlayer").StarterPlayerScripts
add(shared.PlaneConfig, "PlaneConfig.Planes = {", "} :: { [string]: Plane }", [==[
	MIG21 = {
		Id = "MIG21", Item = "plane_mig21", Title = "МиГ-21", Text = "Быстрый, но плохо поворачивает", Template = "JetTemplate_MIG21", Model = "MIG21",
		Nozzles = { Vector3.new(0, -1.49, 10.5) },
		Pins = {
			Sticker = Vector3.new(-1, -1.33, -6.3), Skin = Vector3.new(-3.4, -1.33, 2.2), Canopy = Vector3.new(0, 0.57, -5.7),
			Emblem = Vector3.new(-0.15, 0.32, 8.06), Trail = Vector3.new(0, -1.49, 10.3),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://90430463236779",
		Cards = { plane_mig21 = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
add(shared.ShopCatalog, 'Id = "plane_f15"', "\t\t}", '\t\t\t{ Id = "plane_mig21", Slot = "Plane", Title = "МиГ-21", Text = "Быстрый, но плохо поворачивает", Price = 25000, Image = "" },\n')
-- main legs: around the axis along the jet, inwards
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tMIG21 = { Legs = { GearNose = rad(96), GearMainL = rad(92), GearMainR = -rad(92) } },")
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("MIG21"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_mig21"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	copy.Parent = backup
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
