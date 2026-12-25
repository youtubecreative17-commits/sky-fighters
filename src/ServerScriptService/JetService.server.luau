--!strict
-- Spawns a jet for every player, hands physics to that player's client,
-- and handles crashes and respawns. The server stays the judge of crashes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.FlightConfig)
local CombatConfig = require(ReplicatedStorage.Shared.CombatConfig)
local TargetConfig = require(ReplicatedStorage.Shared.TargetConfig)
local Airfield = require(ReplicatedStorage.Shared.AirfieldConfig)
local Combat = require(game:GetService("ServerScriptService").Combat)
local CrashEvent = ReplicatedStorage.Remotes.JetCrash :: RemoteEvent
local Burner = ReplicatedStorage.Remotes.Burner :: RemoteEvent
local Notify = ReplicatedStorage.Remotes.CombatNotify :: RemoteEvent
local ReadyEvent = ReplicatedStorage.Remotes.ClientReady :: RemoteEvent
local Planes = require(ReplicatedStorage.Shared.PlaneConfig)
local SwapJet = ReplicatedStorage.Remotes.SwapJet :: RemoteEvent

-- copies of the jets for the loading screen: a client can download only what it can see
local loadFirst = Instance.new("Folder")
loadFirst.Name = "LoadFirst"
for _, name in { "JetTemplate", "BotTemplate" } do
	local source = ServerStorage:FindFirstChild(name)
	for _, d in if source then source:GetDescendants() else {} do
		if d:IsA("MeshPart") then
			local copy = d:Clone()
			copy:ClearAllChildren()
			copy.Parent = loadFirst
		end
	end
end
loadFirst.Parent = ReplicatedStorage

local jetsFolder = workspace:FindFirstChild("Jets") or Instance.new("Folder")
jetsFolder.Name = "Jets"
jetsFolder.Parent = workspace

-- Jets standing or rolling at the base live here: bots only look into workspace.Jets,
-- so the base is a safe zone.
local parkedFolder = workspace:FindFirstChild("ParkedJets") or Instance.new("Folder")
parkedFolder.Name = "ParkedJets"
parkedFolder.Parent = workspace

local airport = workspace:WaitForChild("World"):WaitForChild("Airport")
local RUNWAY = airport:GetAttribute("RunwayCFrame") :: CFrame
local RUNWAY_LENGTH = airport:GetAttribute("RunwayLength") :: number

-- aircraft carrier: catapult tracks in ship axes (from the jet's place to the bow)
local ToCatapult = ReplicatedStorage.Remotes:WaitForChild("ToCatapult") :: RemoteEvent
local carrier = workspace.World:FindFirstChild("AircraftCarrier")
local SHIP = carrier and carrier:GetAttribute("ShipCFrame") :: CFrame?
local DECK = (carrier and carrier:GetAttribute("DeckHeight") or 0) :: number
local CATAPULTS = {
	{ Vector3.new(46, 0, -236), Vector3.new(34, 0, -566) },
	{ Vector3.new(-36, 0, -236), Vector3.new(-24, 0, -566) },
	{ Vector3.new(-72, 0, 92), Vector3.new(-112, 0, -206) },
}

local spawnChoice: { [Player]: string } = {} -- "Airfield" | "Air" | "Carrier"
-- the place of the jet that is changed for another plane
type Spot = { cf: CFrame, catapult: CFrame?, run: number? }
local swapSpot: { [Player]: Spot } = {}
local lastSwap: { [Player]: number } = {}

local activeJets: { [Player]: Model } = {}
local landed: { [Model]: boolean } = {} -- stood at the base: the next take-off is protected
local crashing: { [Player]: boolean } = {}
local lastCrashReport: { [Player]: number } = {}
local burning: { [Player]: boolean } = {} -- afterburner, as the client says; shown by the loop below
local readyPlayers: { [Player]: boolean } = {}

local updateBase: (Model, BasePart, number) -> ()

-- what the world streams around while the player waits for a new jet
local function focusFor(choice: string?): BasePart?
	if choice == "Air" then
		return nil
	end
	local folder = if choice == "Carrier" and carrier then carrier:FindFirstChild("Collision") else airport:FindFirstChild("Ground")
	return folder and folder:FindFirstChild(if choice == "Carrier" and carrier then "Deck" else "Apron") :: BasePart?
end

-- first free catapult: place of the jet and the length of the run
local function freeCatapult(own: Model?): (CFrame?, number)
	if not SHIP then
		return nil, 0
	end
	for _, track in ipairs(CATAPULTS) do
		local up = Vector3.new(0, DECK + Airfield.GearHeight + 0.1, 0)
		local dir = (track[2] - track[1]).Unit
		local start = track[1] + dir * 22
		local cf = SHIP * CFrame.lookAt(start + up, track[2] + up)
		local free = true
		for _, j in pairs(activeJets) do
			local b = j ~= own and j.PrimaryPart
			if b and (b.Position - cf.Position).Magnitude < 60 then
				free = false
				break
			end
		end
		if free then
			return cf, (track[2] - start).Magnitude - 8
		end
	end
	return nil, 0
end

local function destroyJet(player: Player)
	local jet = activeJets[player]
	activeJets[player] = nil
	if jet then
		landed[jet] = nil
		jet:Destroy()
	end
end

local function respawnLater(player: Player)
	-- load the base while the player waits, so the new jet stands on solid ground
	local focus = focusFor(spawnChoice[player])
	if focus then
		player.ReplicationFocus = focus
	end
	task.delay(Config.RespawnDelay, function()
		crashing[player] = nil
		if player.Parent then
			player:LoadCharacter()
		end
	end)
end

-- first free place at the south-west end of the runway
local function airfieldSpawn(): CFrame?
	local y = Airfield.GearHeight + 0.2
	for slot = 0, 23 do
		local side = if slot % 2 == 0 then -26 else 26
		local cf = RUNWAY * CFrame.new(side, y, RUNWAY_LENGTH / 2 - 130 - slot * 45)
		local free = true
		for _, j in pairs(activeJets) do
			local b = j.PrimaryPart
			if b and (b.Position - cf.Position).Magnitude < 48 then
				free = false
				break
			end
		end
		if free then
			return cf
		end
	end
	return nil
end

-- a place in the air away from the other jets
local function airSpawn(): CFrame
	local best, bestGap = CFrame.new(0, Config.SpawnHeight, Config.SpawnZ), -1
	for _ = 1, 20 do
		local cf = CFrame.new(math.random(-900, 900), Config.SpawnHeight, Config.SpawnZ)
		local gap = math.huge
		for _, j in pairs(activeJets) do
			local b = j.PrimaryPart
			if b then
				gap = math.min(gap, (b.Position - cf.Position).Magnitude)
			end
		end
		if gap > bestGap then
			best, bestGap = cf, gap
		end
		if gap > 300 then
			break
		end
	end
	return best
end

local function crash(player: Player, reason: string)
	if crashing[player] then
		return
	end
	crashing[player] = true
	player:SetAttribute("Streak", 0)
	local jet = activeJets[player]
	if jet then
		Combat.SetFiring(jet, false)
	end
	if jet and jet.PrimaryPart and reason ~= "sank" then
		local boom = Instance.new("Explosion")
		boom.Position = jet.PrimaryPart.Position
		boom.BlastRadius = 30
		boom.BlastPressure = 0
		boom.DestroyJointRadiusPercent = 0
		boom.Parent = workspace
	end
	destroyJet(player)
	local character = player.Character
	if character then
		character:Destroy()
	end
	print(`[JetService] {player.Name} crashed: {reason}`)
	respawnLater(player)
end

local function spawnJet(player: Player, character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	character:WaitForChild("HumanoidRootPart")
	humanoid.UseJumpPower = true
	humanoid.JumpPower = 0

	destroyJet(player)
	local jet = (ServerStorage:WaitForChild(Planes.Of(player).Template) :: Model):Clone()
	jet.Name = "Jet_" .. player.UserId
	jet:SetAttribute("OwnerUserId", player.UserId)
	jet:SetAttribute("SpawnedAt", os.clock())
	Combat.SetupHealth(jet, CombatConfig.PlayerMaxHealth)
	player:SetAttribute("MaxRockets", jet:GetAttribute("Rockets") or TargetConfig.MaxRockets)
	player:SetAttribute("MaxBombs", jet:GetAttribute("Bombs") or 0) -- not every plane has them
	burning[player] = nil
	local choice = spawnChoice[player]
	local spot = swapSpot[player]
	swapSpot[player] = nil
	local full: string? = nil
	local runwayPlace: CFrame? = nil
	local catapult: CFrame?, run = nil, 0
	if spot then
		choice = "Airfield"
		runwayPlace = spot.cf
		if spot.catapult then
			catapult, run = spot.catapult, spot.run or 0
		end
	elseif choice == "Carrier" then
		catapult, run = freeCatapult(nil)
		full = if catapult then nil else "КАТАПУЛЬТЫ ЗАНЯТЫ · СТАРТ В ВОЗДУХЕ"
	elseif choice ~= "Air" then
		runwayPlace = airfieldSpawn()
		full = if runwayPlace then nil else "ПОЛОСА ЗАНЯТА · СТАРТ В ВОЗДУХЕ"
	end
	if full then
		choice = "Air"
		task.delay(1, function() -- the HUD needs a moment to appear
			if player.Parent then
				Notify:FireClient(player, "start", full)
			end
		end)
	end
	local onGround = choice ~= "Air"
	jet:SetAttribute("GroundStart", onGround)
	if catapult then
		jet:SetAttribute("CatapultLength", run)
		jet:SetAttribute("Catapult", catapult)
		jet:PivotTo(catapult)
		jet.Parent = parkedFolder
	elseif runwayPlace then
		jet:PivotTo(runwayPlace)
		jet.Parent = parkedFolder
	else
		jet:PivotTo(airSpawn())
		Combat.Protect(jet, CombatConfig.SafeAfterTakeoff)
		jet.Parent = jetsFolder
	end
	landed[jet] = onGround or nil

	for _, d in ipairs(character:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Massless = true
			d.CanCollide = false
			d.Transparency = 1 -- the avatar is bigger than the cockpit
		elseif d:IsA("Decal") then
			d.Transparency = 1
		end
	end

	local seat = jet:WaitForChild("PilotSeat") :: Seat
	character:PivotTo(seat.CFrame + Vector3.new(0, 3, 0))
	seat:Sit(humanoid)

	local body = jet.PrimaryPart :: BasePart
	body.AssemblyLinearVelocity = if onGround then Vector3.zero else body.CFrame.LookVector * Config.SpawnSpeed
	body:SetNetworkOwner(player)
	activeJets[player] = jet
	player.ReplicationFocus = nil -- from now on the world streams around the jet

	humanoid.Died:Connect(function()
		if activeJets[player] == jet then
			crash(player, "pilot died")
		end
	end)
end

local function setupPlayer(player: Player)
	-- the start menu shows the base, so load it first
	local focus = airport:FindFirstChild("Ground") and airport.Ground:FindFirstChild("Apron")
	if focus then
		player.ReplicationFocus = focus
	end
	player.CharacterAdded:Connect(function(character)
		spawnJet(player, character)
	end)
end
Players.PlayerAdded:Connect(setupPlayer)

Players.PlayerRemoving:Connect(function(player)
	destroyJet(player)
	crashing[player] = nil
	lastCrashReport[player] = nil
	burning[player] = nil
	readyPlayers[player] = nil
	spawnChoice[player] = nil
	swapSpot[player], lastSwap[player] = nil, nil
end)

-- The player chose another plane in the hangar: the standing jet is changed for it on the spot.
SwapJet.OnServerEvent:Connect(function(player)
	local now = os.clock()
	if (lastSwap[player] or 0) + 2 > now then
		return
	end
	local jet = activeJets[player]
	local body = jet and jet.PrimaryPart
	if not jet or not body or crashing[player] or jet.Parent ~= parkedFolder or jet:GetAttribute("Sinking")
		or body.AssemblyLinearVelocity.Magnitude > Airfield.RepairMaxSpeed or Planes.Kind(jet) == Planes.Of(player) then
		return
	end
	lastSwap[player] = now
	local place, run = jet:GetAttribute("Catapult"), jet:GetAttribute("CatapultLength")
	local onCatapult = typeof(place) == "CFrame" and typeof(run) == "number" and (place.Position - body.Position).Magnitude < 6
	swapSpot[player] = {
		cf = body.CFrame,
		catapult = if onCatapult then place :: CFrame else nil,
		run = if onCatapult then run :: number else nil,
	}
	local character = player.Character
	destroyJet(player) -- first, or the watchdog finds an empty seat
	if character then
		character:Destroy()
	end
	player:LoadCharacter()
end)

-- A jet in the sea is not blown up: it sinks for a few seconds (WaterFx, FlightClient).
local SINK_TIME = 3.4
local function sink(player: Player, jet: Model)
	if jet:GetAttribute("Sinking") then
		return
	end
	jet:SetAttribute("Sinking", true)
	Combat.SetFiring(jet, false)
	task.delay(SINK_TIME, function()
		if activeJets[player] == jet then
			crash(player, "sank")
		end
	end)
end

-- Client reports a collision. It can only crash its own jet, so the only
-- check needed is that a jet exists and reports are not spammed.
CrashEvent.OnServerEvent:Connect(function(player, what)
	local now = os.clock()
	if (lastCrashReport[player] or 0) + 0.5 > now then
		return
	end
	lastCrashReport[player] = now
	local jet = activeJets[player]
	if jet and what == "water" and jet.PrimaryPart and jet.PrimaryPart.Position.Y < 60 then
		sink(player, jet)
	elseif jet and not jet:GetAttribute("Sinking") then
		crash(player, "collision")
	end
end)

Burner.OnServerEvent:Connect(function(player, on)
	burning[player] = on == true or nil
end)

-- Safe zone and repair at the base.
local LANDED_SPEED = 60
function updateBase(jet: Model, body: BasePart, dt: number)
	local l = RUNWAY:PointToObjectSpace(body.Position)
	local inside = math.abs(l.X + 130) < Airfield.BaseHalfX and math.abs(l.Z) < Airfield.BaseHalfZ
	local onCarrier = false
	if SHIP and not inside then
		l = SHIP:PointToObjectSpace(body.Position) - Vector3.new(0, DECK, 0)
		onCarrier = math.abs(l.X) < Airfield.DeckHalfX and math.abs(l.Z) < Airfield.DeckHalfZ and l.Y > 0
		inside = onCarrier
	end
	if jet:GetAttribute("OnCarrier") ~= onCarrier then
		jet:SetAttribute("OnCarrier", onCarrier)
	end
	if jet.Parent == parkedFolder then
		if body.AssemblyLinearVelocity.Magnitude < LANDED_SPEED then
			landed[jet] = true
		end
		if not inside or l.Y > Airfield.AirborneAbove then
			if landed[jet] then -- a low pass over the runway gives no extra protection
				landed[jet] = nil
				Combat.Protect(jet, CombatConfig.SafeAfterTakeoff)
			end
			jet.Parent = jetsFolder
			return
		end
	elseif inside and l.Y < Airfield.ParkedBelow then
		Combat.SetFiring(jet, false)
		Combat.DropProtection(jet) -- the base itself protects
		jet.Parent = parkedFolder
	end
	if jet.Parent ~= parkedFolder or body.AssemblyLinearVelocity.Magnitude > Airfield.RepairMaxSpeed then
		return
	end
	local health, maxHealth = jet:GetAttribute("Health"), jet:GetAttribute("MaxHealth")
	if typeof(health) == "number" and typeof(maxHealth) == "number" and health > 0 and health < maxHealth then
		health = math.min(maxHealth, health + Airfield.RepairPerSecond * dt)
		jet:SetAttribute("Health", health)
		for name, limit in pairs({ DamageSmoke = CombatConfig.SmokeAt, DamageFire = CombatConfig.FireAt }) do
			local fx = body:FindFirstChild(name)
			if fx and health / maxHealth >= limit then
				fx:Destroy()
			end
		end
	end
end

-- Server-side watchdog: altitude, speed and pilot still in the seat.
local accum = 0
RunService.Heartbeat:Connect(function(dt)
	accum += dt
	if accum < 0.25 then
		return
	end
	accum = 0
	for player, jet in pairs(activeJets) do
		local body = jet.PrimaryPart
		if not body then
			continue
		end
		local flame = burning[player] or nil
		if jet:GetAttribute("Burner") ~= flame then
			jet:SetAttribute("Burner", flame)
		end
		-- battle zone: warn, then destroy after OutOfBoundsTime seconds
		local p = body.Position - Config.MapCenter
		local outside = math.abs(p.X) > Config.MapHalf or math.abs(p.Z) > Config.MapHalf
		local deadline = jet:GetAttribute("OutOfBoundsDeadline")
		if outside and typeof(deadline) ~= "number" then
			jet:SetAttribute("OutOfBoundsDeadline", workspace:GetServerTimeNow() + Config.OutOfBoundsTime)
		elseif not outside and deadline ~= nil then
			jet:SetAttribute("OutOfBoundsDeadline", nil)
		end
		local health = jet:GetAttribute("Health")
		if outside and typeof(deadline) == "number" and workspace:GetServerTimeNow() > deadline then
			crash(player, "left the battle zone")
		elseif typeof(health) == "number" and health <= 0 then
			crash(player, "shot down")
		elseif body.Position.Y < Config.MinAltitude then
			sink(player, jet)
		elseif body.AssemblyLinearVelocity.Magnitude > Config.MaxSpeed * 1.5 then
			crash(player, "impossible speed")
		else
			local seat = jet:FindFirstChild("PilotSeat") :: Seat?
			local character = player.Character
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if seat and humanoid and seat.Occupant ~= humanoid and os.clock() - (jet:GetAttribute("SpawnedAt") or 0) > 2 then
				crash(player, "left the cockpit")
			else
				updateBase(jet, body, 0.25)
			end
		end
	end
end)

for _, player in ipairs(Players:GetPlayers()) do
	setupPlayer(player)
end

-- The first jet appears only when the client has finished loading. Otherwise
-- it would hang in the air as a free target for bots behind a loading screen.
-- The same event carries the choice of the start place, also for later respawns.
ReadyEvent.OnServerEvent:Connect(function(player, choice)
	if choice == "Airfield" or choice == "Air" or choice == "Carrier" then
		spawnChoice[player] = choice
		local focus = focusFor(choice)
		if (crashing[player] or not readyPlayers[player]) and focus then
			player.ReplicationFocus = focus
		end
	end
	if readyPlayers[player] then
		return
	end
	readyPlayers[player] = true
	-- the ground of the start has to be there before the jet stands on it
	local start = focusFor(spawnChoice[player])
	if start then
		pcall(function()
			player:RequestStreamAroundAsync(start.Position, 5)
		end)
	end
	if player.Parent then
		player:LoadCharacter()
	end
end)

-- A jet standing on the carrier deck asks to be put on a free catapult. The client owns
-- the physics, so it moves the jet itself when the attribute changes.
local lastCatapultAsk: { [Player]: number } = {}
ToCatapult.OnServerEvent:Connect(function(player)
	local now = os.clock()
	if (lastCatapultAsk[player] or 0) + 1 > now then
		return
	end
	lastCatapultAsk[player] = now
	local jet = activeJets[player]
	local body = jet and jet.PrimaryPart
	if not jet or not body or jet.Parent ~= parkedFolder or not jet:GetAttribute("OnCarrier") or body.AssemblyLinearVelocity.Magnitude > 10 then
		return
	end
	local cf, run = freeCatapult(jet)
	if cf then
		jet:SetAttribute("CatapultLength", run)
		jet:SetAttribute("Catapult", cf)
		jet:SetAttribute("CatapultId", now) -- the client listens to this one
	end
end)
Players.PlayerRemoving:Connect(function(player)
	lastCatapultAsk[player] = nil
end)
