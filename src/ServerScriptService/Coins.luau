--!strict
-- Coins of the players: only the server changes them. They are saved as "what was earned
-- since the last save" added to the stored number, so a failed load can never erase coins.
-- That number is everything ever earned. Purchases are a second record { spent, up } written in one
-- step: a player can not pay without getting the thing or get it without paying.
-- Coins to spend = earned - spent.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Coins = {}
local KEY = "coins_"
local BOUGHT_KEY = "bought_"
local AUTOSAVE = 120

type Bought = { spent: number, up: { [string]: number } } -- up: level of every upgrade
type Wallet = {
	value: IntValue, earned: number, unsaved: number, loaded: boolean, saving: boolean,
	bought: Bought?, buying: boolean, offline: boolean,
}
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

local function clean(old: any): Bought
	local record = if typeof(old) == "table" then old else {}
	record.spent = if typeof(record.spent) == "number" then record.spent else 0
	record.up = if typeof(record.up) == "table" then record.up else {}
	return record
end

local function show(player: Player, w: Wallet)
	local bought = w.bought
	w.value.Value = math.max(0, w.earned + w.unsaved - (if bought then bought.spent else 0))
	for id, level in if bought then bought.up else {} do
		player:SetAttribute("Up" .. id, level) -- read by the flight, the radar and the shop
	end
end

local function loadBought(player: Player, tries: number)
	local w = wallets[player]
	if not w or w.bought then
		return
	end
	for i = 1, if store then tries else 0 do
		local ok, result = pcall(function()
			return (store :: DataStore):GetAsync(BOUGHT_KEY .. player.UserId)
		end)
		if w.bought then
			return
		elseif ok then
			w.bought = clean(result)
			show(player, w)
			return
		elseif i == tries then
			warn("[Coins] purchases not loaded:", result)
		else
			task.wait(2 ^ i)
		end
	end
	w.offline = RunService:IsStudio() -- in Studio the shop works without saving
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
		w.earned = total
		show(player, w)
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
	show(player, w)
end

function Coins.Get(player: Player): number
	local w = wallets[player]
	return if w then w.value.Value else 0
end

-- the next level of an upgrade; prices[i] = price of level i
-- answers "ok" | "poor" | "max" | "wait" (not loaded yet) | "fail" (not saved, nothing is paid)
function Coins.Buy(player: Player, id: string, prices: { number }): string
	local w = wallets[player]
	if not w or w.buying then
		return "wait"
	end
	if not w.bought and w.offline then
		w.bought = clean(nil)
	end
	local bought = w.bought
	if not bought or not (w.loaded or w.offline) then
		return "wait"
	end
	local level = bought.up[id] or 0
	local price = prices[level + 1]
	if not price then
		return "max"
	elseif w.earned + w.unsaved - bought.spent < price then
		return "poor"
	end
	if w.offline then
		bought.up[id], bought.spent = level + 1, bought.spent + price
		show(player, w)
		return "ok"
	end

	w.buying = true
	local answer = "fail"
	-- only coins that are already saved can be spent
	if w.earned - bought.spent < price then
		while w.saving do
			task.wait(0.1)
		end
		save(player, 2)
	end
	if w.earned - bought.spent >= price then
		local latest: Bought? = nil
		local ok, result = pcall(function()
			return (store :: DataStore):UpdateAsync(BOUGHT_KEY .. player.UserId, function(old)
				local record = clean(old)
				latest = record
				-- another server may have sold something in the meantime
				if (record.up[id] or 0) ~= level or w.earned - record.spent < price then
					return nil
				end
				record.up[id] = level + 1
				record.spent += price
				return record
			end)
		end)
		if ok and latest then
			w.bought = latest
			show(player, w)
			answer = if (latest.up[id] or 0) > level then "ok" else "poor"
		else
			warn("[Coins] purchase not saved:", result)
			-- the store may have written it anyway: look again before the next purchase
			w.bought = nil
			task.spawn(loadBought, player, 3)
		end
	end
	w.buying = false
	return answer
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
	wallets[player] = { value = v, earned = 0, unsaved = 0, loaded = false, saving = false, bought = nil, buying = false, offline = false }
	task.spawn(loadBought, player, 4)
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
				task.spawn(loadBought, player, 1) -- if it failed before
				task.wait(0.2)
			end
		end
	end)
end

return Coins
