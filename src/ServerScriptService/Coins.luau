--!strict
-- Coins of the players: only the server changes them. They are saved as "what was earned
-- since the last save" added to the stored number, so a failed load can never erase coins.
-- That number is everything ever earned. Purchases are a second record { spent, up, own, wear }
-- written in one step: a player can not pay without getting the thing or get it without paying.
-- Coins to spend = earned - spent.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Coins = {}
Coins.Slots = { "Skin", "Trail", "Emblem", "Sticker", "Frame", "Victory", "Canopy", "Plane" }
local KEY = "coins_"
local BOUGHT_KEY = "bought_"
local AUTOSAVE = 120
-- Only for Play in Roblox Studio: free coins to try the planes and skins. Nothing is loaded or
-- saved then, so the real coins stay as they are. The published game never gets them. 0 = off.
local STUDIO_COINS = 1000000
local TRYING = RunService:IsStudio() and STUDIO_COINS > 0

-- up: level of every upgrade, own: bought things, wear: slot -> the thing on the jet
type Bought = { spent: number, up: { [string]: number }, own: { [string]: boolean }, wear: { [string]: string } }
type Wallet = {
	value: IntValue, earned: number, unsaved: number, loaded: boolean, saving: boolean,
	bought: Bought?, buying: boolean, offline: boolean, changed: boolean, -- changed: `wear` is not saved yet
}
local wallets: { [Player]: Wallet } = {}

local store: DataStore? = nil
if not TRYING then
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
	record.own = if typeof(record.own) == "table" then record.own else {}
	record.wear = if typeof(record.wear) == "table" then record.wear else {}
	return record
end

local function show(player: Player, w: Wallet)
	local bought = w.bought
	w.value.Value = math.max(0, w.earned + w.unsaved - (if bought then bought.spent else 0))
	for id, level in if bought then bought.up else {} do
		player:SetAttribute("Up" .. id, level) -- read by the flight, the radar and the shop
	end
	if bought then
		for id in bought.own do
			player:SetAttribute("Own_" .. id, true)
		end
		for _, slot in Coins.Slots do
			local id = bought.wear[slot]
			player:SetAttribute("Wear" .. slot, if id and bought.own[id] then id else nil)
		end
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

-- what the jet wears is saved now and then, not at every change
local function saveWear(player: Player, tries: number)
	local w = wallets[player]
	if not w or not w.changed or not w.bought or w.offline or w.buying then
		return
	end
	w.changed = false
	local wear = table.clone(w.bought.wear)
	for i = 1, tries do
		local ok, result = pcall(function()
			return (store :: DataStore):UpdateAsync(BOUGHT_KEY .. player.UserId, function(old)
				local record = clean(old)
				record.wear = wear
				return record
			end)
		end)
		if ok then
			return
		elseif i == tries then
			warn("[Coins] the look of the jet is not saved:", result)
			w.changed = true
		else
			task.wait(2 ^ i)
		end
	end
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

function Coins.Owns(player: Player, id: string): boolean
	local w = wallets[player]
	return w ~= nil and w.bought ~= nil and w.bought.own[id] == true
end

-- `possible` looks whether the record still allows the purchase, `give` puts the thing into it
-- answers "ok" | "poor" | "wait" (not loaded yet) | "fail" (not saved, nothing is paid)
local function purchase(player: Player, price: number, possible: (Bought) -> boolean, give: (Bought) -> ()): string
	local w = wallets[player]
	local bought = w and w.bought
	if not w or not bought or w.buying then
		return "wait"
	elseif w.earned + w.unsaved - bought.spent < price then
		return "poor"
	end
	if w.offline then
		give(bought)
		bought.spent += price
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
		local done = false
		local ok, result = pcall(function()
			return (store :: DataStore):UpdateAsync(BOUGHT_KEY .. player.UserId, function(old)
				local record = clean(old)
				latest, done = record, false
				record.wear = table.clone(bought.wear)
				-- another server may have sold something in the meantime
				if not possible(record) or w.earned - record.spent < price then
					return nil
				end
				give(record)
				record.spent += price
				done = true
				return record
			end)
		end)
		if ok and latest then
			w.bought = latest
			if done then
				w.changed = false
			end
			show(player, w)
			answer = if done then "ok" else "poor"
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

local function ready(player: Player): Bought?
	local w = wallets[player]
	if not w or w.buying then
		return nil
	end
	if not w.bought and w.offline then
		w.bought = clean(nil)
	end
	return if w.loaded or w.offline then w.bought else nil
end

-- the next level of an upgrade; prices[i] = price of level i. Also answers "max"
function Coins.Buy(player: Player, id: string, prices: { number }): string
	local bought = ready(player)
	if not bought then
		return "wait"
	end
	local level = bought.up[id] or 0
	local price = prices[level + 1]
	if not price then
		return "max"
	end
	return purchase(player, price, function(record)
		return (record.up[id] or 0) == level
	end, function(record)
		record.up[id] = level + 1
	end)
end

-- things of the catalogue for one price; `wear` = slots to change at once
function Coins.BuyThings(player: Player, ids: { string }, price: number, wear: { [string]: string }): string
	if not ready(player) then
		return "wait"
	end
	return purchase(player, price, function(record)
		for _, id in ids do
			if record.own[id] then
				return false
			end
		end
		return true
	end, function(record)
		for _, id in ids do
			record.own[id] = true
		end
		for slot, id in wear do
			record.wear[slot] = id
		end
	end)
end

-- wear[slot] = a bought thing, or false to take it off
function Coins.Wear(player: Player, wear: { [string]: any }): string
	local bought = ready(player)
	local w = wallets[player]
	if not bought or not w then
		return "wait"
	end
	for _, id in wear do
		if id and not bought.own[id] then
			return "fail"
		end
	end
	for slot, id in wear do
		bought.wear[slot] = id or nil
	end
	w.changed = true
	show(player, w)
	return "ok"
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
	wallets[player] = { value = v, earned = 0, unsaved = if TRYING then STUDIO_COINS else 0, loaded = false, saving = false, bought = nil, buying = false, offline = false, changed = false }
	show(player, wallets[player])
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
		saveWear(player, 3)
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
				saveWear(player, 2)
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
				task.spawn(saveWear, player, 1)
				task.spawn(loadBought, player, 1) -- if it failed before
				task.wait(0.2)
			end
		end
	end)
end

return Coins
