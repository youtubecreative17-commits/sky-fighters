-- Adds the F-22 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_f22.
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
	F22 = {
		Id = "F22", Item = "plane_f22", Title = "F-22", Text = "Самый поворотливый, ракеты внутри", Template = "JetTemplate_F22", Model = "F22",
		Nozzles = { Vector3.new(-1.134, -0.87, 10.4), Vector3.new(1.134, -0.87, 10.4) },
		Pins = {
			Sticker = Vector3.new(-1.2, -1.15, -13.2), Skin = Vector3.new(-7, -0.8, 4), Canopy = Vector3.new(0, 1.6, -11),
			Emblem = Vector3.new(-3.6, 1.5, 7), Trail = Vector3.new(-1.134, -0.87, 10.2),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://89832212455001",
		Cards = { plane_f22 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]==])
add(shared.ShopCatalog, 'Id = "plane_f35"', "\n", '\n\t\t\t{ Id = "plane_f22", Slot = "Plane", Title = "F-22", Text = "Самый поворотливый, ракеты внутри", Price = 150000, Image = "" },')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", [==[

	-- 12 rockets, 8 places: 3 in each main bay, 1 in each side bay
	F22 = {
		Legs = { GearNose = rad(96), GearMainL = rad(92), GearMainR = rad(92) },
		Bays = {
			Rocket1 = { "Bay1R", "BayMidR" }, Rocket3 = { "Bay1R", "BayMidR" }, Rocket5 = { "Bay1R", "BayMidR" }, Rocket7 = { "BaySideR" },
			Rocket2 = { "Bay1L", "BayMidL" }, Rocket4 = { "Bay1L", "BayMidL" }, Rocket6 = { "Bay1L", "BayMidL" }, Rocket8 = { "BaySideL" },
		},
	},]==])
add(client.JetParts, "local DOORS: { [string]: number } = {", " }\n", ", BayMidL = rad(92), BayMidR = -rad(92)")
add(client.JetParts, "for nozzle, whole in s.nozzles do", "\nend\n", [==[

	-- flat nozzles: the flaps turn the thrust with the elevators and close a little without the afterburner
	local tilt, shut = pitch * 0.7, (1 - s.narrow) * 0.5
	for _, side in { "L", "R" } do
		turn(s, "NozUp" .. side, tilt + shut)
		turn(s, "NozLow" .. side, tilt - shut)
	end]==])
add(client.Hangar, 'real("F35"),', "\n", '\n\treal("F22"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_f22"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
