--!strict
-- A peaceful bot for trying the weapons alone. It is a jet in workspace.Jets like the jet of a
-- player, so the radar, the boxes, hits, smoke and coins treat it the same way. It never
-- shoots by itself, only a rocket on request, to try the flares.
-- Who may turn it on: anybody in Studio; in the published game only the owner, alone on a server.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")

local Config = require(ReplicatedStorage.Shared.CombatConfig)
local FlightConfig = require(ReplicatedStorage.Shared.FlightConfig)
local Combat = require(ServerScriptService.Combat)
local Toggle = ReplicatedStorage.Remotes:WaitForChild("TestBot") :: RemoteEvent
local Notify = ReplicatedStorage.Remotes.CombatNotify :: RemoteEvent
local template = ServerStorage:WaitForChild("JetTemplate") :: Model
local jets = workspace:WaitForChild("Jets")
local parked = workspace:WaitForChild("ParkedJets")

local bot: Model? = nil
local pilot: Player? = nil -- who turned it on
local turn = 0 -- grows with every start and stop, old timers look at it
local centre, angle = Vector3.zero, 0

local function allowed(player: Player): boolean
	if RunService:IsStudio() then
		return true
	end
	return game.CreatorType == Enum.CreatorType.User and player.UserId == game.CreatorId and #Players:GetPlayers() == 1
end

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
groundParams.FilterDescendantsInstances = { workspace.Terrain, workspace:WaitForChild("World") }
groundParams.IgnoreWater = true

-- a height that is free of mountains and buildings all around the circle
local function safeHeight(c: Vector3, wanted: number): number
	local top = 0
	for i = 0, 35 do
		local a = i / 36 * math.pi * 2
		for _, r in { Config.TestBotRadius - 60, Config.TestBotRadius + 60 } do
			local from = Vector3.new(c.X + math.cos(a) * r, 4000, c.Z + math.sin(a) * r)
			local hit = workspace:Raycast(from, Vector3.new(0, -4100, 0), groundParams)
			if hit then
				top = math.max(top, hit.Position.Y)
			end
		end
	end
	return math.clamp(wanted, math.max(600, top + 250), 3500)
end

-- place, direction and bank of the bot on its circle
local function placeOn(a: number): CFrame
	local pos = centre + Vector3.new(math.cos(a), 0, math.sin(a)) * Config.TestBotRadius
	local way = Vector3.new(-math.sin(a), 0, math.cos(a))
	return CFrame.lookAt(pos, pos + way) * CFrame.Angles(0, 0, math.rad(-30))
end

local function remove()
	if bot then
		bot:Destroy()
		bot = nil
	end
end

local function spawnBot(player: Player)
	remove()
	local own = (jets:FindFirstChild("Jet_" .. player.UserId) or parked:FindFirstChild("Jet_" .. player.UserId)) :: Model?
	local at = if own then own:GetPivot() else CFrame.new(0, FlightConfig.SpawnHeight, FlightConfig.SpawnZ)
	local look = Vector3.new(at.LookVector.X, 0, at.LookVector.Z)
	look = if look.Magnitude > 0.05 then look.Unit else Vector3.new(0, 0, -1)
	local ahead = at.Position + look * (Config.TestBotAhead + Config.TestBotRadius)
	local mid, half = FlightConfig.MapCenter, FlightConfig.MapHalf - Config.TestBotRadius - 300
	centre = Vector3.new(math.clamp(ahead.X, mid.X - half, mid.X + half), 0, math.clamp(ahead.Z, mid.Z - half, mid.Z + half))
	centre += Vector3.new(0, safeHeight(centre, at.Position.Y), 0)
	angle = math.atan2(-look.Z, -look.X) -- the nearest side of the circle

	local model = template:Clone()
	model.Name = "Jet_" .. Config.TestBotId
	model:SetAttribute("OwnerUserId", Config.TestBotId)
	model:SetAttribute("DisplayName", Config.TestBotName)
	Combat.SetupHealth(model, Config.PlayerMaxHealth)
	Combat.Protect(model, Config.TestBotSafe)
	local seat = model:FindFirstChild("PilotSeat")
	if seat and seat:IsA("Seat") then
		seat.Disabled = true
	end
	local body = model.PrimaryPart :: BasePart
	local mount = Instance.new("Attachment")
	mount.Parent = body
	local align = Instance.new("AlignOrientation")
	align.Mode = Enum.OrientationAlignmentMode.OneAttachment
	align.Attachment0 = mount
	align.MaxTorque = math.huge
	align.Responsiveness = 60
	align.CFrame = placeOn(angle).Rotation
	align.Parent = body
	model:PivotTo(placeOn(angle))
	model.Parent = jets
	body:SetNetworkOwner(nil)
	bot = model
end

local function stop()
	turn += 1
	remove()
	if pilot then
		pilot:SetAttribute("TestBotOn", nil)
		pilot = nil
	end
end

local function start(player: Player)
	stop()
	pilot = player
	player:SetAttribute("TestBotOn", true)
	spawnBot(player)
end

Combat.Killed:Connect(function(model: Model)
	if model ~= bot then
		return
	end
	local boom = Instance.new("Explosion")
	boom.Position = model:GetPivot().Position
	boom.BlastRadius = 30
	boom.BlastPressure = 0
	boom.DestroyJointRadiusPercent = 0
	boom.Parent = workspace
	remove()
	local mine = turn
	task.delay(Config.TestBotRespawn, function()
		if turn == mine and pilot then
			spawnBot(pilot)
		end
	end)
end)

-- real physics, so the clients see it move as smoothly as a player
RunService.Heartbeat:Connect(function()
	local model = bot
	local body = model and model.PrimaryPart
	if not body then
		return
	end
	-- the angle comes from the real place, so the speed stays true even when the server is slow
	local from = body.Position - centre
	angle = math.atan2(from.Z, from.X)
	local cf = placeOn(angle)
	local along = Vector3.new(-math.sin(angle), 0, math.cos(angle)) * Config.TestBotSpeed
	body.AssemblyLinearVelocity = along + (cf.Position - body.Position) * 2
	local align = body:FindFirstChildOfClass("AlignOrientation")
	if align then
		align.CFrame = cf.Rotation
	end
end)

local lastAsk: { [Player]: number } = {}
Toggle.OnServerEvent:Connect(function(player, what)
	if what == "rocket" then
		local now = os.clock()
		local own = jets:FindFirstChild("Jet_" .. player.UserId) :: Model?
		if pilot ~= player or not bot or now - (lastAsk[player] or 0) < 1.5 then
			return
		end
		lastAsk[player] = now
		if not own or Combat.IsProtected(own) then
			Notify:FireClient(player, "info", "СНАЧАЛА ДОЖДИСЬ КОНЦА ЗАЩИТЫ")
		elseif (own:GetPivot().Position - bot:GetPivot().Position).Magnitude > Config.TestBotRocketRange then
			Notify:FireClient(player, "info", "БОТ СЛИШКОМ ДАЛЕКО")
		else
			Combat.AskRocket(bot, own)
		end
		return
	end
	local now = os.clock()
	if now - (lastAsk[player] or 0) < 0.5 or not allowed(player) then
		return
	end
	lastAsk[player] = now
	if pilot == player then
		stop()
	elseif not pilot then
		start(player)
	end
end)

-- the button is shown to those who may use it; a guest on the server ends the test
local function refresh()
	for _, p in Players:GetPlayers() do
		p:SetAttribute("CanTestBot", allowed(p) or nil)
	end
	if pilot and not allowed(pilot) then
		stop()
	end
end
Players.PlayerAdded:Connect(refresh)
Players.PlayerRemoving:Connect(function(player)
	lastAsk[player] = nil
	if pilot == player then
		stop()
	end
	task.defer(refresh)
end)
refresh()
