--!strict
-- The shop: tabs, cards, the chosen thing on the right.
-- Opened from the start menu, or by a button while the jet stands at the base.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ui = require(Shared:WaitForChild("GlassUi"))
local Upgrades = require(Shared:WaitForChild("UpgradeConfig"))
local Catalog = require(Shared:WaitForChild("ShopCatalog"))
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

-- ===== the picture of a thing =====
local function show(image: ImageLabel, item: Catalog.Item)
	image.Image = item.Image
	image.ImageRectSize = if item.Cell then Vector2.new(512, 256) else Vector2.zero
	image.ImageRectOffset = if item.Cell then Vector2.new(item.Cell % 2 * 512, item.Cell // 2 * 256) else Vector2.zero
end
-- a frame is shown with the face of the player in it
local function picture(parent: Instance, props: { [string]: any }): (Frame, (Catalog.Item) -> ())
	local box = make("Frame", { Name = "Picture", BackgroundTransparency = 1 }, nil)
	for k, v in props do
		box[k] = v
	end
	box.Parent = parent
	local image = make("ImageLabel", { Name = "Image", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, Size = UDim2.fromScale(1, 1) }, box)
	local avatar: Frame? = nil
	return box, function(item)
		local framed = item.Slot == "Frame"
		if framed and not avatar then
			avatar = Ui.Avatar(box, player.UserId, 0, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1) }, true)
			make("UIAspectRatioConstraint", {}, avatar) -- a square that fits a wide and a tall card
		end
		if avatar then
			avatar.Visible = framed
		end
		image.Visible = not framed
		show(image, item)
	end
end

-- ===== the tabs =====
local PANEL, TOP = 246, 106
local tab = Catalog.Tabs[1]
local chosen = Upgrades.List[1] -- of the upgrades
local item: Catalog.Item = Catalog.Tabs[1].Items[1] -- of the other tabs
local message, messageColor = nil :: string?, C.Soft
local busy = false
local refresh: () -> ()
local tabRow = make("Frame", { Name = "Tabs", BackgroundTransparency = 1, Position = UDim2.fromOffset(22, 62), Size = UDim2.new(1, -44, 0, 34) }, root)
make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder }, tabRow)
local pages: { [string]: { button: TextButton, page: Frame } } = {}
local list = make("Frame", { Name = "Cards", BackgroundTransparency = 1, Position = UDim2.fromOffset(22, TOP), Size = UDim2.new(1, -(22 + 14 + PANEL + 22), 1, -(TOP + 16)) }, root)
for i, t in Catalog.Tabs do
	local b = make("TextButton", { Name = t.Id, LayoutOrder = i, Text = t.Title, Font = Ui.Font, TextSize = 14, TextColor3 = C.White, AutoButtonColor = false, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 34) }, tabRow)
	Ui.Glass(b)
	make("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14) }, b)
	pages[t.Id] = { button = b, page = make("Frame", { Name = t.Id, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Visible = false }, list) }
	b.Activated:Connect(function()
		if busy or tab == t then
			return
		end
		tab, message = t, nil
		item = t.Items[1] or item
		-- what is on the jet now is shown first
		for _, other in t.Items do
			if Catalog.Wears(player, other.Slot) == other then
				item = other
			end
		end
		refresh()
	end)
end

-- ===== the cards =====
local function cardButton(parent: Instance, name: string, index: number, count: number): TextButton
	local rows = math.ceil(count / 3)
	local column, row = (index - 1) % 3, (index - 1) // 3
	local b = make("TextButton", {
		Name = name, Text = "", AutoButtonColor = false, Position = UDim2.new(column / 3, column * 4, row / rows, row * 4), Size = UDim2.new(1 / 3, -8, 1 / rows, if rows > 1 then -4 else 0),
	}, parent)
	Ui.Glass(b, 14)
	Ui.PressLook(b)
	return b
end
local function cost(parent: Instance, up: number): (ImageLabel, TextLabel)
	local box = make("Frame", { Name = "Cost", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -up), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 18) }, parent)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 5), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, box)
	return Ui.Icon(box, "coin", 15, C.Gold, { LayoutOrder = 1 }), Ui.Text(box, { Name = "Price", TextSize = 13, LayoutOrder = 2, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 18) })
end
local function mark(b: TextButton, mine: boolean)
	local line = b:FindFirstChild("Line") :: UIStroke
	line.Color, line.Thickness, line.Transparency = if mine then C.Gold else C.White, if mine then 2.5 else 1, if mine then 0 else 0.8
end

local cards: { [string]: { button: TextButton, price: TextLabel, coin: ImageLabel } } = {}
for _, t in Catalog.Tabs do
	for i, thing in t.Items do
		local b = cardButton(pages[t.Id].page, thing.Id, i, #t.Items)
		local _, put = picture(b, { Position = UDim2.fromOffset(8, 7), Size = UDim2.new(1, -16, 1, -52) })
		put(thing)
		Ui.Text(b, { Name = "Word", Text = thing.Title, TextSize = 13, TextXAlignment = Enum.TextXAlignment.Center, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 0, 1, -25), Size = UDim2.new(1, 0, 0, 17) })
		local coin, price = cost(b, 6)
		cards[thing.Id] = { button = b, price = price, coin = coin }
		b.Activated:Connect(function()
			if not busy then
				item, message = thing, nil
				refresh()
			end
		end)
	end
end

local function upgradePicture(parent: Instance, id: string)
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
local rows: { [string]: { button: TextButton, bars: { Frame }, price: TextLabel, coin: ImageLabel } } = {}
for i, upgrade in Upgrades.List do
	local b = cardButton(pages.Up.page, upgrade.Id, i, #Upgrades.List)
	upgradePicture(b, upgrade.Id)
	Ui.Text(b, { Name = "Word", Text = upgrade.Title, TextSize = 15, TextXAlignment = Enum.TextXAlignment.Center, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 0, 1, -58), Size = UDim2.new(1, 0, 0, 20) })
	local coin, price = cost(b, 34)
	rows[upgrade.Id] = {
		button = b, bars = bars(b, { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 12, 1, -14), Size = UDim2.new(1, -24, 0, 6) }), coin = coin, price = price,
	}
	b.Activated:Connect(function()
		if not busy then
			chosen, message = upgrade, nil
			refresh()
		end
	end)
end

-- ===== the chosen one =====
local card = make("Frame", { Name = "Card", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, TOP), Size = UDim2.new(0, PANEL, 1, -(TOP + 16)) }, root)
Ui.Glass(card, 14)
local note = Ui.Text(card, { Name = "Note", TextSize = 12, TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Bottom, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -64), Size = UDim2.new(1, -32, 0, 30) })
local buy = make("TextButton", {
	Name = "Buy", Font = Ui.Font, TextSize = 17, TextColor3 = C.Ink, BackgroundColor3 = C.Gold, BorderSizePixel = 0, AutoButtonColor = false,
	AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 14, 1, -14), Size = UDim2.new(1, -28, 0, 44),
}, card)
Ui.Round(buy, 12)

local upSide = make("Frame", { Name = "Upgrade", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, card)
local title = Ui.Text(upSide, { Name = "Title", TextSize = 20, Position = UDim2.fromOffset(16, 12), Size = UDim2.new(1, -32, 0, 24) })
local about = Ui.Text(upSide, { Name = "About", TextSize = 12, Font = Enum.Font.GothamMedium, TextColor3 = C.Soft, Position = UDim2.fromOffset(16, 37), Size = UDim2.new(1, -32, 0, 16) })
local levelText = Ui.Text(upSide, { Name = "Level", TextSize = 13, Position = UDim2.fromOffset(16, 60), Size = UDim2.new(1, -32, 0, 16) })
local cardBars = bars(upSide, { Position = UDim2.fromOffset(14, 80), Size = UDim2.new(1, -28, 0, 8) })
local unit = Ui.Text(upSide, { Name = "Unit", TextSize = 12, TextColor3 = C.Soft, Position = UDim2.fromOffset(16, 98), Size = UDim2.new(1, -32, 0, 16) })
local now = Ui.Text(upSide, { Name = "Now", TextSize = 20, Position = UDim2.fromOffset(16, 114), Size = UDim2.new(1, -32, 0, 24) })
local gain = Ui.Text(upSide, { Name = "Gain", TextSize = 13, TextColor3 = C.Green, TextXAlignment = Enum.TextXAlignment.Right, Position = UDim2.fromOffset(16, 117), Size = UDim2.new(1, -32, 0, 20) })

local itemSide = make("Frame", { Name = "Item", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, card)
local _, putBig = picture(itemSide, { Position = UDim2.fromOffset(10, 6), Size = UDim2.new(1, -20, 1, -166) })
local itemTitle = Ui.Text(itemSide, { Name = "Title", TextSize = 18, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -132), Size = UDim2.new(1, -32, 0, 22) })
local itemText = Ui.Text(itemSide, { Name = "About", TextSize = 12, Font = Enum.Font.GothamMedium, TextColor3 = C.Soft, TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Top, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 16, 1, -98), Size = UDim2.new(1, -32, 0, 31) })

local function coins(): number
	local stats = player:FindFirstChild("leaderstats")
	local value = stats and stats:FindFirstChild("Монеты") :: IntValue?
	return if value then value.Value else 0
end
local function owns(id: string): boolean
	return Catalog.Owns(player, id)
end
local function worn(thing: Catalog.Item): boolean
	for _, id in thing.Parts or { thing.Id } do
		local other = Catalog.Items[id]
		if Catalog.Wears(player, other.Slot) ~= other then
			return false
		end
	end
	return true
end

-- the button: gold = it can be pressed now
local function button(text: string, on: boolean, quiet: boolean?)
	local gold = on and not quiet
	buy.Text = if busy then "Подожди..." else text
	buy.BackgroundColor3, buy.TextColor3 = if gold then C.Gold else C.White, if gold then C.Ink elseif on then C.White else C.Soft
	buy.BackgroundTransparency = if gold then 0 else 0.85
end
local function say(text: string)
	if message then
		note.Text, note.TextColor3 = message, messageColor
	else
		note.Text, note.TextColor3 = text, C.Soft
	end
end

local function refreshUpgrades(have: number)
	for _, upgrade in Upgrades.List do
		local row, level = rows[upgrade.Id], Upgrades.Level(player, upgrade.Id)
		local price = Upgrades.Prices[level + 1]
		paint(row.bars, level, false)
		row.coin.Visible = price ~= nil
		row.price.Text = if price then Ui.Spaced(price) else "Максимум"
		row.price.TextColor3 = if price then C.White else C.Green
		mark(row.button, upgrade == chosen)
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
	button(if price then `Купить за {Ui.Spaced(price)}` else "Максимум", price ~= nil and have >= price)
	say(if price and have < price then `Не хватает {Ui.Spaced(price - have)} монет` else "")
end

local function refreshItems(have: number)
	for _, thing in tab.Items do
		local row = cards[thing.Id]
		local missing, price = Catalog.Deal(thing, owns)
		local mine = #missing == 0
		row.coin.Visible = not mine
		row.price.Text = if not mine then Ui.Spaced(price) elseif worn(thing) then "Надето" else "Куплено"
		row.price.TextColor3 = if not mine then C.White elseif worn(thing) then C.Gold else C.Green
		mark(row.button, thing == item)
	end
	putBig(item)
	itemTitle.Text, itemText.Text = item.Title, item.Text
	local missing, price = Catalog.Deal(item, owns)
	if #missing == 0 then
		local on = worn(item)
		button(if on then "Снять" else "Надеть", true, on)
		say("")
	else
		button(`Купить за {Ui.Spaced(price)}`, have >= price)
		local full = 0
		for _, id in missing do
			full += Catalog.Items[id].Price
		end
		say(if have < price then `Не хватает {Ui.Spaced(price - have)} монет` elseif full > price then `По отдельности {Ui.Spaced(full)}, скидка 25 %` else "")
	end
end

function refresh()
	local have = coins()
	purseText.Text = Ui.Spaced(have)
	for id, page in pages do
		local on = id == tab.Id
		page.page.Visible = on
		page.button.BackgroundColor3, page.button.TextColor3 = if on then C.Gold else C.Glass, if on then C.Ink else C.White
		page.button.BackgroundTransparency = if on then 0 else Ui.GlassTransparency
	end
	local up = tab.Id == "Up"
	upSide.Visible, itemSide.Visible = up, not up
	if up then
		refreshUpgrades(have)
	else
		refreshItems(have)
	end
end

local ANSWER = {
	poor = "Не хватает монет",
	max = "Это уже куплено",
	wait = "Монеты ещё загружаются, попробуй через минуту",
	fail = "Не получилось сохранить. Попробуй ещё раз",
}
buy.Activated:Connect(function()
	if busy then
		return
	end
	local id, what, good = item.Id, "buy", "Куплено и надето"
	if tab.Id == "Up" then
		local price = Upgrades.Prices[Upgrades.Level(player, chosen.Id) + 1]
		if not price or coins() < price then
			return
		end
		id, good = chosen.Id, "Куплено, уже работает"
	else
		local missing, price = Catalog.Deal(item, owns)
		if #missing == 0 then
			what = if worn(item) then "off" else "wear"
			good = if what == "off" then "Снято" else "Надето"
		elseif coins() < price then
			return
		end
	end
	busy, message = true, nil
	refresh()
	local ok, answer = pcall(function()
		return ShopBuy:InvokeServer(id, what)
	end)
	busy = false
	if ok and answer == "ok" then
		message, messageColor = good, C.Green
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
local asked = false
player.AttributeChanged:Connect(function(name)
	local kind = string.match(name, "^Up") or string.match(name, "^Own_") or string.match(name, "^Wear")
	if kind and not asked then
		asked = true -- a bundle changes many at once
		task.defer(function()
			asked = false
			refresh()
		end)
	end
end)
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
