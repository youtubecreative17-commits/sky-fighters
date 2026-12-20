--!strict
-- Coins of the players: only the server changes them. They are saved as "what was earned
-- since the last save" added to the stored number, so a failed load can never erase coins.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Coins = {}
local KEY = "coins_"
local AUTOSAVE = 120

type Wallet = { value: IntValue, unsaved: number, loaded: boolean, saving: boolean }
local wallets: { [Player]: Wallet } = {}

local store: DataStore? = nil
do
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore("SkyFightersCoins_v1")
	end)
	if ok then
		store = result
	else
		warn("[Coins] saving is off:", result)
	end
end

-- adds `delta` to the stored coins and returns the new number
local function commit(userId: number, delta: number, tries: number): number?
	if not store then
		return nil
	end
	for i = 1, tries do
		local ok, result = pcall(function()
			return (store :: DataStore):UpdateAsync(KEY .. userId, function(old)
				local now = if typeof(old) == "number" and old == old then old else 0
				return math.max(0, math.floor(now + delta))
			end)
		end)
		if ok then
			return result
		end
		if i == tries then
			warn("[Coins] save failed:", result)
		else
			task.wait(2 ^ i)
		end
	end
	return nil
end

local function save(player: Player, tries: number)
	local w = wallets[player]
	if not w or w.saving or (w.unsaved == 0 and w.loaded) then
		return
	end
	w.saving = true
	local delta = w.unsaved
	local total = commit(player.UserId, delta, tries)
	if total then
		w.unsaved -= delta
		w.loaded = true
		w.value.Value = total + w.unsaved
		player:SetAttribute("CoinsSaved", true)
	end
	w.saving = false
end

function Coins.Add(player: Player, amount: number)
	local w = wallets[player]
	if not w or amount ~= amount or amount <= 0 then
		return
	end
	amount = math.floor(amount)
	w.unsaved += amount
	w.value.Value += amount
end

function Coins.Get(player: Player): number
	local w = wallets[player]
	return if w then w.value.Value else 0
end

local function setup(player: Player)
	if wallets[player] then
		return
	end
	local stats = player:WaitForChild("leaderstats", 20)
	if not stats or wallets[player] then
		return
	end
	local old = stats:FindFirstChild("Очки") -- coins replace the old points
	if old then
		old:Destroy()
	end
	local v = Instance.new("IntValue")
	v.Name = "Монеты"
	v.Parent = stats
	wallets[player] = { value = v, unsaved = 0, loaded = false, saving = false }
	save(player, 4) -- loads: adds zero and returns the stored number
end

function Coins.Start()
	Players.PlayerAdded:Connect(setup)
	for _, p in Players:GetPlayers() do
		task.spawn(setup, p)
	end
	Players.PlayerRemoving:Connect(function(player)
		local w = wallets[player]
		while w and w.saving do
			task.wait(0.1)
		end
		save(player, 4)
		wallets[player] = nil
	end)
	game:BindToClose(function()
		local left = 0
		for player in wallets do
			left += 1
			task.spawn(function()
				local w = wallets[player]
				while w and w.saving do
					task.wait(0.1)
				end
				save(player, 2)
				left -= 1
			end)
		end
		local limit = os.clock() + (if RunService:IsStudio() then 3 else 20)
		while left > 0 and os.clock() < limit do
			task.wait(0.1)
		end
	end)
	task.spawn(function()
		while true do
			task.wait(AUTOSAVE)
			for player in wallets do
				task.spawn(save, player, 2)
				task.wait(0.2)
			end
		end
	end)
end

return Coins
