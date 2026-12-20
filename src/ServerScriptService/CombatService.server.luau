--!strict
-- Player side of combat: leaderstats and the fire button.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local Combat = require(ServerScriptService.Combat)
local FireState = ReplicatedStorage.Remotes.FireState :: RemoteEvent

local function setupStats(player: Player)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	local score = Instance.new("IntValue")
	score.Name = "Очки"
	score.Parent = stats
	local kills = Instance.new("IntValue")
	kills.Name = "Сбито"
	kills.Parent = stats
	stats.Parent = player
	player:SetAttribute("Streak", 0)
end

Players.PlayerAdded:Connect(setupStats)
for _, p in ipairs(Players:GetPlayers()) do
	if not p:FindFirstChild("leaderstats") then
		setupStats(p)
	end
end

-- rate limit: the client only sends press/release changes
local lastMsg: { [Player]: { t: number, n: number } } = {}
Players.PlayerRemoving:Connect(function(p)
	lastMsg[p] = nil
end)

FireState.OnServerEvent:Connect(function(player, firing)
	if typeof(firing) ~= "boolean" then
		return
	end
	local now = os.clock()
	local rec = lastMsg[player]
	if not rec or now - rec.t > 1 then
		rec = { t = now, n = 0 }
		lastMsg[player] = rec
	end
	rec.n += 1
	if rec.n > 20 then
		return
	end
	local jet = workspace:FindFirstChild("Jets") and workspace.Jets:FindFirstChild("Jet_" .. player.UserId)
	if not jet or not jet:IsA("Model") then
		return
	end
	local health = jet:GetAttribute("Health")
	if typeof(health) == "number" and health <= 0 then
		firing = false
	end
	Combat.SetFiring(jet, firing, player)
end)
