--!strict
-- The shop: a row of cards, the chosen upgrade on the right.
-- Opened from the start menu, or by a button while the jet stands at the base.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ui = require(Shared:WaitForChild("GlassUi"))
local Upgrades = require(Shared:WaitForChild("UpgradeConfig"))
local ShopBuy = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("ShopBuy") :: RemoteFunction
local make, C = Ui.Make, Ui.Color
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local parked = workspace:WaitForChild("ParkedJets")

local LEVELS = #Upgrades.Prices
local STANDING = 6 -- studs/s, slower = the jet stands

local gui, root = Ui.Screen("Shop", 30)
gui.Enabled = false
make("Frame", {
	Name = "Shade", BackgroundColor3 = C.Glass, BackgroundTransparency = 0.12, BorderSizePixel = 0, Active = true,
	Position = UDim2.fromOffset(-300, -300), Size = UDim2.new(1, 600, 1, 600), ZIndex = 0,
}, root)
Ui.Text(root, { Name = "Title", Text = "Магазин", TextSize = 28, Position = UDim2.fromOffset(22, 12), Size = UDim2.fromOffset(300, 40) })
local back = make("TextButton", { Name = "Close", Text = "×", Font = Ui.Font, TextSize = 30, TextColor3 = C.White, AutoButtonColor = false, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, 10), Size = UDim2.fromOffset(44, 44) }, root)
Ui.Glass(back)
Ui.PressLook(back)
local purse = make("Frame", { Name = "Coins", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -78, 0, 14), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 36) }, root)
Ui.Glass(purse)
make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 16) }, purse)
Ui.Icon(purse, "coin", 22, C.Gold, { Position = UDim2.fromOffset(0, 7) })
local purseText = Ui.Text(purse, { Text = "0", TextSize = 17, Position = UDim2.fromOffset(30, 0), Size = UDim2.fromOffset(0, 36), AutomaticSize = Enum.AutomaticSize.X })

-- a row of small bars, one for each level
local function bars(parent: Instance, props: { [string]: any }): { Frame }
	local line = make("Frame", { Name = "Bars", BackgroundTransparency = 1 }, nil)
	for k, v in props do
		line[k] = v
	end
	line.Parent = parent
	local list = {}
	for i = 1, LEVELS do
		local bar = make("Frame", { Name = "Bar" .. i, BorderSizePixel = 0, Position = UDim2.new((i - 1) / LEVELS, 2, 0, 0), Size = UDim2.new(1 / LEVELS, -4, 1, 0) }, line)
		Ui.Round(bar)
		list[i] = bar
	end
	return list
end
local function paint(list: { Frame }, level: number, nextToo: boolean)
	for i, bar in list do
		local ahead = nextToo and i == level + 1
		bar.BackgroundColor3 = if i <= level or ahead then C.Gold else C.White
		bar.BackgroundTransparency = if i <= level then 0 elseif ahead then 0.55 else 0.82
	end
end

-- ===== the cards =====
local PANEL = 246
local list = make("Frame", { Name = "Cards", BackgroundTransparency = 1, Position = UDim2.fromOffset(22, 68), Size = UDim2.new(1, -(22 + 14 + PANEL + 22), 1, -(68 + 66)) }, root)
Ui.Text(root, {
	Name = "Hint", Text = "Копи монеты в боях: за сбитого игрока 100,\nза целую базу до 2 820.", TextSize = 13, Font = Enum.Font.GothamMedium, TextColor3 = C.Soft,
	TextYAlignment = Enum.TextYAlignment.Top, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 22, 1, -14), Size = UDim2.fromOffset(420, 40),
})
local function picture(parent: Instance, id: string)
	local middle, place = Vector2.new(0.5, 0.5), UDim2.new(0.5, 0, 0.5, -42)
	if id ~= "Radar" then
		Ui.Icon(parent, if id == "Engine" then "burn" else "plane", 78, C.White, { AnchorPoint = middle, Position = place, Rotation = if id == "Turn" then 40 else 0 })
		return
	end
	-- a radar: rings, the beam and a found jet
	local disc = make("Frame", { Name = "Icon", BackgroundTransparency = 1, AnchorPoint = middle, Position = place, Size = UDim2.fromOffset(72, 72) }, parent)
	Ui.Round(disc)
	Ui.Line(disc, C.White, 4)
	local ring = make("Frame", { BackgroundTransparency = 1, AnchorPoint = middle, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(34, 34) }, disc)
	Ui.Round(ring)
	Ui.Line(ring, C.White, 3)
	make("Frame", { BackgroundColor3 = C.White, BorderSizePixel = 0, AnchorPoint = middle, Position = UDim2.fromOffset(48, 24), Size = UDim2.fromOffset(36, 4), Rotation = -45 }, disc)
	local dot = make("Frame", { BackgroundColor3 = C.Gold, BorderSizePixel = 0, AnchorPoint = middle, Position = UDim2.fromOffset(19, 24), Size = UDim2.fromOffset(9, 9) }, disc)
	Ui.Round(dot)
end
local chosen = Upgrades.List[1]
local message, messageColor = nil :: string?, C.Soft
local busy = false
local refresh: () -> ()
local rows: { [string]: { button: TextButton, bars: { Frame }, price: TextLabel, coin: ImageLabel } } = {}
for i, upgrade in Upgrades.List do
	local b = make("TextButton", {
		Name = upgrade.Id, Text = "", AutoButtonColor = false, Position = UDim2.new((i - 1) / 3, (i - 1) * 4, 0, 0), Size = UDim2.new(1 / 3, -8, 1, 0),
	}, list)
	Ui.Glass(b, 14)
	Ui.PressLook(b)
	picture(b, upgrade.Id)
	Ui.Text(b, { Name = "Word", Text = upgrade.Title, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Center, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 0, 1, -58), Size = UDim2.new(1, 0, 0, 20) })
	local cost = make("Frame", { Name = "Cost", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -34), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 18) }, b)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 5), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, cost)
	rows[upgrade.Id] = {
		button = b, bars = bars(b, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, -14), Size = UDim2.new(1, -24, 0, 6) }),
		coin = Ui.Icon(cost, "coin", 16, C.Gold, { LayoutOrder = 1 }),
		price = Ui.Text(cost, { Name = "Price", TextSize = 14, LayoutOrder = 2, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 18) }),
	}
	b.Activated:Connect(function()
		if not busy then
			chosen, message = upgrade, nil
			refresh()
		end
	end)
end

-- ===== the chosen one =====
local card = make("Frame", { Name = "Card", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, 68), Size = UDim2.new(0, PANEL, 1, -(68 + 16)) }, root)
Ui.Glass(card, 14)
local title = Ui.Text(card, { Name = "Title", TextSize = 20, Position = UDim2.fromOffset(16, 12), Size = UDim2.new(1, -32, 0, 24) })
local about = Ui.Text(card, { Name = "About", TextSize = 12, Font = Enum.Font.GothamMedium, TextColor3 = C.Soft, Position = UDim2.fromOffset(16, 37), Size = UDim2.new(1, -32, 0, 16) })
local levelText = Ui.Text(card, { Name = "Level", TextSize = 13, Position = UDim2.fromOffset(16, 66), Size = UDim2.new(1, -32, 0, 16) })
local cardBars = bars(card, { Position = UDim2.fromOffset(14, 87), Size = UDim2.new(1, -28, 0, 8) })
local unit = Ui.Text(card, { Name = "Unit", TextSize = 12, TextColor3 = C.Soft, Position = UDim2.fromOffset(16, 108), Size = UDim2.new(1, -32, 0, 16) })
local now = Ui.Text(card, { Name = "Now", TextSize = 20, Position = UDim2.fromOffset(16, 125), Size = UDim2.new(1, -32, 0, 24) })
local gain = Ui.Text(card, { Name = "Gain", TextSize = 13, TextColor3 = C.Green, TextXAlignment = Enum.TextXAlignment.Right, Position = UDim2.fromOffset(16, 128), Size = UDim2.new(1, -32, 0, 20) })
local note = Ui.Text(card, { Name = "Note", TextSize = 12, TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Bottom, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -68), Size = UDim2.new(1, -32, 0, 30) })
local buy = make("TextButton", {
	Name = "Buy", Font = Ui.Font, TextSize = 17, TextColor3 = C.Ink, BackgroundColor3 = C.Gold, BorderSizePixel = 0, AutoButtonColor = false,
	AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -14), Size = UDim2.new(1, -28, 0, 46),
}, card)
Ui.Round(buy, 12)

local function coins(): number
	local stats = player:FindFirstChild("leaderstats")
	local value = stats and stats:FindFirstChild("Монеты") :: IntValue?
	return if value then value.Value else 0
end

function refresh()
	local have = coins()
	purseText.Text = Ui.Spaced(have)
	for _, upgrade in Upgrades.List do
		local row, level = rows[upgrade.Id], Upgrades.Level(player, upgrade.Id)
		local price = Upgrades.Prices[level + 1]
		paint(row.bars, level, false)
		row.coin.Visible = price ~= nil
		row.price.Text = if price then Ui.Spaced(price) else "Максимум"
		row.price.TextColor3 = if price then C.White else C.Green
		local line = row.button:FindFirstChild("Line") :: UIStroke
		local mine = upgrade == chosen
		line.Color, line.Thickness, line.Transparency = if mine then C.Gold else C.White, if mine then 2.5 else 1, if mine then 0 else 0.8
	end

	local level = Upgrades.Level(player, chosen.Id)
	local price = Upgrades.Prices[level + 1]
	local function amount(at: number): string
		return Ui.Spaced(math.round(chosen.Base * (1 + Upgrades.Step * at))) .. chosen.Suffix
	end
	title.Text, about.Text, unit.Text = chosen.Title, chosen.Text, chosen.Unit
	levelText.Text = `Уровень {level} из {LEVELS}`
	paint(cardBars, level, price ~= nil)
	now.Text = amount(level)
	gain.Text = if price then "станет " .. amount(level + 1) else ""
	local enough = price ~= nil and have >= price
	buy.Text = if busy then "Покупаю..." elseif price then `Купить за {Ui.Spaced(price)}` else "Максимум"
	buy.BackgroundColor3, buy.TextColor3 = if enough then C.Gold else C.White, if enough then C.Ink else C.Soft
	buy.BackgroundTransparency = if enough then 0 else 0.85
	if message then
		note.Text, note.TextColor3 = message, messageColor
	elseif price and not enough then
		note.Text, note.TextColor3 = `Не хватает {Ui.Spaced(price - have)} монет`, C.Soft
	else
		note.Text = ""
	end
end

local ANSWER = {
	poor = "Не хватает монет",
	max = "Это уже последний уровень",
	wait = "Монеты ещё загружаются, попробуй через минуту",
	fail = "Не получилось сохранить. Попробуй ещё раз",
}
buy.Activated:Connect(function()
	local price = Upgrades.Prices[Upgrades.Level(player, chosen.Id) + 1]
	if busy or not price or coins() < price then
		return
	end
	busy, message = true, nil
	refresh()
	local ok, answer = pcall(function()
		return ShopBuy:InvokeServer(chosen.Id)
	end)
	busy = false
	if ok and answer == "ok" then
		message, messageColor = "Куплено, уже работает", C.Green
	else
		message, messageColor = ANSWER[if ok then answer else "fail"] or ANSWER.fail, C.Red
	end
	refresh()
end)

task.spawn(function()
	local stats = player:WaitForChild("leaderstats", 60)
	local value = stats and stats:WaitForChild("Монеты", 60) :: IntValue?
	if value then
		value.Changed:Connect(refresh)
		refresh()
	end
end)
for _, upgrade in Upgrades.List do
	player:GetAttributeChangedSignal("Up" .. upgrade.Id):Connect(refresh)
end
refresh()

-- ===== open and close =====
local function standingJet(): Model?
	local jet = parked:FindFirstChild("Jet_" .. player.UserId) :: Model?
	local body = jet and jet.PrimaryPart
	return if body and body.AssemblyLinearVelocity.Magnitude < STANDING then jet else nil
end

local opened = false
local shown: Model? = nil -- the own jet, nil = the one behind the start menu
local hidden: { ScreenGui } = {}

local function close()
	if not opened then
		return
	end
	opened = false
	gui.Enabled = false
	if shown then
		player:SetAttribute("MapOpen", nil)
	end
	-- a jet that is gone has already switched its screens off
	if not shown or shown.Parent then
		for _, other in hidden do
			other.Enabled = true
		end
	end
	table.clear(hidden)
end

local function open()
	if opened then
		return
	end
	shown = standingJet()
	opened, message = true, nil
	if shown then
		player:SetAttribute("MapOpen", true) -- the mouse and the weapons wait, as with the big map
	end
	for _, other in playerGui:GetChildren() do
		if other:IsA("ScreenGui") and other.Enabled and other ~= gui then
			other.Enabled = false
			table.insert(hidden, other)
		end
	end
	refresh()
	gui.Enabled = true
end
back.Activated:Connect(close)
Ui.Hooks.OpenShop = open

-- at the base: in the corner where the coins are in flight
local entryGui, entryRoot = Ui.Screen("ShopEntry", 5)
entryGui.Enabled = false
local entry = make("TextButton", { Name = "Shop", Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 10), Size = UDim2.fromOffset(116, 36) }, entryRoot)
Ui.Glass(entry)
Ui.PressLook(entry)
Ui.Icon(entry, "up", 18, C.Gold, { Position = UDim2.fromOffset(13, 9) })
Ui.Text(entry, { Text = "Магазин", TextSize = 13, Position = UDim2.fromOffset(38, 0), Size = UDim2.new(1, -40, 1, 0) })
entry.Activated:Connect(open)
while true do
	task.wait(0.25)
	if opened and shown and standingJet() ~= shown then
		close() -- rolled away, crashed or got a new jet
	end
	entryGui.Enabled = not opened and standingJet() ~= nil and not player:GetAttribute("MapOpen")
end
