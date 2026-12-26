-- Adds the F-35A to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_f35.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
-- puts text before the only place of mark that comes after start
local function add(s: LuaSourceContainer, start: string, mark: string, text: string)
	local src = SES:GetEditorSource(s)
	for _, job in jobs do
		src = if job[1] == s then job[2] else src -- two changes in one script
	end
	assert(not string.find(src, text, 1, true), s.Name .. ": already there")
	local _, from = string.find(src, start, 1, true)
	assert(from, s.Name .. ": no start")
	local at = string.find(src, mark, from + 1, true)
	assert(at, s.Name .. ": no mark")
	table.insert(jobs, { s, string.sub(src, 1, at - 1) .. text .. string.sub(src, at) })
end
local shared, client = game:GetService("ReplicatedStorage").Shared, game:GetService("StarterPlayer").StarterPlayerScripts
add(shared.PlaneConfig, "PlaneConfig.Planes = {", "} :: { [string]: Plane }", [==[
	F35 = {
		Id = "F35", Item = "plane_f35", Title = "F-35", Text = "Ракеты и бомбы спрятаны внутри", Template = "JetTemplate_F35", Model = "F35",
		Nozzles = { Vector3.new(0, -0.965, 9.6) },
		Pins = {
			Sticker = Vector3.new(-1.2, -1, -9), Skin = Vector3.new(-5.5, -0.7, 0.5), Canopy = Vector3.new(0, 1.2, -9.9),
			Emblem = Vector3.new(-3.1, 0.6, 6.6), Trail = Vector3.new(0, -0.965, 9.2),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://123386329969870",
		Cards = { plane_f35 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]==])
add(shared.ShopCatalog, 'Id = "plane_f15"', "\t\t}", '\t\t\t{ Id = "plane_f35", Slot = "Plane", Title = "F-35", Text = "Ракеты и бомбы спрятаны внутри", Price = 45000, Image = "" },\n')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", [==[

	-- 10 rockets, 4 places; Rocket1 and Rocket2 hang on the inner doors and turn with them
	F35 = {
		Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = rad(92) },
		Bays = {
			Rocket1 = { "BayInR", "BayOutR" }, Rocket2 = { "BayInL", "BayOutL" }, Rocket3 = { "BayInR", "BayOutR" }, Rocket4 = { "BayInL", "BayOutL" },
			Bomb1 = { "BayInR", "BayOutR" }, Bomb2 = { "BayInL", "BayOutL" },
		},
	},]==])
add(client.JetParts, "local DOORS: { [string]: number } = {", " }\n", ", BayInL = rad(88), BayInR = -rad(88), BayOutL = -rad(96), BayOutR = rad(96)")
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("F35"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_f35"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
