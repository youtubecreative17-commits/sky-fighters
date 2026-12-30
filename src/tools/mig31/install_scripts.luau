-- Adds the MiG-31 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_mig31.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 0 -- asset id of cards.png, still to be filled in
assert(CARD > 0, "card id is missing")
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
	MIG31 = {
		Id = "MIG31", Item = "plane_mig31", Title = "МиГ-31", Text = "Самый быстрый, тяжёлый в повороте", Template = "JetTemplate_MIG31", Model = "MIG31",
		Nozzles = { Vector3.new(-1.256, -0.215, 17.65), Vector3.new(1.256, -0.215, 17.65) },
		Pins = {
			Sticker = Vector3.new(-2.93, 0, -4.7), Skin = Vector3.new(-7, 0.6, 5), Canopy = Vector3.new(0, 2.7, -8.3),
			Emblem = Vector3.new(-2.7, 2, 11.7), Trail = Vector3.new(-1.256, -0.215, 17.3),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_mig31 = 0, canopy_gold = 1 },
		EmblemText = "На килях с двух сторон",
	},
]==])
-- speed, turning, health and price are PROPOSED by Claude (30 Dec), not confirmed by the owner
add(shared.PlaneConfig, "PlaneConfig.TopSpeed = {", "\n}", "\n\tMIG31 = 2800,")
add(shared.PlaneConfig, "PlaneConfig.Turn = {", "}", " MIG31 = 0.7 ")
add(shared.PlaneConfig, "PlaneConfig.Health = {", "}", " MIG31 = 130 ")
add(shared.ShopCatalog, 'Id = "plane_f15"', "\t\t}", '\t\t\t{ Id = "plane_mig31", Slot = "Plane", Title = "МиГ-31", Text = "Самый быстрый, тяжёлый в повороте", Price = 80000, Image = "" },\n')
-- the F-15 is the second one now
swap(shared.PlaneConfig, 'Text = "Самый быстрый, двухместный"', 'Text = "Очень быстрый, двухместный"')
swap(shared.ShopCatalog, 'Text = "Самый быстрый, двухместный"', 'Text = "Очень быстрый, двухместный"')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tMIG31 = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = rad(92) } },")
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("MIG31"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_mig31"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
