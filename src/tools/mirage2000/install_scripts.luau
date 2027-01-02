-- Adds the Mirage 2000 to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_mirage2000.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 0 -- cards.png
assert(CARD > 0, "put in the picture id first")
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
	MIRAGE2000 = {
		Id = "MIRAGE2000", Item = "plane_mirage2000", Title = "Mirage 2000", Text = "Треугольное крыло, резкие повороты, 6 ракет", Template = "JetTemplate_MIRAGE2000", Model = "MIRAGE2000",
		Nozzles = { Vector3.new(0, -0.66, 11.7) },
		Pins = {
			Sticker = Vector3.new(-0.84, -1.68, -7.7), Skin = Vector3.new(-5, -1.35, 5.8), Canopy = Vector3.new(0, 0.94, -4.5),
			Emblem = Vector3.new(-0.1, 2.85, 9), Trail = Vector3.new(0, -0.66, 11.5),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_mirage2000 = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
-- speed, turning, health and price are chosen by Claude (2 Jan), between the Tornado and the F-14; easy to change here
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tMIRAGE2000 = 2230,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tMIRAGE2000 = 1.2,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tMIRAGE2000 = 90,")
add(shared.ShopCatalog, 'Id = "plane_tornado"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_mirage2000", Slot = "Plane", Title = "Mirage 2000", Text = "Треугольное крыло, резкие повороты, 6 ракет", Price = 55000, Image = "" },\n')
-- main legs: around the axis along the jet, inwards
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tMIRAGE2000 = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = -rad(92) }, Elevons = true },")
-- a plane without tail planes: JetParts waited for StabR for ever
swap(client.JetParts, "\tFins: number?,", "\tElevons: boolean?, -- no tail planes: Flaperon* and Aileron* do pitch and roll, and never hang down as flaps\n\tFins: number?,")
swap(client.JetParts, "local function make(jet: Model): State?\n", [==[
-- a plane with Elevons has no StabR to wait for
local function tailless(jet: Model): boolean
	local kind = KINDS[tostring(jet:GetAttribute("Plane"))]
	return kind ~= nil and kind.Elevons == true
end
local function make(jet: Model): State?
]==])
swap(client.JetParts, 'or not visual:FindFirstChild("StabR") then', 'or not visual:FindFirstChild(if tailless(jet) then "FlaperonR" else "StabR") then')
swap(client.JetParts, '\tturn(s, "FlaperonL", droop - lean)\n\tturn(s, "FlaperonR", droop + lean)\n', [==[
	local lift = 0
	if s.kind.Elevons then
		droop, lift = 0, pitch
	end
	turn(s, "FlaperonL", lift + droop - lean)
	turn(s, "FlaperonR", lift + droop + lean)
]==])
swap(client.JetParts, 'turn(s, "AileronL", low - roll)', 'turn(s, "AileronL", lift + low - roll)')
swap(client.JetParts, 'turn(s, "AileronR", low + roll)', 'turn(s, "AileronR", lift + low + roll)')
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("MIRAGE2000"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_mirage2000"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
