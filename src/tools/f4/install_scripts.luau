-- Adds the F-4 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_f4.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 137858090196648 -- cards.png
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
	F4 = {
		Id = "F4", Item = "plane_f4", Title = "F-4 Phantom", Text = "Тяжёлый и двухместный, несёт ракеты и бомбы", Template = "JetTemplate_F4", Model = "F4",
		Nozzles = { Vector3.new(-1.021, -1.506, 9.5), Vector3.new(1.021, -1.506, 9.5) },
		Pins = {
			Sticker = Vector3.new(-1.05, -1.5, -10), Skin = Vector3.new(-5, -1.5, 2.5), Canopy = Vector3.new(0, 1.2, -8),
			Emblem = Vector3.new(-0.2, 2.05, 10.1), Trail = Vector3.new(-1.021, -1.506, 9.3),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_f4 = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
-- speed, turning, health and price are chosen by Claude (2 Jan): fast in a straight line, turns badly; easy to change here
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tF4 = 2200,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tF4 = 0.75,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tF4 = 115,")
add(shared.ShopCatalog, 'Id = "plane_f16"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_f4", Slot = "Plane", Title = "F-4 Phantom", Text = "Тяжёлый и двухместный, несёт ракеты и бомбы", Price = 40000, Image = "" },\n')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tF4 = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = -rad(92) } },")
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("F4"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_f4"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
