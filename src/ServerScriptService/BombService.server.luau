--!strict
-- Air bombs. The server counts them, flies them and decides where they fall;
-- TargetService hurts the buildings around (event BombBlast) and pays the coins.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")

local Config = require(ReplicatedStorage.Shared.BombConfig)
local Combat = require(ServerScriptService.Combat)
local remotes = ReplicatedStorage.Remotes
local function remote(name: string): RemoteEvent
	local r = remotes:FindFirstChild(name) or Instance.new("RemoteEvent")
	r.Name = name
	r.Parent = remotes
	return r :: RemoteEvent
end
local DropBomb = remote("DropBomb") -- client -> server: place and speed of the jet
local BombFx = remote("BombFx") -- server -> clients: drops and hits
local BombBlast = ServerScriptService:WaitForChild("BombBlast") :: BindableEvent
local jets = workspace:WaitForChild("Jets")

type Bomb = { id: number, from: Vector3, v: Vector3, t: number, player: Player }
local bombs: { Bomb } = {}
local nextId = 0
local params = Config.Params()

-- the load belongs to the pilot, not to the jet: a crash does not reload it
type Bay = { left: number, last: number }
local bays: { [Player]: Bay } = {}
local function most(player: Player): number
	return (player:GetAttribute("MaxBombs") or 0) :: number
end
local function setup(player: Player)
	local bay: Bay = { left = most(player), last = -math.huge }
	bays[player] = bay
	player:SetAttribute("Bombs", bay.left)
	-- JetService writes the number of the plane at every start
	player:GetAttributeChangedSignal("MaxBombs"):Connect(function()
		bay.left = if os.clock() - bay.last >= Config.Reload then most(player) else math.min(bay.left, most(player))
		player:SetAttribute("Bombs", bay.left)
	end)
end
Players.PlayerAdded:Connect(setup)
for _, p in Players:GetPlayers() do
	setup(p)
end
Players.PlayerRemoving:Connect(function(player)
	bays[player] = nil
end)

local function near(value: any, own: Vector3, slack: number): Vector3
	-- NaN fails every comparison, so it falls back to what the server sees
	return if typeof(value) == "Vector3" and (value - own).Magnitude < slack then value else own
end

DropBomb.OnServerEvent:Connect(function(player, place, speed)
	local bay = bays[player]
	local now = os.clock()
	if not bay or bay.left <= 0 or now - bay.last < Config.Interval * 0.85 then
		return
	end
	local jet = jets:FindFirstChild("Jet_" .. player.UserId) :: Model? -- jets at the base are in another folder
	local body = jet and jet.PrimaryPart
	if not jet or not body or ((jet:GetAttribute("Health") or 0) :: number) <= 0 or jet:GetAttribute("Sinking") then
		return
	end
	Combat.DropProtection(jet) -- who attacks can be shot
	local own = jet:GetAttribute("Pylon" .. bay.left) -- of this plane
	local pylon = if typeof(own) == "Vector3" then own else Config.Pylons[(bay.left - 1) % #Config.Pylons + 1]
	bay.left -= 1
	bay.last = now
	player:SetAttribute("Bombs", bay.left)
	player:SetAttribute("BombsBackAt", workspace:GetServerTimeNow() + Config.Reload)

	-- the pilot aimed from the place that he saw, the server knows it a moment later
	local at = near(place, body.Position, Config.PlaceSlack)
	local v = near(speed, body.AssemblyLinearVelocity, Config.SpeedSlack) + Config.Push
	nextId += 1
	local bomb: Bomb = { id = nextId, from = at + body.CFrame:VectorToWorldSpace(pylon), v = v, t = 0, player = player }
	table.insert(bombs, bomb)
	BombFx:FireAllClients("drop", bomb.id, bomb.from, bomb.v, player.UserId)
	local landing = Config.Land(bomb.from, bomb.v, Config.Life, params)
	if landing then
		BombBlast:Fire("ahead", landing.point, player) -- the ruins are sent to the clients while it falls
	end
end)

RunService.Heartbeat:Connect(function(dt)
	for player, bay in bays do
		if bay.left < most(player) and os.clock() - bay.last >= Config.Reload then
			bay.left = most(player)
			player:SetAttribute("Bombs", bay.left)
		end
	end
	for i = #bombs, 1, -1 do
		local b = bombs[i]
		local before = b.t
		b.t += math.min(dt, 0.1)
		local landing = Config.Between(b.from, b.v, before, b.t, params)
		if landing then
			table.remove(bombs, i)
			BombFx:FireAllClients("hit", b.id, landing.point, landing.water)
			if b.player.Parent then
				BombBlast:Fire("hit", landing.point, b.player)
			end
		elseif b.t > Config.Life then
			table.remove(bombs, i)
			BombFx:FireAllClients("gone", b.id)
		end
	end
end)
