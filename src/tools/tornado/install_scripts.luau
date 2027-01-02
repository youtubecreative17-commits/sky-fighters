-- Adds the Tornado to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_tornado.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 84585930383054 -- cards.png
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
	TORNADO = {
		Id = "TORNADO", Item = "plane_tornado", Title = "Tornado", Text = "Бомбит на малой высоте, складывает крылья", Template = "JetTemplate_TORNADO", Model = "TORNADO",
		Nozzles = { Vector3.new(-0.873, -0.18, 10.1), Vector3.new(0.873, -0.18, 10.1) },
		Pins = {
			Sticker = Vector3.new(-1.2, -1.3, -8.8), Skin = Vector3.new(-5, 0, 2), Canopy = Vector3.new(0, 1, -7.2),
			Emblem = Vector3.new(-0.2, 2.18, 8.2), Trail = Vector3.new(-0.873, -0.18, 9.9),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_tornado = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
-- speed, turning, health and price are chosen by Claude (2 Jan), between the F-35 and the F-14; easy to change here
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tTORNADO = 2090,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tTORNADO = 0.85,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tTORNADO = 125,")
add(shared.ShopCatalog, 'Id = "plane_f35"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_tornado", Slot = "Plane", Title = "Tornado", Text = "Бомбит на малой высоте, складывает крылья", Price = 50000, Image = "" },\n')
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tTORNADO = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = rad(92) }, Sweep = rad(42), Swept = 380 },")
swap(client.JetParts, "(SWEPT - SPREAD)", "((s.kind.Swept or SWEPT) - SPREAD)")
swap(client.JetParts, "\tFins: number?,", "\tSwept: number?, -- studs/s: the wings are fully back from here, if not SWEPT\n\tFins: number?,")
swap(client.JetParts, '\t\tturn(s, "WingR", -swing * sweep, Vector3.yAxis)\n', [==[
		turn(s, "WingR", -swing * sweep, Vector3.yAxis)
		for _, name in { "Pylon", "Pod" } do -- what hangs on the wing turns back and always looks forward
			turn(s, name .. "L", -swing * sweep, Vector3.yAxis)
			turn(s, name .. "R", swing * sweep, Vector3.yAxis)
		end
]==])
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("TORNADO"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_tornado"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
