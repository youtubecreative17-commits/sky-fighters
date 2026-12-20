--!strict
-- Medium-difficulty enemy fighters, simulated on the server as anchored models.
-- They chase the nearest player with lead, fire bursts, sometimes break away
-- when a player is on their tail, and never fly into the sea.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.CombatConfig)
local Combat = require(ServerScriptService.Combat)
local template = ServerStorage:WaitForChild("BotTemplate") :: Model

local botsFolder = workspace:FindFirstChild("Bots") or Instance.new("Folder")
botsFolder.Name = "Bots"
botsFolder.Parent = workspace
local jetsFolder = workspace:WaitForChild("Jets")

type Bot = {
	model: Model,
	cf: CFrame,
	speed: number,
	bank: number,
	target: Model?,
	mode: string,          -- "chase" | "evade"
	modeTimer: number,
	evadeDir: number,
	burstTimer: number,
	firing: boolean,
	thinkTimer: number,
	velTimer: number,
	groundTimer: number?,
	floor: number?,
}

local bots: { [Model]: Bot } = {}
local pendingSpawns = 0
local botCounter = 0
local rng = Random.new()

local groundParams = RaycastParams.new()
groundParams.FilterType = Enum.RaycastFilterType.Include
groundParams.FilterDescendantsInstances = { workspace.Terrain }
groundParams.IgnoreWater = true

-- height of the ground (or sea level) under a point
local function groundY(p: Vector3): number
	local hit = workspace:Raycast(Vector3.new(p.X, 3000, p.Z), Vector3.new(0, -3100, 0), groundParams)
	return if hit then math.max(0, hit.Position.Y) else 0
end

local function playerJets(): { Model }
	local list = {}
	for _, j in ipairs(jetsFolder:GetChildren()) do
		if j:IsA("Model") and j.PrimaryPart and (j:GetAttribute("Health") or 0) > 0 then
			table.insert(list, j)
		end
	end
	return list
end

local function velocityOf(m: Model): Vector3
	local attr = m:GetAttribute("Velocity")
	if typeof(attr) == "Vector3" then
		return attr
	end
	return (m.PrimaryPart :: BasePart).AssemblyLinearVelocity
end

local function spawnBot()
	local jets = playerJets()
	if #jets == 0 then
		return
	end
	local anchor = (jets[rng:NextInteger(1, #jets)].PrimaryPart :: BasePart).Position
	local angle = rng:NextNumber(0, math.pi * 2)
	local pos = anchor + Vector3.new(math.cos(angle), 0, math.sin(angle)) * Config.BotSpawnDistance
	pos = Vector3.new(
		math.clamp(pos.X, -Config.BotMapRadius, Config.BotMapRadius),
		math.clamp(anchor.Y + rng:NextNumber(-200, 200), 400, 1600),
		math.clamp(pos.Z, -Config.BotMapRadius, Config.BotMapRadius)
	)
	pos = Vector3.new(pos.X, math.max(pos.Y, groundY(pos) + 350), pos.Z)
	local cf = CFrame.lookAt(pos, Vector3.new(anchor.X, pos.Y, anchor.Z))
	botCounter += 1
	local model = template:Clone()
	model.Name = "Bot_" .. botCounter
	model:SetAttribute("IsBot", true)
	Combat.SetupHealth(model, Config.BotMaxHealth)
	model:PivotTo(cf)
	model.Parent = botsFolder
	bots[model] = {
		model = model,
		cf = cf,
		speed = Config.BotCruiseSpeed,
		bank = 0,
		target = nil,
		mode = "chase",
		modeTimer = 0,
		evadeDir = 1,
		burstTimer = 0,
		firing = false,
		thinkTimer = 0,
		velTimer = 0,
	}
end

local function removeBot(model: Model, exploded: boolean)
	local bot = bots[model]
	if not bot then
		return
	end
	bots[model] = nil
	Combat.SetFiring(model, false)
	if exploded and model.PrimaryPart then
		local boom = Instance.new("Explosion")
		boom.Position = model.PrimaryPart.Position
		boom.BlastRadius = 40
		boom.BlastPressure = 0
		boom.DestroyJointRadiusPercent = 0
		boom.Parent = workspace
	end
	model:Destroy()
	pendingSpawns += 1
	task.delay(Config.BotRespawnDelay, function()
		pendingSpawns -= 1
	end)
end

Combat.Killed:Connect(function(model: Model)
	if bots[model] then
		removeBot(model, true)
	end
end)

-- rotate `from` toward `to` by at most maxAngle radians
local function turnToward(from: Vector3, to: Vector3, maxAngle: number): Vector3
	local dot = math.clamp(from:Dot(to), -1, 1)
	local angle = math.acos(dot)
	if angle <= maxAngle then
		return to
	end
	local axis = from:Cross(to)
	if axis.Magnitude < 1e-4 then
		axis = Vector3.yAxis
	end
	return CFrame.fromAxisAngle(axis.Unit, maxAngle):VectorToWorldSpace(from)
end

local function think(bot: Bot)
	-- choose the nearest player
	local pos = bot.cf.Position
	local best, bestDist = nil, math.huge
	for _, j in ipairs(playerJets()) do
		local d = ((j.PrimaryPart :: BasePart).Position - pos).Magnitude
		if d < bestDist then
			best, bestDist = j, d
		end
	end
	bot.target = best

	-- someone on my tail? maybe break away
	if bot.mode == "chase" then
		for _, j in ipairs(playerJets()) do
			local jp = (j.PrimaryPart :: BasePart)
			local toBot = pos - jp.Position
			local dist = toBot.Magnitude
			if dist < 900 and dist > 1 then
				local behind = bot.cf.LookVector:Dot(-toBot.Unit) < -0.5
				local aimedAtMe = jp.CFrame.LookVector:Dot(toBot.Unit) > 0.95
				if behind and aimedAtMe and rng:NextNumber() < Config.BotEvadeChance then
					bot.mode = "evade"
					bot.modeTimer = Config.BotEvadeTime
					bot.evadeDir = rng:NextNumber() < 0.5 and -1 or 1
					break
				end
			end
		end
	end
end

local function stepBot(bot: Bot, dt: number)
	local cf = bot.cf
	local pos = cf.Position
	local look = cf.LookVector

	bot.thinkTimer -= dt
	if bot.thinkTimer <= 0 then
		bot.thinkTimer = 1
		think(bot)
	end

	local desired = look
	local targetSpeed = Config.BotCruiseSpeed
	local wantFire = false
	local target = bot.target
	if target and not target.Parent then
		target = nil
		bot.target = nil
	end

	if bot.mode == "evade" then
		bot.modeTimer -= dt
		if bot.modeTimer <= 0 then
			bot.mode = "chase"
		end
		local side = cf.RightVector * bot.evadeDir
		desired = (look + side * 1.5 + Vector3.new(0, rng:NextNumber(-0.3, 0.3), 0)).Unit
		targetSpeed = Config.BotEvadeSpeed
	elseif target then
		local tp = (target.PrimaryPart :: BasePart).Position
		local tv = velocityOf(target)
		local dist = (tp - pos).Magnitude
		local t = dist / Config.BulletSpeed
		local aim = tp + tv * t
		local toAim = aim - pos
		if toAim.Magnitude > 1 then
			desired = toAim.Unit
		end
		targetSpeed = if dist > 1500 then Config.BotChaseSpeed else math.clamp(tv.Magnitude, Config.BotCruiseSpeed - 40, Config.BotChaseSpeed)
		local angle = math.deg(math.acos(math.clamp(look:Dot(desired), -1, 1)))
		wantFire = dist < Config.BotFireRange and angle < Config.BotFireAngleDeg
	end

	-- safety: altitude and map bounds win over everything
	bot.groundTimer = (bot.groundTimer or 0) - dt
	if bot.groundTimer <= 0 then
		bot.groundTimer = 0.2
		local ahead = pos + Vector3.new(look.X, 0, look.Z) * bot.speed * 2.5
		bot.floor = math.max(groundY(pos), groundY(ahead)) + Config.BotMinAltitude
	end
	local floorY = bot.floor or Config.BotMinAltitude
	if pos.Y < floorY or pos.Y + look.Y * bot.speed * 2 < floorY * 0.85 then
		desired = (Vector3.new(desired.X, 0, desired.Z).Unit + Vector3.new(0, 1.2, 0)).Unit
		wantFire = false
	elseif pos.Y > Config.BotMaxAltitude then
		desired = (desired + Vector3.new(0, -0.8, 0)).Unit
	end
	local flat = Vector3.new(pos.X, 0, pos.Z)
	if flat.Magnitude > Config.BotMapRadius then
		desired = (desired - flat.Unit * 1.5).Unit
	end

	-- turn, bank and move
	local newLook = turnToward(look, desired, Config.BotTurnRate * dt)
	local yawRate = 0
	if dt > 0 then
		local horizOld = Vector3.new(look.X, 0, look.Z)
		local horizNew = Vector3.new(newLook.X, 0, newLook.Z)
		if horizOld.Magnitude > 0.1 and horizNew.Magnitude > 0.1 then
			yawRate = horizOld.Unit:Cross(horizNew.Unit).Y / dt
		end
	end
	local targetBank = math.clamp(yawRate * 1.4, -1.2, 1.2)
	bot.bank += (targetBank - bot.bank) * math.min(1, dt * 3)
	bot.speed += (targetSpeed - bot.speed) * math.min(1, dt * 0.6)
	local newPos = pos + newLook * bot.speed * dt
	bot.cf = CFrame.lookAt(newPos, newPos + newLook) * CFrame.Angles(0, 0, bot.bank)
	bot.model:PivotTo(bot.cf)

	bot.velTimer -= dt
	if bot.velTimer <= 0 then
		bot.velTimer = 0.1
		bot.model:SetAttribute("Velocity", newLook * bot.speed)
	end

	-- bursts
	if wantFire then
		bot.burstTimer += dt
		local cycle = Config.BotBurst + Config.BotBurstPause
		local phase = bot.burstTimer % cycle
		local shouldFire = phase < Config.BotBurst
		if shouldFire ~= bot.firing then
			bot.firing = shouldFire
			Combat.SetFiring(bot.model, shouldFire)
		end
	elseif bot.firing then
		bot.firing = false
		bot.burstTimer = 0
		Combat.SetFiring(bot.model, false)
	end
end

RunService.Heartbeat:Connect(function(dt)
	local hasPlayers = #playerJets() > 0
	local count = 0
	for model, bot in pairs(bots) do
		if not model.Parent then
			bots[model] = nil
			continue
		end
		count += 1
		stepBot(bot, dt)
	end
	if hasPlayers and count + pendingSpawns < Config.BotCount then
		spawnBot()
	elseif not hasPlayers and #Players:GetPlayers() == 0 then
		for model in pairs(bots) do
			removeBot(model, false)
		end
	end
end)
