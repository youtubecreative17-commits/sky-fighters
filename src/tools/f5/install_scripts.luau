-- Adds the F-5E to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_f5.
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
	F5 = {
		Id = "F5", Item = "plane_f5", Title = "F-5", Text = "Маленький и вёрткий, для начала", Template = "JetTemplate_F5", Model = "F5",
		Nozzles = { Vector3.new(-0.497, -0.27, 11.1), Vector3.new(0.497, -0.27, 11.1) },
		Pins = {
			Sticker = Vector3.new(-0.8, -0.9, -7.8), Skin = Vector3.new(-3, -0.9, 1.5), Canopy = Vector3.new(0, 1.1, -5.3),
			Emblem = Vector3.new(-0.2, 1.03, 7.4), Trail = Vector3.new(-0.497, -0.27, 10.9),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://113930305052872",
		Cards = { plane_f5 = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
add(shared.ShopCatalog, 'Id = "plane_f15"', "\t\t}", '\t\t\t{ Id = "plane_f5", Slot = "Plane", Title = "F-5", Text = "Маленький и вёрткий, для начала", Price = 10000, Image = "" },\n')
-- main legs: around the axis along the jet, inwards
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tF5 = { Legs = { GearNose = rad(96), GearMainL = rad(92), GearMainR = -rad(92) } },")
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("F5"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_f5"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	copy.Parent = backup
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
