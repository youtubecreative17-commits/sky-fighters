-- Adds the F-15E to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_f15.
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
	F15 = {
		Id = "F15", Item = "plane_f15", Title = "F-15", Text = "Самый быстрый, двухместный", Template = "JetTemplate_F15", Model = "F15",
		Nozzles = { Vector3.new(-1.187, -0.7, 13.35), Vector3.new(1.187, -0.7, 13.35) },
		Pins = {
			Sticker = Vector3.new(-1, -0.9, -11), Skin = Vector3.new(-7, 0, 3), Canopy = Vector3.new(0, 2.2, -8.3),
			Emblem = Vector3.new(-3.1, 1.1, 11.8), Trail = Vector3.new(-1.187, -0.7, 13),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://105257232362840",
		Cards = { plane_f15 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]==])
add(shared.ShopCatalog, 'Id = "plane_su57"', "\t\t}", '\t\t\t{ Id = "plane_f15", Slot = "Plane", Title = "F-15", Text = "Самый быстрый, двухместный", Price = 40000, Image = "" }, -- the same\n')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tF15 = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = rad(92) } },")
add(client.Hangar, 'real("SU57"),', "\n}", '\n\treal("F15"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_f15"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	copy.Parent = backup
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
