--!strict
-- Server-authoritative guns: projectiles, hits, damage, damage effects and score.
-- Shooters are jet/bot models; the server decides every hit.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.CombatConfig)
local Notify = ReplicatedStorage.Remotes.CombatNotify :: RemoteEvent

local Combat = {}

local killedEvent = Instance.new("BindableEvent")
Combat.Killed = killedEvent.Event -- (model, attacker: Player?)

type Shooter = { model: Model, owner: Player?, isBot: boolean, cooldown: number }
type Bullet = { pos: Vector3, vel: Vector3, life: number, owner: Player?, isBot: boolean, shooter: Model }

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
playerTargets.FilterDescendantsInstances = { botsFolder } -- co-op: players only hit bots
local botTargets = RaycastParams.new()
botTargets.FilterType = Enum.RaycastFilterType.Include
botTargets.FilterDescendantsInstances = { jetsFolder }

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
	local health = model:GetAttribute("Health")
	local maxHealth = model:GetAttribute("MaxHealth")
	if typeof(health) ~= "number" or typeof(maxHealth) ~= "number" or health <= 0 then
		return
	end
	local newHealth = math.max(0, health - amount)
	model:SetAttribute("Health", newHealth)
	updateDamageFx(model, newHealth / maxHealth)

	if attacker then
		if newHealth <= 0 then
			local streak = ((attacker:GetAttribute("Streak") or 0) :: number) + 1
			attacker:SetAttribute("Streak", streak)
			local points = Config.KillPoints + Config.StreakBonus * (streak - 1)
			addScore(attacker, points, true)
			Notify:FireClient(attacker, "kill", points, streak)
		else
			addScore(attacker, Config.HitPoints, false)
			Notify:FireClient(attacker, "hit", Config.HitPoints)
		end
	end

	local victim = getPlayerOf(model)
	if victim then
		Notify:FireClient(victim, "damaged", amount)
	end
	if newHealth <= 0 then
		killedEvent:Fire(model, attacker)
	end
end

-- ===== firing =====
function Combat.SetFiring(model: Model, firing: boolean, owner: Player?)
	if firing then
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

local rng = Random.new()
local function spawnBullet(s: Shooter)
	local body = s.model.PrimaryPart
	if not body then
		return
	end
	local cf = body.CFrame
	local spread = math.rad(s.isBot and Config.BotSpreadDeg or Config.PlayerSpreadDeg)
	local dir = (cf * CFrame.Angles(rng:NextNumber(-spread, spread), rng:NextNumber(-spread, spread), 0)).LookVector
	table.insert(bullets, {
		pos = cf:PointToWorldSpace(Config.MuzzleOffset),
		vel = dir * Config.BulletSpeed + velocityOf(s.model, body),
		life = Config.BulletLife,
		owner = s.owner,
		isBot = s.isBot,
		shooter = s.model,
	})
end

local function modelUnder(inst: Instance, root: Instance): Model?
	local current: Instance? = inst
	while current and current.Parent ~= root do
		current = current.Parent
	end
	return if current and current:IsA("Model") then current else nil
end

RunService.Heartbeat:Connect(function(dt)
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
