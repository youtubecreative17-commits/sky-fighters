-- Adds the F-117 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_f117.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 135062881953697 -- cards.png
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
-- replaces a text that is there exactly once
local function swap(s: LuaSourceContainer, old: string, new: string)
	local src = SES:GetEditorSource(s)
	for _, job in jobs do
		src = if job[1] == s then job[2] else src
	end
	local a, b = string.find(src, old, 1, true)
	assert(a and b, s.Name .. ": missing " .. old)
	assert(not string.find(src, old, b + 1, true), s.Name .. ": twice " .. old)
	table.insert(jobs, { s, string.sub(src, 1, a - 1) .. new .. string.sub(src, b + 1) })
end
add(shared.PlaneConfig, "PlaneConfig.Planes = {", "} :: { [string]: Plane }", [==[
	F117 = {
		Id = "F117", Item = "plane_f117", Title = "F-117", Text = "Чёрный невидимка, бомбы спрятаны внутри", Template = "JetTemplate_F117", Model = "F117",
		Nozzles = { Vector3.new(-2, -0.6, 8.8), Vector3.new(2, -0.6, 8.8) },
		Pins = {
			Sticker = Vector3.new(-1.3, -0.3, -12), Skin = Vector3.new(-6, -0.8, 1), Canopy = Vector3.new(0, 2.2, -10.2),
			Emblem = Vector3.new(-1.6, 1.2, 13.3), Trail = Vector3.new(-2, -0.6, 8.6),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_f117 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]==])
-- speed, turning, health, price and GroundDamage are chosen by Claude (2 Jan); the real one is slower than sound; easy to change here
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tF117 = 1120,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tF117 = 0.95,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tF117 = 95,")
add(shared.PlaneConfig, "PlaneConfig.GroundDamage = {", " ", " F117 = 1.5,")
add(shared.ShopCatalog, 'Id = "plane_su25"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_f117", Slot = "Plane", Title = "F-117", Text = "Чёрный невидимка, бомбы спрятаны внутри", Price = 30000, Image = "" },\n')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", [==[

	-- no tail planes: the flaps at the wing and the two fins do their work; one door per bay
	F117 = {
		Legs = { GearNose = rad(96), GearMainL = rad(92), GearMainR = rad(92) },
		Smoke = true, Elevons = true, Fins = 0.6,
		Bays = { Rocket1 = { "BayR" }, Rocket3 = { "BayR" }, Bomb1 = { "BayR" }, Rocket2 = { "BayL" }, Rocket4 = { "BayL" }, Bomb2 = { "BayL" } },
	},]==])
add(client.JetParts, "local DOORS: { [string]: number } = {", " }\n", ", BayL = rad(95), BayR = -rad(95)")
-- ELEVONS: looked through again when it is my turn (the Mirage and the Typhoon have them too)
swap(client.JetParts, '\tFins: number?,', "\tElevons: boolean?, -- no tail planes: the flaps of the wing also pull the nose up\n\tFins: number?,")
add(client.Hangar, 'real("TORNADO"),', "\n}", '\n\treal("F117"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_f117"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
