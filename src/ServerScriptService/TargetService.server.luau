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
local damage: (Model, number, Player) -> ()

local function destroyTarget(target: Model, life: Life, by: Player)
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
						damage(other, ((other:GetAttribute("MaxHealth") or 100) :: number) * CHAIN_PART, by)
					end
				end)
			end
		end
	end
end

function damage(target: Model, amount: number, player: Player)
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
		destroyTarget(target, life, player)
	elseif health / max <= Config.DamagedAt and life.look == "Intact" then
		show(target, "Damaged")
		target:SetAttribute("Condition", "Damaged")
	end
end

-- ===== rockets =====
type Rocket = { id: number, pos: Vector3, dir: Vector3, speed: number, life: number, player: Player }
type Rack = { ammo: number, refill: number, last: number, rail: number, jet: Model? }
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

local function rackOf(player: Player): Rack
	local r = racks[player]
	if not r then
		r = { ammo = Config.MaxRockets, refill = 0, last = 0, rail = 1, jet = nil }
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

local MAX_TURN = math.cos(math.rad(Config.ServerAngleDeg))
-- the pilot aims alone: the client sends where its green cross looks
FireRocket.OnServerEvent:Connect(function(player, wanted)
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
	rack.last = now
	rack.ammo -= 1
	rack.rail = rack.rail % #Config.Rails + 1
	player:SetAttribute("Rockets", rack.ammo)
	nextId += 1
	local from = body.CFrame:PointToWorldSpace(Config.Rails[rack.rail])
	local r: Rocket = {
		id = nextId,
		pos = from,
		dir = (body.Position + (wanted :: Vector3) * Config.Converge - from).Unit, -- both rails meet at the cross
		speed = math.max(body.AssemblyLinearVelocity.Magnitude, 100) + Config.StartBoost,
		life = Config.Life,
		player = player,
	}
	table.insert(rockets, r)
	RocketFx:FireAllClients("launch", r.id, r.pos, r.dir, r.speed)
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
		if rack.ammo < Config.MaxRockets then
			rack.refill += dt
			if rack.refill >= Config.ReloadTime then
				rack.refill = 0
				rack.ammo += 1
				player:SetAttribute("Rockets", rack.ammo)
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
		r.pos, r.dir, r.speed = Config.Step(r.pos, r.dir, r.speed, dt)
		r.life -= dt
		local hit = workspace:Spherecast(from, Config.RocketRadius, r.pos - from, rayParams)
		local point: Vector3? = hit and hit.Position
		-- another player's jet on the way, closer than the ground or a building
		local enemy, at = nil :: Model?, nil :: Vector3?
		if r.player.Parent then
			enemy, at = Combat.HitJet(from, point or r.pos, CombatConfig.RocketJetRadius, r.player)
		end
		if enemy and at then
			RocketFx:FireAllClients("hit", r.id, at, "target")
			Combat.ApplyDamage(enemy, CombatConfig.RocketDamage, r.player)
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
			if target and r.player.Parent then
				damage(target, Config.RocketDamage, r.player)
				TargetNotify:FireClient(r.player, "hit", target)
			end
			table.remove(rockets, i)
		elseif r.life <= 0 then
			RocketFx:FireAllClients("hit", r.id, r.pos, "air")
			table.remove(rockets, i)
		end
	end
end)
