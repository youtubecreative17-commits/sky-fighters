-- Adds the Su-25 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_su25.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 134868037567377 -- cards.png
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
	SU25 = {
		Id = "SU25", Item = "plane_su25", Title = "Су-25", Text = "Крепкий штурмовик, бьёт по земле", Template = "JetTemplate_SU25", Model = "SU25",
		Nozzles = { Vector3.new(-1.204, -1.902, 5.95), Vector3.new(1.204, -1.902, 5.95) },
		Pins = {
			Sticker = Vector3.new(-1, -1.3, -7.5), Skin = Vector3.new(-0.9, 0.3, -1.5), Canopy = Vector3.new(0, 0.6, -7.8),
			Emblem = Vector3.new(-0.2, 1.03, 8.3), Trail = Vector3.new(-1.204, -1.902, 5.8),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_su25 = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
-- right behind the opening bracket: the end of these tables looks different after every plane
-- speed, turning, health and price are chosen by Claude close to the A-10 (30 Dec); easy to change here
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tSU25 = 1080,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tSU25 = 0.9,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tSU25 = 155,")
add(shared.PlaneConfig, "PlaneConfig.GroundDamage =", " A10", " SU25 = 1.5,")
add(shared.ShopCatalog, 'Id = "plane_a10"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_su25", Slot = "Plane", Title = "Су-25", Text = "Крепкий штурмовик, бьёт по земле", Price = 22000, Image = "" },\n')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tSU25 = { Legs = { GearNose = rad(96), GearMainL = rad(98), GearMainR = rad(98) }, Elevators = true, Smoke = true },")
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("SU25"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_su25"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
