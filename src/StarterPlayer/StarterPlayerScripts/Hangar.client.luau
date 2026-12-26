--!strict
-- The shop as a night hangar. First view: one big jet, small cards of all planes below.
-- Second view ("Редактировать"): a tap on a part of the own jet shows what can be put on it.
-- Opened from the start menu, or by a button while the jet stands at the base.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ui = require(Shared:WaitForChild("GlassUi"))
local Upgrades = require(Shared:WaitForChild("UpgradeConfig"))
local Catalog = require(Shared:WaitForChild("ShopCatalog"))
local Room = require(Shared:WaitForChild("HangarRoom"))
local Planes = require(Shared:WaitForChild("PlaneConfig"))
local Facts = require(Shared:WaitForChild("PlaneFacts"))
local SwapJet = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("SwapJet") :: RemoteEvent
local ShopBuy = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("ShopBuy") :: RemoteFunction
local make = Ui.Make
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local parked = workspace:WaitForChild("ParkedJets")

local LEVELS = #Upgrades.Prices
local STANDING = 6 -- studs/s, slower = the jet stands
local FONT = Enum.Font.Oswald
local rgb = Color3.fromRGB
local ORANGE, INK, BLACK, WHITE, SAND = rgb(255, 157, 46), rgb(27, 18, 6), rgb(14, 14, 14), Color3.new(1, 1, 1), rgb(233, 228, 216)
local GREEN, RED, PRICE = rgb(165, 232, 143), rgb(255, 120, 104), rgb(255, 217, 138)

-- the jets of the shop. Soon = only its shape stands in the hangar, it cannot be bought yet
type Plane = { Model: string, Title: string, Text: string, Soon: boolean, Kind: Planes.Plane? }
local function real(id: string): Plane
	local kind = Planes.Planes[id]
	return { Model = kind.Model, Title = kind.Title, Text = kind.Text, Soon = false, Kind = kind }
end
-- A plane that is not ready yet: { Model = "Shape_F22", Title = "Скоро", Text = "Новый самолёт", Soon = true }.
-- The dark shapes are in ServerStorage.HangarShapes; put them back into ReplicatedStorage.Hangar first.
local PLANES: { Plane } = {
	real("F18"),
	real("F16"),
	real("A10"),
	real("F14"),
	real("SU57"),
}

local gui, root = Ui.Screen("Hangar", 30)
gui.Enabled = false
local scale = root:FindFirstChildOfClass("UIScale") :: UIScale

local function text(parent: Instance, props: { [string]: any }): TextLabel
	props.Font = props.Font or FONT
	return Ui.Text(parent, props)
end
local function box(o: any, transparency: number?)
	o.BackgroundColor3, o.BackgroundTransparency, o.BorderSizePixel = BLACK, transparency or 0.25, 0
	Ui.Round(o, 5)
end
local function shade(name: string, props: { [string]: any }, rotation: number, from: number, to: number, stop: number)
	local o = make("Frame", { Name = name, BackgroundColor3 = BLACK, BorderSizePixel = 0, ZIndex = 0 }, nil)
	for k, v in props do
		o[k] = v
	end
	make("UIGradient", { Rotation = rotation, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, from), NumberSequenceKeypoint.new(stop, to), NumberSequenceKeypoint.new(1, 1) }) }, o)
	o.Parent = root
	return o
end

-- the whole screen takes taps and drags: a tap = this part of the jet, a drag turns the jet
local pad = make("TextButton", { Name = "Pad", Text = "", AutoButtonColor = false, BackgroundTransparency = 1, Position = UDim2.fromOffset(-300, -300), Size = UDim2.new(1, 600, 1, 600), ZIndex = 0 }, root)
local leftShade = shade("LeftShade", { Position = UDim2.fromOffset(-300, -300), Size = UDim2.new(0, 640, 1, 600) }, 0, 0.3, 0.5, 0.6)
shade("LowShade", { AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, -300, 1, 60), Size = UDim2.new(1, 600, 0, 210) }, -90, 0.05, 0.25, 0.6)

local back = make("TextButton", { Name = "Back", Text = "", AutoButtonColor = false, Position = UDim2.fromOffset(184, 12), Size = UDim2.fromOffset(98, 40) }, root) -- right of the buttons of Roblox
box(back, 0.4)
Ui.PressLook(back)
Ui.Icon(back, "back", 20, WHITE, { Position = UDim2.fromOffset(9, 10) })
text(back, { Text = "Назад", TextSize = 19, Position = UDim2.fromOffset(38, 0), Size = UDim2.new(1, -40, 1, 0) })
local purse = make("Frame", { Name = "Coins", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 12), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 34) }, root)
box(purse, 0.4) -- the lamps of the hangar shine behind it
make("UIPadding", { PaddingLeft = UDim.new(0, 9), PaddingRight = UDim.new(0, 10) }, purse)
Ui.Icon(purse, "coin", 22, Ui.Color.Gold, { Position = UDim2.fromOffset(0, 6) })
local purseText = text(purse, { Text = "0", TextSize = 23, Position = UDim2.fromOffset(29, 0), Size = UDim2.fromOffset(0, 34), AutomaticSize = Enum.AutomaticSize.X })

local shopView = make("Frame", { Name = "ShopView", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, root)
local editView = make("Frame", { Name = "EditView", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Visible = false }, root)

local function bigButton(parent: Instance, name: string, width: number, height: number, size: number): TextButton
	local b = make("TextButton", { Name = name, Font = FONT, TextSize = size, AutoButtonColor = false, BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -18, 1, -14), Size = UDim2.fromOffset(width, height) }, parent)
	Ui.Round(b, 5)
	return b
end
-- orange = it can be pressed now
local function paintButton(b: TextButton, word: string, on: boolean, quiet: boolean?)
	local bright = on and not quiet
	b.Text = word
	b.BackgroundColor3, b.TextColor3 = if bright then ORANGE else WHITE, if bright then INK elseif on then WHITE else rgb(170, 168, 162)
	b.BackgroundTransparency = if bright then 0 else 0.84
end

-- ===== the jets in the room =====
local own: PVInstance? = nil -- dressed by JetCosmetics
local jets: { PVInstance } = {}
local selected = 1
local editing = false

local function setPlaces()
	for i, jet in jets do
		Room.Put(jet, if i == selected then Room.Front else Room.Below)
	end
end

-- ===== first view =====
local SHELF = 78 -- height of the cards below
local FACTS = 5 -- the first lines of PlaneFacts; the upgrades are seen on the second view
local planeName = text(shopView, { Name = "Plane", TextSize = 54, Position = UDim2.fromOffset(22, 58), Size = UDim2.fromOffset(260, 58) })
local planeText = text(shopView, { Name = "About", TextSize = 15, TextColor3 = SAND, TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Top, Position = UDim2.fromOffset(24, 118), Size = UDim2.fromOffset(150, 40) })
local facts = make("Frame", { Name = "Facts", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 24, 1, -(SHELF + 20)), Size = UDim2.fromOffset(240, FACTS * 18) }, shopView)
-- one characteristic: the word, a bar and the exact number; the bars run to the new plane
local factRows: { { word: TextLabel, bar: Frame, value: TextLabel } } = {}
local function showFacts(list: { Facts.Fact })
	for i = 1, FACTS do
		local fact, row = list[i], factRows[i]
		if not row then
			local y = (i - 1) * 18
			local back = make("Frame", { Name = "Back", BackgroundColor3 = WHITE, BackgroundTransparency = 0.78, BorderSizePixel = 0, Position = UDim2.fromOffset(88, y + 7), Size = UDim2.fromOffset(60, 5) }, facts)
			Ui.Round(back)
			row = {
				word = text(facts, { TextSize = 15, TextColor3 = SAND, Position = UDim2.fromOffset(0, y), Size = UDim2.fromOffset(84, 18) }),
				bar = make("Frame", { Name = "Bar", BackgroundColor3 = ORANGE, BorderSizePixel = 0, Size = UDim2.fromScale(0, 1) }, back),
				value = text(facts, { TextSize = 15, Position = UDim2.fromOffset(156, y), Size = UDim2.fromOffset(78, 18) }),
			}
			Ui.Round(row.bar)
			factRows[i] = row
		end
		row.word.Text = fact.Word
		row.value.Text = if fact.Value == 0 and fact.Suffix == "" then "Нет" else Ui.Spaced(fact.Value) .. fact.Suffix
		row.bar.Visible = fact.Value > 0
		TweenService:Create(row.bar, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { Size = UDim2.fromScale(math.clamp(fact.Value / fact.Full, 0, 1), 1) }):Play()
	end
end
local go = bigButton(shopView, "Go", 190, 46, 21)
go.Position = UDim2.new(1, -18, 1, -(SHELF + 20))
local offers = make("Frame", { Name = "Offers", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -218, 1, -(SHELF + 26)), Size = UDim2.fromOffset(142, 34) }, shopView)
Ui.Round(offers, 5)
Ui.Line(offers, SAND, 1.5, 0.45)
text(offers, { Text = "Предложения: скоро", TextSize = 14, TextColor3 = SAND, TextXAlignment = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1) })

local buying = false
local planeNote, planeNoteColor = nil :: string?, SAND
local purseOf: () -> number
-- what the big button does with a plane: "soon" | "buy" | "take" | "edit"
local function step(plane: Plane): (string, number)
	local kind = plane.Kind
	if not kind then
		return "soon", 0
	elseif kind.Item and not Catalog.Owns(player, kind.Item) then
		return "buy", Catalog.Items[kind.Item].Price
	end
	return if Planes.Of(player) == kind then "edit" else "take", 0
end
local function showPlane()
	local plane = PLANES[selected]
	local what, price = step(plane)
	planeName.Text = plane.Title
	planeText.Text, planeText.TextColor3 = planeNote or plane.Text, if planeNote then planeNoteColor else SAND
	facts.Visible = not plane.Soon
	if jets[selected] and not plane.Soon then
		showFacts(Facts.Of(jets[selected], player))
	end
	if buying then
		paintButton(go, "Подожди...", false)
	elseif what == "buy" then
		local rich = purseOf() >= price
		paintButton(go, `Купить за {Ui.Spaced(price)}`, rich)
		if not rich and not planeNote then
			planeText.Text = `Не хватает {Ui.Spaced(price - purseOf())} монет`
		end
	else
		paintButton(go, if what == "soon" then "Скоро" elseif what == "take" then "Выбрать" else "Редактировать", what ~= "soon")
	end
end
-- the cards of all planes, dragged left and right
local shelf = make("ScrollingFrame", {
	Name = "Shelf", BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 0, ScrollingDirection = Enum.ScrollingDirection.X, ElasticBehavior = Enum.ElasticBehavior.Always,
	AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 20, 1, -8), Size = UDim2.new(1, 40, 0, SHELF + 4), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.X,
}, shopView)
make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 7), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, shelf)
make("UIPadding", { PaddingLeft = UDim.new(0, 2), PaddingRight = UDim.new(0, 60) }, shelf)
local CARD = 104
type PlaneCard = { button: TextButton, edge: UIStroke, coin: ImageLabel, price: TextLabel }
local planeCards: { PlaneCard } = {}
-- the picture of a plane is a cell of its CardImage: the id of its thing, or "plane_f18" for the first plane
local function planePicture(kind: Planes.Plane): (string, Vector2)
	local cell = kind.Cards and kind.Cards[kind.Item or "plane_f18"]
	return if cell and kind.CardImage then kind.CardImage else "", Vector2.new((cell or 0) % 2 * 256, (cell or 0) // 2 * 128)
end
local function showCards()
	for i, plane in PLANES do
		local card = planeCards[i]
		local what, price = step(plane)
		card.coin.Visible = what == "buy"
		card.price.Text = if what == "buy" then Ui.Spaced(price) elseif what == "edit" then "Твой" elseif what == "take" then "Куплен" else "Скоро"
		card.price.TextColor3 = if what == "take" or what == "edit" then GREEN else PRICE
		card.edge.Enabled = i == selected
		card.button.BackgroundColor3 = if i == selected then rgb(48, 34, 18) else BLACK
	end
end
local swing = 0 -- the camera comes to the new plane from the side
local function choose(i: number)
	selected = (i - 1) % #PLANES + 1
	planeNote, swing = nil, 1
	setPlaces()
	showPlane()
	showCards()
	-- the chosen card and its neighbours are in sight
	local wide = shelf.AbsoluteSize.X / scale.Scale
	TweenService:Create(shelf, TweenInfo.new(0.3, Enum.EasingStyle.Quad), { CanvasPosition = Vector2.new(math.max(0, (selected - 0.5) * (CARD + 7) - wide / 2) * scale.Scale, 0) }):Play()
end
for i, plane in PLANES do
	local b = make("TextButton", { Name = plane.Model, Text = "", AutoButtonColor = false, LayoutOrder = i, Size = UDim2.fromOffset(CARD, SHELF) }, shelf)
	box(b, 0.12)
	local image, offset = "", Vector2.zero
	if plane.Kind then
		image, offset = planePicture(plane.Kind)
	end
	make("ImageLabel", { Name = "Picture", BackgroundTransparency = 1, Image = image, ImageRectSize = Vector2.new(256, 128), ImageRectOffset = offset, Position = UDim2.fromOffset(5, 3), Size = UDim2.fromOffset(94, 47) }, b)
	text(b, { Name = "Title", Text = plane.Title, TextSize = 15, Position = UDim2.fromOffset(7, 54), Size = UDim2.fromOffset(50, 20) })
	local price = text(b, { Name = "Price", TextSize = 14, TextXAlignment = Enum.TextXAlignment.Right, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -7, 0, 54), Size = UDim2.fromOffset(0, 20), AutomaticSize = Enum.AutomaticSize.X })
	local coin = Ui.Icon(price, "coin", 13, Ui.Color.Gold, { Position = UDim2.fromOffset(-16, 4) })
	planeCards[i] = { button = b, edge = Ui.Line(b, ORANGE, 2), coin = coin, price = price }
	b.Activated:Connect(function()
		if i ~= selected and not buying then
			choose(i)
		end
	end)
end

-- ===== second view: groups =====
type Group = { Id: string, Items: { Catalog.Item }, Ask: string }
local groups: { [string]: Group } = {}
local function group(id: string, ask: string, pick: (Catalog.Item) -> boolean)
	local list = {}
	for _, tab in Catalog.Tabs do
		for _, item in tab.Items do
			if pick(item) then
				table.insert(list, item)
			end
		end
	end
	groups[id] = { Id = id, Items = list, Ask = ask }
end
for id, ask in { Skin = "Выбери скин", Trail = "Выбери след", Emblem = "Выбери эмблему", Sticker = "Выбери наклейку", Set = "Выбери набор", Canopy = "Выбери стекло" } do
	group(id, ask, function(item)
		return item.Slot == id
	end)
end
group("Other", "Выбери награду", function(item)
	return item.Slot == "Frame" or item.Slot == "Victory"
end)
group("Up", "Выбери улучшение", function()
	return false
end)

local current = "Emblem"
local item: Catalog.Item? = nil
local upgrade: Upgrades.Upgrade? = nil
local message, messageColor = nil :: string?, WHITE
local busy = false
local refresh: () -> ()
local turn = 0 -- the finger turned the jet by this

local function owns(id: string): boolean
	return Catalog.Owns(player, id)
end
local function kindNow(): Planes.Plane
	return PLANES[selected].Kind or Planes.Planes[Planes.First]
end
-- a skin must be painted for this plane, a bundle needs a skin that fits
local function fits(thing: Catalog.Item): boolean
	if thing.Slot == "Skin" then
		return kindNow().Skins[thing.Id] ~= nil
	end
	for _, id in thing.Parts or {} do
		if not fits(Catalog.Items[id]) then
			return false
		end
	end
	return true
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
-- the jet shows the chosen thing before it is bought (JetCosmetics reads "Try" .. slot)
local TRY = { "Skin", "Trail", "Emblem", "Sticker", "Canopy" }
local function tryOn()
	if not own then
		return
	end
	local want: { [string]: string } = {}
	if item and editing then
		for _, id in item.Parts or { item.Id } do
			want[Catalog.Items[id].Slot] = id
		end
	end
	for _, slot in TRY do
		own:SetAttribute("Try" .. slot, want[slot])
	end
	own:SetAttribute("ShowTrail", if editing and (current == "Trail" or current == "Set") then true else nil)
end
local function openGroup(id: string)
	if busy then
		return
	end
	current, item, upgrade, message, turn = id, nil, nil, nil, 0
	for _, thing in groups[id].Items do
		if worn(thing) and fits(thing) then
			item = thing
		end
	end
	if id == "Up" then
		upgrade = Upgrades.List[1]
	end
	refresh()
end

-- ===== the parts of the jet =====
type Pin = { Slot: string, Title: string, At: Vector3, Off: Vector2, button: TextButton, value: TextLabel, dot: Frame, line: Frame }
local pins: { Pin } = {}
local pinLayer = make("Frame", { Name = "Pins", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, editView)
-- At: studs from the middle of the jet, the nose is -Z; Off: from this point to the label
for _, p in {
	{ "Sticker", "Нос", Vector3.new(-1.6, 0.3, -9), Vector2.new(-96, -46) },
	{ "Skin", "Корпус", Vector3.new(-2.5, 1.9, 0), Vector2.new(14, -100) },
	{ "Canopy", "Кабина", Vector3.new(0, 3, -7), Vector2.new(-28, -84) },
	{ "Emblem", "Хвост", Vector3.new(-5, 5.6, 12), Vector2.new(6, -52) },
	{ "Trail", "Сопла", Vector3.new(-1.2, 0.6, 18), Vector2.new(86, 34) },
} :: { any } do
	local slot, word, where, off = p[1], p[2], p[3], p[4]
	local line = make("Frame", { Name = slot .. "Line", BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 1 }, pinLayer)
	local dot = make("Frame", { Name = slot .. "Dot", BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), ZIndex = 2 }, pinLayer)
	Ui.Round(dot)
	Ui.Line(dot, BLACK, 1.5)
	local b = make("TextButton", { Name = slot, Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(104, 44), ZIndex = 3 }, pinLayer)
	box(b, 0.2)
	local title = text(b, { Name = "Word", Text = word, TextSize = 17, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(0, 3), Size = UDim2.new(1, 0, 0, 21), ZIndex = 3 })
	local value = text(b, { Name = "Value", Text = "", TextSize = 13, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(0, 23), Size = UDim2.new(1, 0, 0, 17), ZIndex = 3 })
	title:GetPropertyChangedSignal("TextColor3"):Connect(function()
		value.TextColor3 = title.TextColor3
	end)
	table.insert(pins, { Slot = slot, Title = word, At = where, Off = off, button = b, value = value, dot = dot, line = line })
	b.Activated:Connect(function()
		openGroup(slot)
	end)
end

local chips: { [string]: TextButton } = {}
for i, c in { { "Up", "Улучшения" }, { "Set", "Наборы" }, { "Other", "Награды" } } do
	local b = make("TextButton", { Name = c[1], Text = c[2], Font = FONT, TextSize = 17, AutoButtonColor = false, Position = UDim2.fromOffset(22, 20 + i * 42), Size = UDim2.fromOffset(104, 36) }, editView)
	box(b, 0.2)
	chips[c[1]] = b
	b.Activated:Connect(function()
		openGroup(c[1])
	end)
end

-- ===== the things below =====
local SIDE = 196 -- the button on the right
local CARD_W, CARD_H = 78, 92
local strips = make("Frame", { Name = "Strips", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 22, 1, -12), Size = UDim2.new(1, -(22 + 18 + SIDE + 10), 0, CARD_H + 4) }, editView)
local function strip(id: string): ScrollingFrame
	local s = make("ScrollingFrame", {
		Name = id, BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 0, ScrollingDirection = Enum.ScrollingDirection.X, Size = UDim2.fromScale(1, 1),
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.X, Visible = false,
	}, strips)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 5), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, s)
	make("UIPadding", { PaddingLeft = UDim.new(0, 2), PaddingRight = UDim.new(0, 2) }, s)
	return s
end
local function cardButton(parent: Instance, name: string, order: number, width: number): TextButton
	local b = make("TextButton", { Name = name, LayoutOrder = order, Text = "", AutoButtonColor = false, BackgroundColor3 = WHITE, BorderSizePixel = 0, Size = UDim2.fromOffset(width, CARD_H) }, parent)
	Ui.Round(b, 5)
	Ui.Line(b, ORANGE, 2)
	return b
end
local function mark(b: TextButton, on: boolean)
	(b:FindFirstChild("Line") :: UIStroke).Enabled = on
	b.BackgroundTransparency = if on then 0.76 else 0.89
end
local function show(image: ImageLabel, thing: Catalog.Item)
	local kind = kindNow()
	local cell = kind.Cards and kind.Cards[thing.Id]
	if cell and kind.CardImage then
		image.Image = kind.CardImage
		image.ImageRectSize, image.ImageRectOffset = Vector2.new(256, 128), Vector2.new(cell % 2 * 256, cell // 2 * 128)
		return
	end
	image.Image = thing.Image
	image.ImageRectSize = if thing.Cell then Vector2.new(512, 256) else Vector2.zero
	image.ImageRectOffset = if thing.Cell then Vector2.new(thing.Cell % 2 * 512, thing.Cell // 2 * 256) else Vector2.zero
end
local function priceLine(parent: Instance, up: number): (ImageLabel, TextLabel)
	local line = make("Frame", { Name = "Cost", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -up), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 16) }, parent)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 4), VerticalAlignment = Enum.VerticalAlignment.Center, SortOrder = Enum.SortOrder.LayoutOrder }, line)
	return Ui.Icon(line, "coin", 13, Ui.Color.Gold, { LayoutOrder = 1 }), text(line, { Name = "Price", TextSize = 14, LayoutOrder = 2, AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 16) })
end

local stripOf: { [string]: ScrollingFrame } = {}
local cards: { [string]: { button: TextButton, coin: ImageLabel, price: TextLabel } } = {}
for id, g in groups do
	stripOf[id] = strip(id)
	for i, thing in g.Items do
		local b = cardButton(stripOf[id], thing.Id, i, CARD_W)
		if thing.Slot == "Frame" then
			Ui.Avatar(b, player.UserId, 52, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 2) }, true)
		else
			show(make("ImageLabel", { Name = "Image", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromOffset(4, 3), Size = UDim2.new(1, -8, 0, 50) }, b), thing)
		end
		text(b, { Name = "Word", Text = thing.Short or thing.Title, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Center, Position = UDim2.fromOffset(0, 53), Size = UDim2.new(1, 0, 0, 18) })
		local coin, price = priceLine(b, 5)
		cards[thing.Id] = { button = b, coin = coin, price = price }
		b.Activated:Connect(function()
			if not busy then
				item, message = thing, nil
				refresh()
			end
		end)
	end
end

local rows: { [string]: { button: TextButton, bars: { Frame }, coin: ImageLabel, price: TextLabel } } = {}
for i, u in Upgrades.List do
	local b = cardButton(stripOf.Up, u.Id, i, 164)
	text(b, { Name = "Word", Text = u.Title, TextSize = 18, Position = UDim2.fromOffset(12, 6), Size = UDim2.new(1, -20, 0, 22) })
	text(b, { Name = "About", Text = u.Text, TextSize = 12, TextColor3 = SAND, Position = UDim2.fromOffset(12, 28), Size = UDim2.new(1, -16, 0, 16) })
	local bars = {}
	for level = 1, LEVELS do
		bars[level] = make("Frame", { BorderSizePixel = 0, Position = UDim2.fromOffset(12 + (level - 1) * 28, 51), Size = UDim2.fromOffset(25, 7) }, b)
	end
	local coin, price = priceLine(b, 7)
	rows[u.Id] = { button = b, bars = bars, coin = coin, price = price }
	b.Activated:Connect(function()
		if not busy then
			upgrade, message = u, nil
			refresh()
		end
	end)
end

local buy = bigButton(editView, "Buy", SIDE, 46, 21)
local note = text(editView, { Name = "Note", TextSize = 14, TextWrapped = true, TextXAlignment = Enum.TextXAlignment.Right, TextYAlignment = Enum.TextYAlignment.Bottom, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -18, 1, -64), Size = UDim2.fromOffset(SIDE, 34) })
local title = text(editView, { Name = "Title", TextSize = 20, TextXAlignment = Enum.TextXAlignment.Right, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(1, -18, 1, -98), Size = UDim2.fromOffset(SIDE + 60, 26), TextStrokeTransparency = 0.7 })

local function coins(): number
	local stats = player:FindFirstChild("leaderstats")
	local value = stats and stats:FindFirstChild("Монеты") :: IntValue?
	return if value then value.Value else 0
end
purseOf = coins
local function say(words: string)
	note.Text, note.TextColor3 = message or words, if message then messageColor else SAND
end
local function press(word: string, on: boolean, quiet: boolean?)
	paintButton(buy, if busy then "Подожди..." else word, on, quiet)
end

function refresh()
	local have = coins()
	purseText.Text = Ui.Spaced(have)
	if not editing then
		showPlane()
		showCards()
	end
	for id, s in stripOf do
		s.Visible = id == current
	end
	for id, chip in chips do
		chip.BackgroundColor3, chip.TextColor3 = if id == current then ORANGE else BLACK, if id == current then INK else WHITE
		chip.BackgroundTransparency = if id == current then 0 else 0.2
	end
	for _, pin in pins do
		local on, wears = pin.Slot == current, Catalog.Wears(player, pin.Slot)
		pin.value.Text = if wears and fits(wears) then wears.Short or wears.Title else "Обычный вид";
		(pin.button:FindFirstChild("Word") :: TextLabel).TextColor3 = if on then INK else WHITE
		pin.button.BackgroundColor3, pin.button.BackgroundTransparency = if on then ORANGE else BLACK, if on then 0 else 0.2
		pin.line.BackgroundColor3, pin.dot.BackgroundColor3 = if on then ORANGE else WHITE, if on then ORANGE else WHITE
		local size = if on then 14 else 10
		pin.dot.Size = UDim2.fromOffset(size, size)
	end
	for _, thing in groups[current].Items do
		local card = cards[thing.Id]
		card.button.Visible = fits(thing)
		local missing, price = Catalog.Deal(thing, owns)
		local mine, on = #missing == 0, worn(thing)
		card.coin.Visible = not mine
		card.price.Text = if not mine then Ui.Spaced(price) elseif on then "Надето" else "Куплено"
		card.price.TextColor3 = if mine then GREEN else PRICE
		mark(card.button, thing == item)
	end
	for _, u in Upgrades.List do
		local row, level = rows[u.Id], Upgrades.Level(player, u.Id)
		local price = Upgrades.Prices[level + 1]
		for i, bar in row.bars do
			bar.BackgroundColor3, bar.BackgroundTransparency = if i <= level then ORANGE else WHITE, if i <= level then 0 else 0.75
		end
		row.coin.Visible = price ~= nil
		row.price.Text, row.price.TextColor3 = if price then Ui.Spaced(price) else "Максимум", if price then PRICE else GREEN
		mark(row.button, u == upgrade)
	end

	if current == "Up" and upgrade then
		local level = Upgrades.Level(player, upgrade.Id)
		local price = Upgrades.Prices[level + 1]
		local function amount(at: number): string
			return Ui.Spaced(math.round((upgrade :: Upgrades.Upgrade).Base * (1 + Upgrades.Step * at))) .. (upgrade :: Upgrades.Upgrade).Suffix
		end
		title.Text = upgrade.Title
		press(if price then `Купить за {Ui.Spaced(price)}` else "Максимум", price ~= nil and have >= price)
		say(if not price then `{upgrade.Unit}: {amount(level)}` elseif have < price then `Не хватает {Ui.Spaced(price - have)} монет` else `{upgrade.Unit}: {amount(level)}, станет {amount(level + 1)}`)
	elseif item then
		local missing, price = Catalog.Deal(item, owns)
		local about = if item.Slot == "Emblem" then kindNow().EmblemText or item.Text else item.Text
		title.Text = item.Title
		if #missing == 0 then
			local on = worn(item)
			press(if on then "Снять" else "Надеть", true, on)
			say(about)
		else
			press(`Купить за {Ui.Spaced(price)}`, have >= price)
			say(if have < price then `Не хватает {Ui.Spaced(price - have)} монет` else about)
		end
	else
		title.Text = ""
		local any = current == "Up"
		for _, thing in groups[current].Items do
			any = any or fits(thing)
		end
		say(if any then groups[current].Ask else "Для этого самолёта пока нет, появится позже")
	end
	buy.Visible = item ~= nil or upgrade ~= nil
	tryOn()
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
	local id, what, good
	if upgrade then
		local price = Upgrades.Prices[Upgrades.Level(player, upgrade.Id) + 1]
		if not price or coins() < price then
			return
		end
		id, what, good = upgrade.Id, "buy", "Куплено, уже работает"
	elseif item then
		local missing, price = Catalog.Deal(item, owns)
		id, what, good = item.Id, "buy", "Куплено и надето"
		if #missing == 0 then
			what = if worn(item) then "off" else "wear"
			good = if what == "off" then "Снято" else "Надето"
		elseif coins() < price then
			return
		end
	else
		return
	end
	busy, message = true, nil
	refresh()
	local ok, answer = pcall(function()
		return ShopBuy:InvokeServer(id, what)
	end)
	busy = false
	if ok and answer == "ok" then
		message, messageColor = good, GREEN
		if what == "off" then
			item = nil
		end
	else
		message, messageColor = ANSWER[if ok then answer else "fail"] or ANSWER.fail, RED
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

-- ===== the camera =====
-- turn (degrees, 0 = from the entrance), up, distance, along = the middle of the view, studs to the nose
type View = { turn: number, up: number, far: number, along: number, high: number, fov: number }
local SHOP: View = { turn = -8, up = 6, far = 28, along = 2, high = 1.7, fov = 32 }
-- far is for the F/A-18 on a phone. A bigger plane or a narrower screen moves the camera back
local function fit(): number
	local jet = jets[selected]
	local size = if not jet then Vector3.zero elseif jet:IsA("Model") then jet:GetExtentsSize() else (jet :: MeshPart).Size
	local view = (workspace.CurrentCamera :: Camera).ViewportSize
	return math.clamp((size.X + size.Z) / 54, 0.85, 1.35) * math.clamp(2.17 * view.Y / view.X, 0.92, 1.5)
end
local VIEWS: { [string]: View } = {
	Skin = { turn = 6, up = 10, far = 64, along = 0, high = 2.2, fov = 27 },
	Sticker = { turn = -2, up = 8, far = 55, along = 3, high = 2.2, fov = 27 },
	Canopy = { turn = 0, up = 15, far = 55, along = 3, high = 2.6, fov = 27 },
	Emblem = { turn = 22, up = 9, far = 58, along = -3, high = 3, fov = 27 },
	Trail = { turn = 58, up = 11, far = 84, along = -11, high = 2, fov = 27 },
	Set = { turn = 44, up = 11, far = 84, along = -8, high = 2, fov = 27 },
}
local eye = table.clone(SHOP)
local function moveCamera(dt: number, jump: boolean?)
	local want = if editing then VIEWS[current] or VIEWS.Skin else SHOP
	local k = if jump then 1 else 1 - math.exp(-dt * 5)
	local wider = if editing then 1 else fit()
	if swing > 0 then
		eye.turn, swing = eye.turn + 16, 0
	end
	for name, value in want :: any do
		local goal = if name == "turn" then value + turn elseif name == "far" then value * wider else value;
		(eye :: any)[name] += (goal - (eye :: any)[name]) * k
	end
	local camera = workspace.CurrentCamera :: Camera
	local middle = Room.World(Room.Front) * CFrame.new(0, 0, -eye.along)
	local target = middle.Position + Vector3.new(0, eye.high, 0)
	local a, b = math.rad(eye.turn), math.rad(eye.up)
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = eye.fov
	camera.CFrame = CFrame.lookAt(target + Vector3.new(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)) * eye.far, target)
end
-- a place in the world -> a place in root
local function onRoot(at: Vector3): Vector2
	local p = (workspace.CurrentCamera :: Camera):WorldToScreenPoint(at)
	return (Vector2.new(p.X, p.Y) - root.AbsolutePosition) / scale.Scale
end
local function movePins()
	local jet = Room.World(Room.Front) * CFrame.new(0, (own :: PVInstance):GetAttribute("Stand") :: number, 0)
	local wide, high = root.AbsoluteSize.X / scale.Scale, root.AbsoluteSize.Y / scale.Scale
	local put = {}
	for _, pin in pins do
		table.insert(put, { pin = pin, p = onRoot(jet * (if kindNow().Pins then (kindNow().Pins :: { [string]: Vector3 })[pin.Slot] else pin.At)), q = Vector2.zero })
	end
	table.sort(put, function(a, b)
		return a.p.X < b.p.X
	end)
	for i, one in put do
		local pin, p = one.pin, one.p
		local q = p + pin.Off
		q = Vector2.new(math.clamp(q.X, 188, wide - 62), math.clamp(q.Y, if q.X < 350 then 78 else 30, high - 160))
		for j = 1, i - 1 do -- the names do not lie on each other
			local other = put[j].q
			if math.abs(q.X - other.X) < 110 and math.abs(q.Y - other.Y) < 48 then
				q = Vector2.new(math.min(other.X + 110, wide - 62), q.Y)
			end
		end
		one.q = q
		local way = q - p
		pin.dot.Position = UDim2.fromOffset(p.X, p.Y)
		pin.button.Position = UDim2.fromOffset(q.X, q.Y)
		pin.line.Position = UDim2.fromOffset((p.X + q.X) / 2, (p.Y + q.Y) / 2)
		pin.line.Size = UDim2.fromOffset(way.Magnitude, if pin.Slot == current then 2.5 else 1.5)
		pin.line.Rotation = math.deg(math.atan2(way.Y, way.X))
	end
end
-- ===== taps and drags =====
local TAP = 12 -- pixels
local finger: InputObject? = nil
local from, last = Vector2.zero, Vector2.zero
local function nearest(p: Vector2)
	local best, bestFar = nil :: number?, 90
	for i, pin in pins do
		local far = (Vector2.new(pin.dot.Position.X.Offset, pin.dot.Position.Y.Offset) - p).Magnitude
		if far < bestFar then
			best, bestFar = i, far
		end
	end
	if best then
		openGroup(pins[best].Slot)
	end
end
pad.InputBegan:Connect(function(input)
	if not finger and (input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1) then
		finger = input
		from = Vector2.new(input.Position.X, input.Position.Y)
		last = from
	end
end)
UserInputService.InputChanged:Connect(function(input)
	if not finger or not (input == finger or (finger.UserInputType == Enum.UserInputType.MouseButton1 and input.UserInputType == Enum.UserInputType.MouseMovement)) then
		return
	end
	local at = Vector2.new(input.Position.X, input.Position.Y)
	if (at - from).Magnitude > TAP then
		turn = math.clamp(turn - (at.X - last.X) * 0.35, -100, 100)
	end
	last = at
end)
UserInputService.InputEnded:Connect(function(input)
	if finger and input == finger then
		finger = nil
		local at = Vector2.new(input.Position.X, input.Position.Y)
		if gui.Enabled and editing and (at - from).Magnitude <= TAP then
			nearest((at - root.AbsolutePosition) / scale.Scale)
		end
	end
end)

-- ===== open and close =====
local function standingJet(): Model?
	local jet = parked:FindFirstChild("Jet_" .. player.UserId) :: Model?
	local body = jet and jet.PrimaryPart
	return if body and body.AssemblyLinearVelocity.Magnitude < STANDING then jet else nil
end

local function edit(on: boolean)
	editing = on
	turn, item, upgrade, message = 0, nil, nil, nil
	shopView.Visible, editView.Visible = not on, on
	leftShade.Visible = not on
	if on then
		if own ~= jets[selected] then
			own = jets[selected]
		end
		for _, g in groups do -- pictures of this plane
			for _, thing in g.Items do
				local image = cards[thing.Id].button:FindFirstChild("Image")
				if image and image:IsA("ImageLabel") and (thing.Slot == "Skin" or thing.Slot == "Canopy") then
					show(image, thing)
				end
			end
		end
	end
	for i, jet in jets do -- alone while it is edited
		(jet :: Instance).Parent = if on and i ~= selected then nil else workspace:FindFirstChild("HangarRoom")
	end
	if on then
		openGroup("Skin")
	else
		refresh()
	end
end
go.Activated:Connect(function()
	local plane = PLANES[selected]
	local what, price = step(plane)
	if buying or busy or what == "soon" or (what == "buy" and coins() < price) then
		return
	elseif what == "edit" then
		edit(true)
		return
	end
	local kind = plane.Kind :: Planes.Plane
	local id, ask = kind.Item, if what == "buy" then "buy" else "wear"
	if not id then -- the first plane is flown when no other is chosen
		id, ask = Planes.Of(player).Item, "off"
	end
	buying, busy, planeNote = true, true, nil
	showPlane()
	local ok, answer = pcall(function()
		return ShopBuy:InvokeServer(id, ask)
	end)
	buying, busy = false, false
	if PLANES[selected] == plane then
		if ok and answer == "ok" then
			planeNote, planeNoteColor = if what == "buy" then "Куплен! Теперь ты летаешь на нём" else "Теперь ты летаешь на нём", GREEN
		else
			planeNote, planeNoteColor = ANSWER[if ok then answer else "fail"] or ANSWER.fail, RED
		end
	end
	refresh()
end)

local opened = false
local shown: Model? = nil -- the own jet, nil = the one behind the start menu
local hidden: { ScreenGui } = {}

local function close()
	if not opened then
		return
	end
	opened, finger = false, nil
	gui.Enabled = false
	edit(false)
	RunService:UnbindFromRenderStep("Hangar")
	Room.Close();
	(workspace.CurrentCamera :: Camera).FieldOfView = 70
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
	-- another plane was chosen: the server puts it in place of the standing jet
	if shown and shown.Parent and Planes.Kind(shown) ~= Planes.Of(player) then
		SwapJet:FireServer()
	end
end

local function open()
	if opened then
		return
	end
	shown = standingJet()
	opened = true
	if shown then
		player:SetAttribute("MapOpen", true) -- the mouse and the weapons wait, as with the big map
	end
	for _, other in playerGui:GetChildren() do
		if other:IsA("ScreenGui") and other.Enabled and other ~= gui then
			other.Enabled = false
			table.insert(hidden, other)
		end
	end
	Room.Open()
	if not own then
		for i, plane in PLANES do
			jets[i] = Room.Jet(plane.Model)
		end
		own = jets[1]
	end
	selected = 1
	for i, plane in PLANES do -- first the plane that is flown now
		if plane.Kind == Planes.Of(player) then
			selected = i
		end
	end
	choose(selected)
	edit(false)
	gui.Enabled = true
	moveCamera(0, true)
	RunService:BindToRenderStep("Hangar", Enum.RenderPriority.Camera.Value + 20, function(dt)
		moveCamera(dt)
		if editing then
			movePins()
		end
	end)
end
back.Activated:Connect(function()
	if busy then
		return
	elseif editing then
		edit(false)
	else
		close()
	end
end)
Ui.Hooks.OpenShop = open
refresh()

-- at the base: in the corner where the coins are in flight
local entryGui, entryRoot = Ui.Screen("ShopEntry", 5)
entryGui.Enabled = false
local entry = make("TextButton", { Name = "Shop", Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 10), Size = UDim2.fromOffset(116, 36) }, entryRoot)
Ui.Glass(entry)
Ui.PressLook(entry)
Ui.Icon(entry, "plane", 18, Ui.Color.Gold, { Position = UDim2.fromOffset(13, 9) })
Ui.Text(entry, { Text = "Магазин", TextSize = 13, Position = UDim2.fromOffset(38, 0), Size = UDim2.new(1, -40, 1, 0) })
entry.Activated:Connect(open)
while true do
	task.wait(0.25)
	if opened and shown and standingJet() ~= shown then
		close() -- rolled away, crashed or got a new jet
	end
	entryGui.Enabled = not opened and standingJet() ~= nil and not player:GetAttribute("MapOpen")
end
