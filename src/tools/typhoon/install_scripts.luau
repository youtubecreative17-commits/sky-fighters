-- Adds the Typhoon to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- Works on the scripts as they are now, so other planes may have been added before. Way back: ScriptBackup *_before_typhoon.
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local jobs = {}
local CARD = 73456813157573 -- cards.png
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
	TYPHOON = {
		Id = "TYPHOON", Item = "plane_typhoon", Title = "Typhoon", Text = "Резкий в поворотах, восемь ракет", Template = "JetTemplate_TYPHOON", Model = "TYPHOON",
		Nozzles = { Vector3.new(-0.794, -1.078, 11.9), Vector3.new(0.794, -1.078, 11.9) },
		Pins = {
			Sticker = Vector3.new(-1.35, 0.6, -5), Skin = Vector3.new(-5, -1.1, 3.5), Canopy = Vector3.new(0, 2.2, -6.2),
			Emblem = Vector3.new(-0.2, 1.34, 8.8), Trail = Vector3.new(-0.794, -1.078, 11.7),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_typhoon = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
	},
]==])
-- speed, turning, health and price: proposed on 31 Dec, accepted on 2 Jan
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tTYPHOON = 2250,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tTYPHOON = 1.35,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tTYPHOON = 105,")
add(shared.ShopCatalog, 'Id = "plane_f15"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_typhoon", Slot = "Plane", Title = "Typhoon", Text = "Резкий в поворотах, восемь ракет", Price = 130000, Image = "" },\n')
-- main legs: around the axis along the jet, inwards
add(client.JetParts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\tTYPHOON = { Legs = { GearNose = -rad(96), GearMainL = rad(92), GearMainR = -rad(92) }, Elevators = true, Fore = true },")
-- foreplanes turn the other way round than a tail plane, and the back edge of the wing helps
swap(client.JetParts, "\tFins: number?,", "\tFore: boolean?, -- Stab* stand in front of the wing: nose up = their back edge down, the edge of the wing up\n\tFins: number?,")
swap(client.JetParts, '\tturn(s, "StabL", pitch - mix)\n\tturn(s, "StabR", pitch + mix)\n', [==[
	local tail, up = pitch, 0
	if s.kind.Fore then
		tail, up = -pitch * 0.7, pitch * 0.5
	end
	turn(s, "StabL", tail - mix)
	turn(s, "StabR", tail + mix)
]==])
swap(client.JetParts, '"FlaperonL", droop - lean)', '"FlaperonL", droop - lean + up)')
swap(client.JetParts, '"FlaperonR", droop + lean)', '"FlaperonR", droop + lean + up)')
swap(client.JetParts, '"AileronL", low - roll)', '"AileronL", low - roll + up)')
swap(client.JetParts, '"AileronR", low + roll)', '"AileronR", low + roll + up)')
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("TYPHOON"),')
for _, job in jobs do -- only when all places were found
	local s, new = job[1], job[2]
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_typhoon"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return new end)
end
return #jobs
