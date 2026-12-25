--!strict
-- Rockets and destructible objectives. The server launches and flies every rocket, decides
-- hits, changes the look of an objective, pays coins once per life and brings it back later.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.TargetConfig)
local Coins = require(ServerScriptService.Coins)
local Combat = require(ServerScriptService.Combat)
local CombatConfig = require(ReplicatedStorage.Shared.CombatConfig)

local remotes = ReplicatedStorage.Remotes
local function remote(name: string): RemoteEvent
	local r = remotes:FindFirstChild(name)
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = name
		r.Parent = remotes
	end
	return r :: RemoteEvent
end
local FireRocket = remote("FireRocket") -- client -> server: direction of the cross
local Flares = remote("Flares") -- client -> server: drop the flares
local CombatNotify = remotes.CombatNotify :: RemoteEvent
local AimMath = require(ReplicatedStorage.Shared.AimMath)
local BombConfig = require(ReplicatedStorage.Shared.BombConfig)
local RocketFx = remote("RocketFx") -- server -> clients: launches and hits
local TargetNotify = remote("TargetNotify") -- server -> one player: hits and coins

-- The looks lie on the server: 1700 models of ruins made every phone wait before the game started.
-- After the first hit on an objective its looks are put into TargetWarm for a while, TargetFx
-- downloads them there, so the ruins are ready when they are needed.
local looks = game:GetService("ServerStorage"):WaitForChild("TargetStates")
local warmFolder = Instance.new("Folder")
warmFolder.Name = "TargetWarm"
warmFolder.Parent = ReplicatedStorage
local WARM_TIME = 90

local function warm(target: Model)
	if warmFolder:FindFirstChild(target.Name) then
		return
	end
	local set = looks:FindFirstChild(target.Name)
	if not set then
		return
	end
	local copy = Instance.new("Folder")
	copy.Name = target.Name
	for _, look in { "Damaged", "Destroyed" } do
		local source = set:FindFirstChild(look)
		if source then
			source:Clone().Parent = copy
		end
	end
	copy.Parent = warmFolder
	task.delay(WARM_TIME, copy.Destroy, copy)
end
local jets = workspace:WaitForChild("Jets")
local parked = workspace:WaitForChild("ParkedJets")

Coins.Start()

-- ===== objectives =====
type Life = { share: { [number]: number }, dead: boolean, look: string, lifeId: number }
local lives: { [Model]: Life } = {}

local function show(target: Model, look: string)
	local set = looks:FindFirstChild(target.Name)
	local source = set and set:FindFirstChild(look)
	if not source then
		return
	end
	local new = source:Clone()
	new.Name = "State"
	local old = target:FindFirstChild("State")
	new.Parent = target
	if old then
		old:Destroy()
	end
	lives[target].look = look
end

local function add(inst: Instance)
	if inst:IsA("Model") and inst:IsDescendantOf(workspace) and not lives[inst] then
		lives[inst] = { share = {}, dead = false, look = "Intact", lifeId = 0 }
	end
end
CollectionService:GetInstanceAddedSignal("CoinTarget"):Connect(add)
for _, t in CollectionService:GetTagged("CoinTarget") do
	add(t)
end

local function jetNear(pos: Vector3, range: number): boolean
	for _, folder in { jets, parked } do
		for _, j in folder:GetChildren() do
			if j:IsA("Model") and (j:GetPivot().Position - pos).Magnitude < range then
				return true
			end
		end
	end
	return false
end

local function revive(target: Model, life: Life)
	while target.Parent and jetNear(target:GetPivot().Position, 330) do
		task.wait(3) -- nobody should end up inside a wall
	end
	if not target.Parent then
		return
	end
	show(target, "Intact")
	life.share = {}
	life.dead = false
	life.lifeId += 1
	target:SetAttribute("RespawnAt", nil)
	target:SetAttribute("Health", target:GetAttribute("MaxHealth"))
	target:SetAttribute("Condition", "Intact")
end

local CHAIN_RANGE, CHAIN_PART = 100, 0.7 -- ammo: a blast hurts the stores next to it
local damage: (Model, number, Player, number?) -> () -- the last one: another strength of the chain

local function destroyTarget(target: Model, life: Life, by: Player, chain: number?)
	life.dead = true -- from here nobody can be paid for this life again
	local respawn = (target:GetAttribute("Respawn") or 300) :: number
	target:SetAttribute("RespawnAt", workspace:GetServerTimeNow() + respawn)
	target:SetAttribute("Condition", "Destroyed")

	local coins = (target:GetAttribute("Coins") or 0) :: number
	local total = 0
	for _, d in life.share do
		total += d
	end
	for userId, d in life.share do
		local player = Players:GetPlayerByUserId(userId)
		if player and total > 0 then
			local part = math.floor(coins * d / total + 0.5)
			Coins.Add(player, part)
			TargetNotify:FireClient(player, "destroyed", target:GetAttribute("Title"), part)
		end
	end
	task.delay(Config.SwapDelay, function()
		if target.Parent and life.dead then
			show(target, "Destroyed")
		end
	end)
	task.delay(respawn, revive, target, life)
	if target:GetAttribute("Chain") then
		local pos = target:GetPivot().Position
		for other, l in lives do
			if other ~= target and not l.dead and other:GetAttribute("Chain") and (other:GetPivot().Position - pos).Magnitude < CHAIN_RANGE then
				task.delay(0.5 + math.random() * 0.5, function()
					if other.Parent and by.Parent then -- the coins go to the pilot who started it
						RocketFx:FireAllClients("hit", 0, other:GetPivot().Position + Vector3.new(0, 8, 0), "target")
						damage(other, ((other:GetAttribute("MaxHealth") or 100) :: number) * (chain or CHAIN_PART), by, chain)
					end
				end)
			end
		end
	end
end

function damage(target: Model, amount: number, player: Player, chain: number?)
	local life = lives[target]
	if not life or life.dead then
		return
	end
	warm(target)
	local health = (target:GetAttribute("Health") or 0) :: number
	local max = (target:GetAttribute("MaxHealth") or 1) :: number
	local real = math.min(amount, health)
	life.share[player.UserId] = (life.share[player.UserId] or 0) + real
	health -= real
	target:SetAttribute("Health", health)
	if health <= 0 then
		destroyTarget(target, life, player, chain)
	elseif health / max <= Config.DamagedAt and life.look == "Intact" then
		show(target, "Damaged")
		target:SetAttribute("Condition", "Damaged")
	end
end

-- ===== rockets =====
type Rocket = {
	id: number, pos: Vector3, dir: Vector3, speed: number, life: number,
	player: Player?, -- nil: launched by the test bot
	ownId: number,
	prey: Model?, -- the jet it follows
	spared: Model?, -- the jet that has shaken it off, it cannot be hit by accident any more
	sync: number, course: Vector3?, hard: number, -- how long the prey has been turning sharply
}
type Rack = { ammo: number, last: number, rail: number, jet: Model? }
local rockets: { Rocket } = {}
local racks: { [Player]: Rack } = {}
local nextId = 0

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
local function refreshFilter()
	local skip: { Instance } = { jets, parked }
	local bots = workspace:FindFirstChild("Bots")
	if bots then
		table.insert(skip, bots)
	end
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(skip, p.Character)
		end
	end
	rayParams.FilterDescendantsInstances = skip
end

-- how many rockets the plane of this player carries (JetService sets it from the jet template)
local function mostRockets(player: Player): number
	return (player:GetAttribute("MaxRockets") or Config.MaxRockets) :: number
end

local function rackOf(player: Player): Rack
	local r = racks[player]
	if not r then
		r = { ammo = mostRockets(player), last = 0, rail = 1, jet = nil }
		racks[player] = r
		player:SetAttribute("Rockets", r.ammo)
	end
	return r
end
Players.PlayerAdded:Connect(rackOf)
for _, p in Players:GetPlayers() do
	rackOf(p)
end
Players.PlayerRemoving:Connect(function(player)
	racks[player] = nil
end)

-- ===== lock =====
-- The client shows the ring; the server counts by itself how long an enemy has been in front of a jet.
local watching: { [Player]: { [Model]: number } } = {}
Players.PlayerRemoving:Connect(function(player)
	watching[player] = nil
end)

local function crossOf(body: BasePart): Vector3
	return (body.CFrame.LookVector * CombatConfig.BulletSpeed + body.AssemblyLinearVelocity).Unit
end

local function canLock(target: Model): boolean
	local flare = target:GetAttribute("FlareUntil")
	return target.Parent == jets and ((target:GetAttribute("Health") or 0) :: number) > 0 and not target:GetAttribute("Sinking") and not Combat.IsProtected(target)
		and not (typeof(flare) == "number" and flare > workspace:GetServerTimeNow())
end

local WATCH = 0.1
task.spawn(function()
	local cone = math.cos(math.rad(CombatConfig.LockServerDeg))
	local last = os.clock()
	while true do
		task.wait(WATCH)
		local now = os.clock()
		local passed = now - last
		last = now
		for _, player in Players:GetPlayers() do
			local jet = jets:FindFirstChild("Jet_" .. player.UserId) :: Model?
			local body = jet and jet.PrimaryPart
			if not body then
				watching[player] = nil
				continue
			end
			local before = watching[player] or {}
			local new: { [Model]: number } = {}
			local cross = crossOf(body)
			for _, other in jets:GetChildren() do
				if other ~= jet and other:IsA("Model") and other.PrimaryPart and canLock(other) then
					local way = other.PrimaryPart.Position - body.Position
					if way.Magnitude < CombatConfig.LockRange * 1.15 and way.Unit:Dot(cross) > cone then
						new[other] = (before[other] or 0) + passed
					end
				end
			end
			watching[player] = new
		end
	end
end)

local function lose(r: Rocket, why: string)
	local prey = r.prey
	r.prey = nil
	if why ~= "gone" then
		r.spared = prey
		-- turn aside, so that everybody sees the miss
		local side = r.dir:Cross(Vector3.yAxis)
		local away = (if side.Magnitude > 0.1 then side.Unit else Vector3.xAxis) * (if r.id % 2 == 0 then 1 else -1) - Vector3.yAxis
		r.dir = AimMath.Turn(r.dir, away.Unit, math.rad(20))
	end
	RocketFx:FireAllClients("lost", r.id, r.pos, r.dir, r.speed)
	local victim = prey and Players:GetPlayerByUserId((prey:GetAttribute("OwnerUserId") or 0) :: number)
	if victim and why ~= "gone" then
		CombatNotify:FireClient(victim, why)
	end
end

-- a rocket turns after its prey; flares and a sharp turn at the last moment shake it off
local function follow(r: Rocket, dt: number)
	local prey = r.prey :: Model
	local body = prey.PrimaryPart
	if not body or prey.Parent ~= jets or Combat.IsProtected(prey) or ((prey:GetAttribute("Health") or 0) :: number) <= 0 then
		lose(r, "gone")
		return
	end
	local v = body.AssemblyLinearVelocity
	local way = body.Position - r.pos
	if way.Magnitude > 60 and way.Unit:Dot(r.dir) < 0.2 then
		lose(r, "gone") -- flew past
		return
	end
	r.pos, r.dir, r.speed = Config.Home(r.pos, r.dir, r.speed, body.Position, v, dt)
	r.sync += dt
	if r.sync >= Config.HomingSync then
		local course = if v.Magnitude > 20 then v.Unit else nil
		if course and r.course and way.Magnitude < CombatConfig.DodgeRange then
			if AimMath.Angle(course, r.course) / r.sync > CombatConfig.DodgeTurn then
				r.hard += r.sync
			else
				r.hard = 0
			end
			if r.hard >= CombatConfig.DodgeTime then
				lose(r, "dodged")
				return
			end
		end
		r.course = course
		r.sync = 0
		RocketFx:FireAllClients("steer", r.id, r.pos, r.dir, r.speed)
	end
end

local function launch(r: Rocket)
	table.insert(rockets, r)
	local prey = r.prey
	RocketFx:FireAllClients("launch", r.id, r.pos, r.dir, r.speed, if prey then prey:GetAttribute("OwnerUserId") else nil)
end

-- the test bot shoots only when its owner asks for it
Combat.RocketAsked:Connect(function(from: Model, at: Model)
	local a, b = from.PrimaryPart, at.PrimaryPart
	if a and b then
		nextId += 1
		local dir = (b.Position - a.Position).Unit
		launch({ id = nextId, pos = a.Position + dir * 40, dir = dir, speed = 420, life = Config.Life + 2, player = nil,
			ownId = (from:GetAttribute("OwnerUserId") or 0) :: number, prey = at, sync = 0, course = nil, hard = 0 })
	end
end)

-- ===== flares =====
type Pack = { left: number, refill: number, last: number }
local packs: { [Player]: Pack } = {}
local function packOf(player: Player): Pack
	local p = packs[player]
	if not p then
		p = { left = CombatConfig.FlareCharges, refill = 0, last = 0 }
		packs[player] = p
		player:SetAttribute("Flares", p.left)
	end
	return p
end
Players.PlayerAdded:Connect(packOf)
for _, p in Players:GetPlayers() do
	packOf(p)
end
Players.PlayerRemoving:Connect(function(player)
	packs[player] = nil
end)

Flares.OnServerEvent:Connect(function(player)
	local pack = packOf(player)
	local now = os.clock()
	local jet = jets:FindFirstChild("Jet_" .. player.UserId) :: Model?
	local body = jet and jet.PrimaryPart
	if pack.left <= 0 or now - pack.last < 0.5 or not jet or not body or jet:GetAttribute("Sinking") then
		return
	end
	pack.last = now
	pack.left -= 1
	player:SetAttribute("Flares", pack.left)
	jet:SetAttribute("FlareUntil", workspace:GetServerTimeNow() + CombatConfig.FlareTime)
	RocketFx:FireAllClients("flares", 0, body.Position, body.AssemblyLinearVelocity)
	for _, r in rockets do
		if r.prey == jet and (r.pos - body.Position).Magnitude < CombatConfig.FlareRange then
			lose(r, "flared")
		end
	end
end)

local MAX_TURN = math.cos(math.rad(Config.ServerAngleDeg))
-- the pilot aims alone: the client sends where its green cross looks
FireRocket.OnServerEvent:Connect(function(player, wanted, preyId)
	local rack = rackOf(player)
	local now = os.clock()
	if rack.ammo <= 0 or now - rack.last < Config.FireInterval * 0.85 then
		return
	end
	local jet = jets:FindFirstChild("Jet_" .. player.UserId)
	local body = jet and jet:IsA("Model") and jet.PrimaryPart
	if not jet or not body or ((jet:GetAttribute("Health") or 0) :: number) <= 0 or jet:GetAttribute("Sinking") then
		return
	end
	local look = body.CFrame.LookVector
	if typeof(wanted) ~= "Vector3" or wanted ~= wanted or math.abs(wanted.Magnitude - 1) > 0.05 or wanted:Dot(look) < MAX_TURN then
		wanted = look
	end
	Combat.DropProtection(jet) -- who shoots can be shot
	-- the lock of the client counts only if the server has seen it too
	local prey: Model? = nil
	if typeof(preyId) == "number" and preyId == preyId then
		local other = jets:FindFirstChild("Jet_" .. preyId)
		local seen = watching[player]
		if other and other:IsA("Model") and other ~= jet and other.PrimaryPart and seen and (seen[other] or 0) >= CombatConfig.LockServerTime
			and canLock(other) and not Combat.Blocked(body.Position, other.PrimaryPart.Position) then
			prey = other
			seen[other] = nil -- the next rocket needs a new lock
		end
	end
	rack.last = now
	rack.ammo -= 1
	rack.rail = rack.rail % #Config.Rails + 1
	player:SetAttribute("Rockets", rack.ammo)
	nextId += 1
	-- a plane may say where each of its rockets hangs: the last one that is left goes first
	local own = jet:GetAttribute("Rail" .. rack.ammo + 1)
	local from = body.CFrame:PointToWorldSpace(if typeof(own) == "Vector3" then own else Config.Rails[rack.rail])
	local r: Rocket = {
		id = nextId,
		pos = from,
		dir = (body.Position + (wanted :: Vector3) * Config.Converge - from).Unit, -- both rails meet at the cross
		speed = math.max(body.AssemblyLinearVelocity.Magnitude, 100) + Config.StartBoost,
		life = Config.Life,
		player = player,
		ownId = player.UserId,
		prey = prey,
		sync = 0,
		course = nil,
		hard = 0,
	}
	launch(r)
end)

-- a blast beside a building also counts
local near = OverlapParams.new()
near.FilterType = Enum.RaycastFilterType.Include
near.FilterDescendantsInstances = { workspace.World:WaitForChild("Targets") }

local function targetOf(inst: Instance): Model?
	local m = inst:FindFirstAncestorOfClass("Model")
	while m and not lives[m] do
		m = m:FindFirstAncestorOfClass("Model")
	end
	return m
end

RunService.Heartbeat:Connect(function(dt)
	for player, rack in racks do
		local most = mostRockets(player)
		if rack.ammo > most or (rack.ammo < most and os.clock() - rack.last >= Config.ReloadTime) then
			rack.ammo = most
			player:SetAttribute("Rockets", most)
		end
	end
	for player, pack in packs do
		if pack.left < CombatConfig.FlareCharges then
			pack.refill += dt
			if pack.refill >= CombatConfig.FlareReload then
				pack.refill = 0
				pack.left += 1
				player:SetAttribute("Flares", pack.left)
			end
		end
	end
	if #rockets == 0 then
		return
	end
	refreshFilter()
	dt = math.min(dt, 0.1)
	for i = #rockets, 1, -1 do
		local r = rockets[i]
		local from = r.pos
		local homing = r.prey ~= nil
		if homing then
			follow(r, dt)
		else
			r.pos, r.dir, r.speed = Config.Step(r.pos, r.dir, r.speed, dt)
		end
		r.life -= dt
		local hit = workspace:Spherecast(from, Config.RocketRadius, r.pos - from, rayParams)
		local point: Vector3? = hit and hit.Position
		-- another player's jet on the way, closer than the ground or a building
		local enemy, at = nil :: Model?, nil :: Vector3?
		local owner = r.player
		if not owner or owner.Parent then
			-- a rocket aimed by hand is checked against what the pilot saw, a homing one against now
			local seenAt = if homing or not owner then os.clock() else Combat.SeenAt(owner)
			enemy, at = Combat.HitJet(from, point or r.pos, CombatConfig.RocketJetRadius, r.ownId, seenAt)
			if enemy and enemy == r.spared then
				enemy, at = nil, nil
			end
		end
		if enemy and at then
			RocketFx:FireAllClients("hit", r.id, at, "target")
			Combat.ApplyDamage(enemy, CombatConfig.RocketDamage, owner)
			table.remove(rockets, i)
			continue
		end
		if not point and r.pos.Y < 0 then
			point = Vector3.new(r.pos.X, 0, r.pos.Z)
		end
		if point then
			local target = hit and targetOf(hit.Instance)
			if not target then
				for _, p in workspace:GetPartBoundsInRadius(point, Config.BlastRadius, near) do
					if p.Name == "Solid" then
						target = targetOf(p)
						break
					end
				end
			end
			RocketFx:FireAllClients("hit", r.id, point, if target then "target" elseif hit then "ground" else "water")
			if target and owner and owner.Parent then
				damage(target, Config.RocketDamage, owner)
				TargetNotify:FireClient(owner, "hit", target)
			end
			table.remove(rockets, i)
		elseif r.life <= 0 then
			RocketFx:FireAllClients("hit", r.id, r.pos, "air")
			table.remove(rockets, i)
		end
	end
end)

-- ===== bombs =====
-- BombService flies them and asks here: "ahead" = one is on its way to this point, "hit" = it fell
local BombBlast = Instance.new("BindableEvent")
BombBlast.Name = "BombBlast"
BombBlast.Parent = ServerScriptService

BombBlast.Event:Connect(function(what: string, point: Vector3, player: Player)
	-- distance from the blast to the closest wall of every objective around
	local around: { [Model]: number } = {}
	for _, p in workspace:GetPartBoundsInRadius(point, BombConfig.Radius, near) do
		local target = if p.Name == "Solid" then targetOf(p) else nil
		if target then
			local dist = ((p :: Part):GetClosestPointOnSurface(point) - point).Magnitude
			around[target] = math.min(around[target] or math.huge, dist)
		end
	end
	local closest, best = nil :: Model?, math.huge
	for target, dist in around do
		if what == "ahead" then
			warm(target)
			continue
		end
		if dist < best then
			closest, best = target, dist
		end
		local amount = BombConfig.DamageAt(dist)
		if amount > 0 then
			task.delay(dist / BombConfig.Wave, function()
				if target.Parent and player.Parent then
					damage(target, amount, player, BombConfig.Chain)
				end
			end)
		end
	end
	if closest then
		TargetNotify:FireClient(player, "hit", closest)
	end
end)
