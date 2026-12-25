--!strict
-- Server-authoritative guns: projectiles, hits, damage, damage effects and score.
-- Shooters are jet/bot models; the server decides every hit.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Coins = require(game:GetService("ServerScriptService").Coins)
local Config = require(ReplicatedStorage.Shared.CombatConfig)
local AimMath = require(ReplicatedStorage.Shared.AimMath)
local Notify = ReplicatedStorage.Remotes.CombatNotify :: RemoteEvent

local Combat = {}

local killedEvent = Instance.new("BindableEvent")
Combat.Killed = killedEvent.Event -- (model, attacker: Player?, where: Vector3)

-- the test bot asks TargetService for a rocket: (from: Model, at: Model)
local rocketAsked = Instance.new("BindableEvent")
Combat.RocketAsked = rocketAsked.Event
function Combat.AskRocket(from: Model, at: Model)
	rocketAsked:Fire(from, at)
end

type Shooter = { model: Model, owner: Player?, isBot: boolean, cooldown: number }
type Bullet = { pos: Vector3, vel: Vector3, life: number, owner: Player?, isBot: boolean, shooter: Model, from: Vector3 }

local shooters: { [Model]: Shooter } = {}
local bullets: { Bullet } = {}

local function folder(name: string): Folder
	local f = workspace:FindFirstChild(name)
	if not f then
		f = Instance.new("Folder")
		f.Name = name
		f.Parent = workspace
	end
	return f :: Folder
end
local jetsFolder = folder("Jets")
local botsFolder = folder("Bots")

local playerTargets = RaycastParams.new()
playerTargets.FilterType = Enum.RaycastFilterType.Include
playerTargets.FilterDescendantsInstances = { botsFolder } -- players are checked by Combat.HitJet
local botTargets = RaycastParams.new()
botTargets.FilterType = Enum.RaycastFilterType.Include
botTargets.FilterDescendantsInstances = { jetsFolder }

-- ===== protection of players =====
-- A jet at the base is in workspace.ParkedJets and cannot be hit there. After the take-off
-- it is protected for a few more seconds (attribute SafeUntil, server time) or until it shoots.
function Combat.Protect(jet: Model, seconds: number)
	jet:SetAttribute("SafeUntil", workspace:GetServerTimeNow() + seconds)
end

function Combat.DropProtection(jet: Model)
	if jet:GetAttribute("SafeUntil") ~= nil then
		jet:SetAttribute("SafeUntil", nil)
	end
end

function Combat.IsProtected(jet: Model): boolean
	if jet.Parent == botsFolder then
		return false
	end
	local safe = jet:GetAttribute("SafeUntil")
	return jet.Parent ~= jetsFolder or (typeof(safe) == "number" and safe > workspace:GetServerTimeNow())
end

-- ===== health =====
function Combat.SetupHealth(model: Model, maxHealth: number)
	model:SetAttribute("MaxHealth", maxHealth)
	model:SetAttribute("Health", maxHealth)
end

local function updateDamageFx(model: Model, frac: number)
	local body = model.PrimaryPart
	if not body then
		return
	end
	local smoke = body:FindFirstChild("DamageSmoke") :: Smoke?
	if frac < Config.SmokeAt and not smoke then
		local s = Instance.new("Smoke")
		s.Name = "DamageSmoke"
		s.Color = Color3.fromRGB(60, 60, 60)
		s.Opacity = 0.35
		s.RiseVelocity = 2
		s.Size = 6
		s.Parent = body
	end
	local fire = body:FindFirstChild("DamageFire") :: Fire?
	if frac < Config.FireAt and not fire then
		local f = Instance.new("Fire")
		f.Name = "DamageFire"
		f.Size = 8
		f.Heat = 6
		f.Parent = body
	end
end

local function getPlayerOf(model: Model): Player?
	local uid = model:GetAttribute("OwnerUserId")
	if typeof(uid) == "number" then
		return Players:GetPlayerByUserId(uid)
	end
	return nil
end

local function addScore(player: Player, points: number, kill: boolean)
	local stats = player:FindFirstChild("leaderstats")
	if not stats then
		return
	end
	local score = stats:FindFirstChild("Очки") :: IntValue?
	if score then
		score.Value += points
	end
	if kill then
		local kills = stats:FindFirstChild("Сбито") :: IntValue?
		if kills then
			kills.Value += 1
		end
	end
end

function Combat.ApplyDamage(model: Model, amount: number, attacker: Player?)
	if Combat.IsProtected(model) then
		return
	end
	if attacker and not attacker.Parent then
		attacker = nil -- left the game while the shot was flying
	end
	local health = model:GetAttribute("Health")
	local maxHealth = model:GetAttribute("MaxHealth")
	if typeof(health) ~= "number" or typeof(maxHealth) ~= "number" or health <= 0 then
		return
	end
	local newHealth = math.max(0, health - amount)
	model:SetAttribute("Health", newHealth)
	updateDamageFx(model, newHealth / maxHealth)

	local victim = getPlayerOf(model)
	local isJet = model:GetAttribute("OwnerUserId") ~= nil
	if attacker then
		if newHealth <= 0 then
			local streak = ((attacker:GetAttribute("Streak") or 0) :: number) + 1
			attacker:SetAttribute("Streak", streak)
			local points = Config.KillPoints + Config.StreakBonus * (streak - 1)
			addScore(attacker, points, true)
			if isJet then
				Coins.Add(attacker, points) -- the one who was shot down loses nothing
			end
			Notify:FireClient(attacker, "kill", points, streak, if victim then victim.DisplayName else model:GetAttribute("DisplayName"))
			if victim then
				Notify:FireClient(victim, "shotDown", attacker.DisplayName, attacker.UserId)
			end
		elseif isJet then
			Notify:FireClient(attacker, "hitPlayer")
		else
			addScore(attacker, Config.HitPoints, false)
			Notify:FireClient(attacker, "hit", Config.HitPoints)
		end
	end

	if victim then
		Notify:FireClient(victim, "damaged", amount)
	end
	if newHealth <= 0 then
		killedEvent:Fire(model, attacker, model:GetPivot().Position)
	end
end

-- ===== firing =====
function Combat.SetFiring(model: Model, firing: boolean, owner: Player?)
	if firing then
		Combat.DropProtection(model)
		if not shooters[model] then
			shooters[model] = { model = model, owner = owner, isBot = owner == nil, cooldown = 0 }
		end
	else
		shooters[model] = nil
	end
	model:SetAttribute("Firing", firing)
end

local function velocityOf(model: Model, body: BasePart): Vector3
	local attr = model:GetAttribute("Velocity")
	if typeof(attr) == "Vector3" then
		return attr
	end
	return body.AssemblyLinearVelocity
end

local leadFor: (Vector3, Vector3, Vector3, Player) -> Vector3? -- defined below, with the hits

local rng = Random.new()
local function spawnBullet(s: Shooter)
	local body = s.model.PrimaryPart
	if not body then
		return
	end
	local cf = body.CFrame
	local spread = math.rad(s.isBot and Config.BotSpreadDeg or Config.PlayerSpreadDeg)
	local from = cf:PointToWorldSpace(Config.MuzzleOffset)
	if s.owner and s.owner.Parent then
		-- almost right is good enough: the bullets turn a little towards the target
		local wanted = leadFor(from, cf.LookVector, velocityOf(s.model, body), s.owner)
		if wanted then
			local look = AimMath.Turn(cf.LookVector, wanted, math.rad(Config.AssistMostDeg))
			cf = CFrame.lookAt(cf.Position, cf.Position + look)
		end
	end
	local dir = (cf * CFrame.Angles(rng:NextNumber(-spread, spread), rng:NextNumber(-spread, spread), 0)).LookVector
	table.insert(bullets, {
		pos = from,
		from = from,
		vel = dir * Config.BulletSpeed + velocityOf(s.model, body),
		life = Config.BulletLife,
		owner = s.owner,
		isBot = s.isBot,
		shooter = s.model,
	})
end

-- ===== hits on players =====
-- A pilot sees the others a little in the past, so a shot is checked against the place where
-- the shooter saw the jet. The server keeps the last moments of every flying jet for this.
type Track = { times: { number }, places: { Vector3 } }
local tracks: { [Model]: Track } = {}

local function record(now: number)
	for jet in tracks do
		if jet.Parent ~= jetsFolder then
			tracks[jet] = nil
		end
	end
	for _, jet in jetsFolder:GetChildren() do
		local body = jet:IsA("Model") and jet.PrimaryPart
		if body then
			local track = tracks[jet]
			if not track then
				track = { times = {}, places = {} }
				tracks[jet] = track
			end
			table.insert(track.times, now)
			table.insert(track.places, body.Position)
			while track.times[1] < now - Config.MaxRewind - 0.1 do
				table.remove(track.times, 1)
				table.remove(track.places, 1)
			end
		end
	end
end

local function placeAt(track: Track, t: number): Vector3
	local times, places = track.times, track.places
	for i = #times, 1, -1 do
		if times[i] <= t then
			if i == #times then
				return places[i]
			end
			return places[i]:Lerp(places[i + 1], (t - times[i]) / (times[i + 1] - times[i]))
		end
	end
	return places[1]
end

local solid = RaycastParams.new()
solid.FilterType = Enum.RaycastFilterType.Include
solid.FilterDescendantsInstances = { workspace.Terrain, workspace:WaitForChild("World") }
solid.IgnoreWater = true

-- the moment that the pilot sees on his screen now
function Combat.SeenAt(player: Player): number
	return os.clock() - math.min(Config.MaxRewind, player:GetNetworkPing() + Config.ViewDelay)
end

-- a mountain or a building between two points
function Combat.Blocked(a: Vector3, b: Vector3): boolean
	return workspace:Raycast(a, b - a, solid) ~= nil
end

function leadFor(from: Vector3, look: Vector3, myV: Vector3, owner: Player): Vector3?
	local seenAt = Combat.SeenAt(owner)
	local best: Vector3?, bestAngle = nil, math.rad(Config.AssistDeg)
	for jet, track in tracks do
		local body = jet.PrimaryPart
		if not body or jet:GetAttribute("OwnerUserId") == owner.UserId or jet:GetAttribute("Sinking") or Combat.IsProtected(jet) then
			continue
		end
		local at = placeAt(track, seenAt)
		if (at - from).Magnitude < Config.LeadRange then
			local wanted = AimMath.Lead(from, myV, at, body.AssemblyLinearVelocity, Config.BulletSpeed)
			local angle = AimMath.Angle(look, wanted)
			if angle < bestAngle then
				best, bestAngle = wanted, angle
			end
		end
	end
	return best
end

-- first player's jet on the way of a shot from `a` to `b`; protected jets are skipped
-- `seenAt`: the moment whose places count, see Combat.SeenAt
function Combat.HitJet(a: Vector3, b: Vector3, radius: number, ownId: number, seenAt: number): (Model?, Vector3?)
	local way = b - a
	local length2 = math.max(way:Dot(way), 1e-6)
	local best: Model?, bestPart = nil, math.huge
	for jet, track in tracks do
		if jet:GetAttribute("OwnerUserId") == ownId or ((jet:GetAttribute("Health") or 0) :: number) <= 0 or jet:GetAttribute("Sinking") or Combat.IsProtected(jet) then
			continue
		end
		local place = placeAt(track, seenAt)
		local part = math.clamp((place - a):Dot(way) / length2, 0, 1)
		if part < bestPart and (a + way * part - place).Magnitude < radius + Config.JetRadius then
			best, bestPart = jet, part
		end
	end
	return best, if best then a + way * bestPart else nil
end

local function modelUnder(inst: Instance, root: Instance): Model?
	local current: Instance? = inst
	while current and current.Parent ~= root do
		current = current.Parent
	end
	return if current and current:IsA("Model") then current else nil
end

RunService.Heartbeat:Connect(function(dt)
	record(os.clock())
	-- shoot
	for model, s in pairs(shooters) do
		local interval = 1 / (s.isBot and Config.BotFireRate or Config.FireRate)
		if not model.Parent then
			shooters[model] = nil
			continue
		end
		s.cooldown -= dt
		while s.cooldown <= 0 do
			s.cooldown += interval
			spawnBullet(s)
		end
	end

	-- move bullets and check hits
	for i = #bullets, 1, -1 do
		local b = bullets[i]
		local step = b.vel * dt
		local params = b.isBot and botTargets or playerTargets
		local radius = b.isBot and Config.BotBulletRadius or Config.PlayerBulletRadius
		local result = workspace:Spherecast(b.pos, radius, step, params)
		local hitModel: Model? = nil
		if result then
			hitModel = modelUnder(result.Instance, b.isBot and jetsFolder or botsFolder)
		end
		if not hitModel and b.owner and b.owner.Parent then
			local jet, point = Combat.HitJet(b.pos, b.pos + step, Config.PlayerBulletRadius, b.owner.UserId, Combat.SeenAt(b.owner))
			-- a mountain or a building between the two jets stops the bullet
			if jet and point then
				if Combat.Blocked(b.from, point) then
					table.remove(bullets, i)
					continue
				end
				hitModel = jet
			end
		end
		if hitModel and hitModel ~= b.shooter then
			Combat.ApplyDamage(hitModel, b.isBot and Config.BotDamage or Config.PlayerDamage, b.owner)
			table.remove(bullets, i)
		else
			b.pos += step
			b.life -= dt
			if b.life <= 0 then
				table.remove(bullets, i)
			end
		end
	end
end)

return Combat
