--!strict
-- Map of objectives. In flight: a round photo map that turns with the jet, with gold dots and an
-- arrow to the chosen base. A tap (key K) opens the big map: every building that can be destroyed
-- has its own mark. The players' red dots and the arrow to a far player are drawn by CombatClient.
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Map = require(Shared:WaitForChild("MapConfig"))
local Combat = require(Shared:WaitForChild("CombatConfig"))
local Ui = require(Shared:WaitForChild("GlassUi"))
local Upgrades = require(Shared:WaitForChild("UpgradeConfig"))
local RadarData = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("RadarData") :: UnreliableRemoteEvent

local player = Players.LocalPlayer
local function radarRange(): number -- grows with the upgrade from the shop
	return Combat.RadarRange * Upgrades.Factor(player, "Radar")
end
local playerGui = player:WaitForChild("PlayerGui")
local jets = workspace:WaitForChild("Jets")

local GOLD, GREY = Color3.fromRGB(255, 208, 70), Color3.fromRGB(150, 158, 166)
local WHITE, RED, SAFE = Color3.new(1, 1, 1), Color3.fromRGB(255, 70, 60), Color3.fromRGB(150, 195, 230)
local PIN, PANEL = Color3.fromRGB(20, 34, 49), Ui.Color.Glass
local KEY = Enum.KeyCode.K
local CLOSE_ZOOM = 0.2 -- pixels per stud (before UI scale) from which every building has its mark
local MAX_ZOOM = 1.5

-- ===== objectives =====
type Target = { name: string, title: string, icon: string, coins: number, pos: Vector3, base: Base }
type Base = { id: string, title: string, icon: string, center: Vector3, coins: number, parts: { Target }, paid: number, group: any }
local bases: { Base } = {}
local targets: { Target } = {}
do
	local byId: { [string]: Base } = {}
	for _, g in Map.Groups do
		local r = g.Rect
		local base: Base = { id = g.Id, title = g.Title, icon = g.Icon, center = Vector3.new((r[1] + r[3]) / 2, 0, (r[2] + r[4]) / 2), coins = 0, parts = {}, paid = 0, group = g }
		byId[g.Id] = base
		table.insert(bases, base)
	end
	for _, t in Map.Targets :: { any } do
		local pos = Vector3.new(t[6], t[7], t[8])
		local base = byId[t[1]]
		if not base then -- a post far from the bases
			base = { id = t[2], title = t[3], icon = t[4], center = pos, coins = 0, parts = {}, paid = 0, group = nil }
			table.insert(bases, base)
		end
		local target: Target = { name = t[2], title = t[3], icon = t[4], coins = t[5], pos = pos, base = base }
		table.insert(targets, target)
		table.insert(base.parts, target)
		base.coins += target.coins
		base.paid += if target.coins > 0 then 1 else 0
		base.center = Vector3.new(base.center.X, math.max(base.center.Y, pos.Y), base.center.Z)
	end
end

local state: Instance? = nil
task.spawn(function()
	state = ReplicatedStorage:WaitForChild("TargetState", 60)
end)

-- nil = stands, a number = seconds until it is built again
local function goneFor(t: Target): number?
	local at = state and state:GetAttribute(t.name)
	return if typeof(at) == "number" then math.max(0, at - workspace:GetServerTimeNow()) else nil
end

local function baseState(base: Base): (number, number, number?)
	local whole, coins, back = 0, 0, nil :: number?
	for _, t in base.parts do
		if t.coins > 0 then
			local left = goneFor(t)
			if left then
				back = math.min(back or math.huge, left)
			else
				whole += 1
				coins += t.coins
			end
		end
	end
	return whole, coins, back
end

local function clock(seconds: number): string
	local s = math.ceil(seconds)
	return string.format("%d:%02d", s // 60, s % 60)
end
local function spaced(n: number): string -- 2650 -> 2 650
	local s = tostring(math.floor(n))
	return if #s > 3 then `{string.sub(s, 1, -4)} {string.sub(s, -3)}` else s
end

local chosen: Base? = nil -- the base the pilot flies to

-- ===== small helpers for the interface =====
local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end
local function round(o: Instance, radius: UDim?)
	make("UICorner", { CornerRadius = radius or UDim.new(0.5, 0) }, o)
end
local function image(id: number): string
	return "rbxassetid://" .. id
end
local CENTER = Vector2.new(0.5, 0.5)
local CELL = Vector2.new(Map.IconCell, Map.IconCell)
local function icon(name: string, size: UDim2, color: Color3, parent: Instance?): ImageLabel
	return make("ImageLabel", {
		Name = name, BackgroundTransparency = 1, Image = image(Map.Icons), ImageRectOffset = Map.Icon(name), ImageRectSize = CELL,
		ImageColor3 = color, Size = size, AnchorPoint = CENTER, Position = UDim2.fromScale(0.5, 0.5),
	}, parent)
end
local function text(parent: Instance, props: { [string]: any }): TextLabel
	local l = make("TextLabel", { BackgroundTransparency = 1, Font = Enum.Font.GothamBold, TextColor3 = WHITE, TextSize = 14 }, nil)
	for k, v in props do
		(l :: any)[k] = v
	end
	l.Parent = parent
	return l
end
local function isTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

-- ===== own jet and other players =====
local function jetBody(userId: number): BasePart?
	local jet = jets:FindFirstChild("Jet_" .. userId)
	return if jet and jet:IsA("Model") then jet.PrimaryPart else nil
end
local function flatLook(cf: CFrame): Vector3
	local look = Vector3.new(cf.LookVector.X, 0, cf.LookVector.Z)
	if look.Magnitude < 0.05 then
		look = Vector3.new(cf.UpVector.X, 0, cf.UpVector.Z) * -math.sign(cf.LookVector.Y)
	end
	return if look.Magnitude > 0 then look.Unit else Vector3.new(0, 0, -1)
end
local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end

type Far = { pos: Vector3, safe: boolean }
local farPlayers: { [number]: Far } = {}
local farAt = 0
RadarData.OnClientEvent:Connect(function(data)
	if typeof(data) ~= "buffer" then
		return
	end
	table.clear(farPlayers)
	farAt = os.clock()
	for at = 0, buffer.len(data) - 15, 15 do
		farPlayers[buffer.readf64(data, at)] = {
			pos = Vector3.new(buffer.readi16(data, at + 8), buffer.readi16(data, at + 10), buffer.readi16(data, at + 12)),
			safe = buffer.readu8(data, at + 14) == 1,
		}
	end
end)

-- the same rule as on the radar: only the players who are near
local function nearPlayers(me: Vector3): { Far }
	local found: { [number]: Far } = {}
	if os.clock() - farAt < 2 then
		for id, far in farPlayers do
			found[id] = far
		end
	end
	for _, jet in jets:GetChildren() do
		local id = tonumber(string.sub(jet.Name, 5))
		local body = jet:IsA("Model") and jet.PrimaryPart
		if id and body then
			local safe = jet:GetAttribute("SafeUntil")
			found[id] = { pos = body.Position, safe = typeof(safe) == "number" and safe > workspace:GetServerTimeNow() }
			if ((jet:GetAttribute("Health") or 100) :: number) <= 0 then
				found[id] = nil
			end
		end
	end
	found[player.UserId] = nil
	local list = {}
	for _, far in found do
		if (far.pos - me).Magnitude <= radarRange() then
			table.insert(list, far)
		end
	end
	return list
end

-- ===== the round map in flight =====
local radar = playerGui:WaitForChild("CombatHUD"):WaitForChild("Radar") :: Frame
local REACH = 0.47 / radarRange() -- the scale CombatClient uses for the players
local photo = make("ImageLabel", {
	Name = "Photo", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Map.Sea, Image = image(Map.Round.Image), ZIndex = 0,
	ImageRectSize = Vector2.one * (1 / REACH / Map.Round.StudsPerPixel),
}, radar)
round(photo)
player:GetAttributeChangedSignal("UpRadar"):Connect(function() -- bought in the shop: the map shows more
	REACH = 0.47 / radarRange()
	photo.ImageRectSize = Vector2.one * (1 / REACH / Map.Round.StudsPerPixel)
end)
local dots: { [Base]: Frame } = {}
for _, base in bases do
	local dot = make("Frame", { Name = base.id, AnchorPoint = CENTER, BackgroundColor3 = GOLD, BorderSizePixel = 0, Visible = false, Size = UDim2.fromOffset(6, 6) }, radar)
	round(dot)
	make("UIStroke", { Color = PIN, Thickness = 1, Transparency = 0.3 }, dot)
	dots[base] = dot
end
icon("me", UDim2.fromScale(0.21, 0.21), WHITE, radar).ZIndex = 3
local rim = icon("arrow", UDim2.fromScale(0.2, 0.2), GOLD, radar)
rim.Visible, rim.ZIndex = false, 3
local aimText = text(radar, {
	Name = "Aim", Position = UDim2.new(1, 8, 0.5, 0), Size = UDim2.fromOffset(150, 36), TextXAlignment = Enum.TextXAlignment.Left,
	TextYAlignment = Enum.TextYAlignment.Top, TextStrokeTransparency = 0.4, TextColor3 = GOLD, TextSize = 14, Visible = false,
})
local openButton = make("TextButton", { Name = "Open", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "", ZIndex = 6 }, radar)
local hint = text(openButton, {
	Name = "Hint", AnchorPoint = CENTER, Position = UDim2.fromScale(0.5, 1), Size = UDim2.fromOffset(58, 17), BackgroundTransparency = 0.15, BackgroundColor3 = PANEL, TextSize = 11, ZIndex = 6,
})
round(hint)

local dotsAt = 0
local function drawRound(body: BasePart, dt: number)
	local me, look = body.Position, flatLook(body.CFrame)
	local right = Vector3.new(-look.Z, 0, look.X)
	local r = Map.Round
	photo.ImageRectOffset = Vector2.new((me.X - r.X0) / r.StudsPerPixel, (me.Z - r.Z0) / r.StudsPerPixel) - photo.ImageRectSize / 2
	photo.Rotation = -math.deg(math.atan2(look.X, -look.Z))
	dotsAt -= dt
	local slow = dotsAt <= 0
	if slow then
		dotsAt = 0.25
		hint.Text = if isTouch() then "Карта" else "Карта (K)"
	end
	for base, dot in dots do
		local offset = base.center - me
		local x, y = offset:Dot(right) * REACH, -offset:Dot(look) * REACH
		local inside = x * x + y * y < 0.45 * 0.45
		dot.Visible = inside
		if inside then
			dot.Position = UDim2.fromScale(0.5 + x, 0.5 + y)
		end
		if slow then
			local mine = base == chosen
			local size = if mine then 13 elseif base.group then 10 else 6
			dot.Size = UDim2.fromOffset(size, size)
			dot.BackgroundColor3 = if baseState(base) > 0 then GOLD else GREY
			local line = dot:FindFirstChildOfClass("UIStroke") :: UIStroke
			line.Color, line.Thickness, line.Transparency = if mine then WHITE else PIN, if mine then 2 else 1, if mine then 0 else 0.3
		end
		if base == chosen then
			local dir = Vector2.new(x, y)
			rim.Visible = not inside
			if not inside then
				dir = dir.Unit
				rim.Position = UDim2.fromScale(0.5 + dir.X * 0.5, 0.5 + dir.Y * 0.5)
				rim.Rotation = math.deg(math.atan2(dir.Y, dir.X)) + 90
			end
			if slow then
				local whole, _, back = baseState(base)
				local far = flat(offset).Magnitude
				aimText.Text = `{base.title}\n` .. (if whole == 0 and back then `разрушено, {clock(back)}` else `{spaced(far // 10 * 10)} м`)
			end
		end
	end
	if not chosen then
		rim.Visible = false
	end
	aimText.Visible = chosen ~= nil
end

-- ===== dots above the buildings of the chosen base =====
local marks = make("ScreenGui", { Name = "TargetMarks", ResetOnSpawn = false, DisplayOrder = -1 }, playerGui)
local markPool: { Frame } = {}
local function drawMarks(me: Vector3?)
	local used = 0
	local camera = workspace.CurrentCamera
	if chosen and me then
		for _, t in chosen.parts do
			local far = (t.pos - me).Magnitude
			if far > (if t.coins > 0 then 6000 else 2500) or goneFor(t) then
				continue
			end
			local screen, on = camera:WorldToScreenPoint(t.pos + Vector3.new(0, 10 + far * 0.012, 0))
			if not on or screen.Z <= 0 then
				continue
			end
			used += 1
			local mark = markPool[used]
			if not mark then
				mark = make("Frame", { AnchorPoint = CENTER, BorderSizePixel = 0 }, marks)
				round(mark)
				make("UIStroke", { Color = PIN, Thickness = 1.5, Transparency = 0.35 }, mark)
				markPool[used] = mark
			end
			local size = if t.coins > 0 then 7 else 4
			mark.Size, mark.Position = UDim2.fromOffset(size, size), UDim2.fromOffset(screen.X, screen.Y)
			mark.BackgroundColor3 = if t.coins > 0 then GOLD else GREY
			mark.Visible = true
		end
	end
	for k = used + 1, #markPool do
		markPool[k].Visible = false
	end
end

-- ===== the big map =====
type Pin = { base: Base, target: Target?, frame: Frame, icon: ImageLabel?, label: TextLabel?, line: UIStroke, shift: Vector2, size: number, room: number }
local big: any = nil -- made when it is opened for the first time
local view = { x = 0, z = 0, zoom = 0.03, least = 0.03, width = 100, height = 100, unit = 1 }
local picked: { base: Base, target: Target? }? = nil
local pins: { Pin } = {}
local opened = false
local fromMenu = false -- opened on the ground: there is no own jet to show
local setOpen: (boolean) -> ()

local function pinFor(base: Base, target: Target?, world: Instance): Pin
	local house = target ~= nil and target.coins == 0
	local single = target == nil or #base.parts == 1
	local frame = make("Frame", {
		Name = if target then target.name else base.id, AnchorPoint = CENTER, BackgroundColor3 = if house then GREY else PIN, BorderSizePixel = 0,
		ZIndex = if house then 3 elseif single then 6 else 5,
	}, world)
	round(frame)
	local line = make("UIStroke", { Color = if house then PIN else GOLD, Thickness = if house then 1 elseif target then 1.5 else 2 }, frame)
	local pin: Pin = { base = base, target = target, frame = frame, icon = nil, label = nil, line = line, shift = Vector2.zero, size = 0, room = 0 }
	if not house then
		pin.icon = icon(if target then target.icon else base.icon, UDim2.fromScale(0.68, 0.68), GOLD, frame);
		(pin.icon :: ImageLabel).ZIndex = frame.ZIndex
		pin.label = text(frame, { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, 2), Size = UDim2.fromOffset(60, 13), TextSize = 12, TextStrokeTransparency = 0.25, ZIndex = 7 })
	end
	return pin
end

-- sizes and places of all marks for the present zoom
local function layoutPins()
	local unit = view.unit
	local near = view.zoom / unit >= CLOSE_ZOOM
	local shown: { Pin } = {}
	for _, pin in pins do
		local many = #pin.base.parts > 1
		local visible = if pin.target and many then near else not (many and near)
		pin.frame.Visible = visible
		if visible then
			local house = pin.target ~= nil and pin.target.coins == 0
			local size = if house then math.clamp(26 * view.zoom, 6 * unit, 12 * unit)
				elseif pin.target and many then math.clamp(52 * view.zoom, 15 * unit, 32 * unit)
				elseif pin.base.group then 32 * unit
				else 17 * unit
			pin.size, pin.shift = size, Vector2.zero
			pin.room = if pin.target and many then 0 elseif pin.base.group then 24 * unit else 11 * unit
			pin.frame.Size = UDim2.fromOffset(size, size)
			if pin.label then
				pin.label.TextSize = 11 * unit
				pin.label.Size = UDim2.fromOffset(60 * unit, 13 * unit)
			end
			if pin.room > 0 then
				table.insert(shown, pin)
			end
		end
	end
	-- the marks of neighbouring bases step aside
	for _ = 1, 24 do
		local moved = false
		for i, a in shown do
			for k = i + 1, #shown do
				local b = shown[k]
				local gap = Vector2.new(b.base.center.X - a.base.center.X, b.base.center.Z - a.base.center.Z) * view.zoom + b.shift - a.shift
				local need = a.room + b.room - gap.Magnitude
				if need > 0.5 then
					local push = (if gap.Magnitude > 0.1 then gap.Unit else Vector2.xAxis) * need / 2
					a.shift -= push
					b.shift += push
					moved = true
				end
			end
		end
		if not moved then
			break
		end
	end
	for _, pin in pins do
		if pin.frame.Visible then
			local at = if pin.target then pin.target.pos else pin.base.center
			pin.frame.Position = UDim2.new((at.X - Map.X0) / Map.Width, pin.shift.X, (at.Z - Map.Z0) / Map.Height, pin.shift.Y)
		end
	end
end

local function paintPins()
	for _, pin in pins do
		if not pin.frame.Visible then
			continue
		end
		local left: number?, caption = nil, ""
		if pin.target then
			left = goneFor(pin.target)
			caption = if #pin.base.parts > 1 and pin.size < 26 * view.unit then "" else tostring(pin.target.coins)
		else
			local whole, coins, back = baseState(pin.base)
			left = if whole == 0 then back or 0 else nil
			caption = spaced(coins)
		end
		local active = picked ~= nil and picked.base == pin.base and (pin.target == nil or #pin.base.parts == 1 or picked.target == pin.target)
		local color = if left then GREY else GOLD
		if pin.icon and pin.label then
			pin.icon.ImageColor3 = color
			pin.line.Color = if active then WHITE else color
			pin.line.Thickness = (if active then 3 elseif pin.target and #pin.base.parts > 1 then 1.5 else 2) * view.unit
			pin.label.Text = if left then clock(left) elseif not pin.base.group and not active then "" else caption
			pin.label.TextColor3 = if left then WHITE else GOLD
		else -- a house: a grey dot, almost gone while it is in ruins
			pin.frame.BackgroundTransparency = if left then 0.7 else 0
			pin.line.Color, pin.line.Transparency = if active then WHITE else PIN, if left then 0.7 else 0
		end
	end
end

local function placeWorld()
	local halfW, halfH = view.width / 2 / view.zoom, view.height / 2 / view.zoom
	-- the whole island stays in the middle, a close view may go up to the very edge
	local function limit(at: number, start: number, size: number, half: number): number
		local edge = math.min(half, size / 2) * math.min(1, view.least / view.zoom)
		return math.clamp(at, start + edge, start + size - edge)
	end
	view.x = limit(view.x, Map.X0, Map.Width, halfW)
	view.z = limit(view.z, Map.Z0, Map.Height, halfH)
	local world = big.world
	world.Size = UDim2.fromOffset(Map.Width * view.zoom, Map.Height * view.zoom)
	world.Position = UDim2.fromOffset(view.width / 2 - (view.x - Map.X0) * view.zoom, view.height / 2 - (view.z - Map.Z0) * view.zoom)
	-- close pictures load only when somebody looks closely
	for _, base in bases do
		local g = base.group
		if g and view.zoom / view.unit >= CLOSE_ZOOM * 0.8 and not big.details[base] then
			local r = g.Rect
			if math.abs(base.center.X - view.x) < halfW + 500 and math.abs(base.center.Z - view.z) < halfH + 500 then
				big.details[base] = make("ImageLabel", {
					Name = "Close_" .. g.Id, BackgroundTransparency = 1, Image = image(g.Detail), ZIndex = 2,
					Position = UDim2.fromScale((r[1] - Map.X0) / Map.Width, (r[2] - Map.Z0) / Map.Height),
					Size = UDim2.fromScale((r[3] - r[1]) / Map.Width, (r[4] - r[2]) / Map.Height),
				}, world)
			end
		end
	end
end

-- zoom around a point of the screen (from the corner of the map)
local function zoomTo(zoom: number, at: Vector2)
	zoom = math.clamp(zoom, view.least, MAX_ZOOM * view.unit)
	local from = at - Vector2.new(view.width, view.height) / 2
	view.x += from.X / view.zoom - from.X / zoom
	view.z += from.Y / view.zoom - from.Y / zoom
	view.zoom = zoom
	placeWorld()
	layoutPins()
	paintPins()
end

local function showBase(base: Base)
	local g = base.group
	local r = if g then g.Rect else { base.center.X - 300, base.center.Z - 200, base.center.X + 300, base.center.Z + 200 }
	local fit = math.min(view.width / (r[3] - r[1]), view.height / (r[4] - r[2])) * 0.92
	view.x, view.z = base.center.X, base.center.Z
	view.zoom = math.clamp(fit, CLOSE_ZOOM * view.unit, MAX_ZOOM * view.unit)
	placeWorld()
	layoutPins()
	paintPins()
end

local function fillPanel()
	if not picked then
		return
	end
	local base, target = picked.base, picked.target
	local p = big.panel
	local whole, coins, back = baseState(base)
	local g = base.group
	p.photo.Visible, p.badge.Visible = g ~= nil, g == nil
	if g then
		p.photo.ImageRectOffset = Vector2.new(g.Photo % 4 * 256, g.Photo // 4 * 160)
	else
		p.badge.ImageRectOffset = Map.Icon(base.icon)
	end
	p.title.Text = if target then target.title else base.title
	local info = {}
	if target and #base.parts > 1 then
		local left = goneFor(target)
		p.coins.Text = if target.coins > 0 then `{target.coins} монет` else "Монет не даёт"
		table.insert(info, base.title)
		table.insert(info, if left then `Построят заново через {clock(left)}` else "Постройка целая")
	else
		p.coins.Text = if whole > 0 then `{spaced(coins)} монет` else "Всё разрушено"
		if base.paid > 1 then
			table.insert(info, `Целых построек: {whole} из {base.paid}`)
		end
		if #base.parts > base.paid then
			table.insert(info, `Ещё {#base.parts - base.paid} домов без монет`)
		end
		if back then
			table.insert(info, `Построят заново через {clock(back)}`)
		end
	end
	local body = jetBody(player.UserId)
	if body then
		table.insert(info, 1, `Лететь {spaced(flat(base.center - body.Position).Magnitude // 10 * 10)} м`)
	end
	p.info.Text = table.concat(info, "\n")
	p.look.Visible = #base.parts > 1
	p.look.Text = if view.zoom / view.unit >= CLOSE_ZOOM then "Вся карта" else "Показать постройки"
	p.fly.Text = if chosen == base then "Убрать метку" elseif fromMenu then "Отметить цель" else "Лететь"
	p.fly.BackgroundColor3 = if chosen == base then GREY else GOLD
end

local function pick(base: Base, target: Target?)
	picked = { base = base, target = target }
	paintPins()
	fillPanel()
end

local function tapAt(at: Vector2)
	local best, bestFar = nil :: Pin?, 26 * view.unit
	for _, pin in pins do
		if pin.frame.Visible then
			local where = pin.frame.AbsolutePosition + pin.frame.AbsoluteSize / 2 - big.root.AbsolutePosition
			local far = math.max(0, (where - at).Magnitude - pin.size / 2) + (if pin.icon then 0 else 3)
			if far < bestFar then
				best, bestFar = pin, far
			end
		end
	end
	if best then
		if picked and picked.base == best.base and not best.target and #best.base.parts > 1 then
			showBase(best.base) -- the second tap goes closer
		end
		pick(best.base, best.target)
	end
end

local function button(parent: Instance, props: { [string]: any }): TextButton
	local b = make("TextButton", { Font = Enum.Font.GothamBold, TextSize = 15, TextColor3 = PANEL, BackgroundColor3 = GOLD, BorderSizePixel = 0 }, nil)
	for k, v in props do
		b[k] = v
	end
	round(b, UDim.new(0, 8))
	b.Parent = parent
	return b
end

local function measure()
	local size, unit = big.gui.AbsoluteSize, 1
	unit = math.clamp(size.Y / 390, 0.9, 1.7)
	local place = big.controls
	-- the panel keeps out of the camera cut-out, the photo goes to the very edge
	local cut = size.X - (place.AbsolutePosition.X + place.AbsoluteSize.X - big.gui.AbsolutePosition.X)
	view.unit = unit
	big.panel.scale.Scale, big.tools.scale.Scale = unit, unit
	big.panel.frame.Size = UDim2.new(0, 236 + cut / unit, 1 / unit, 0)
	big.panel.pad.PaddingRight = UDim.new(0, 12 + cut / unit)
	view.width, view.height = math.max(100, size.X - 236 * unit - cut), size.Y
	big.root.Size = UDim2.fromOffset(view.width, view.height)
	big.tools.frame.Position = UDim2.new(0, view.width - 10 * unit, 1, -10 * unit)
	view.least = math.min(view.width / Map.Width, view.height / Map.Height)
	view.zoom = math.clamp(view.zoom, view.least, MAX_ZOOM * unit)
	placeWorld()
	layoutPins()
	paintPins()
end

local function build()
	local gui = make("ScreenGui", { Name = "TargetMap", ResetOnSpawn = false, DisplayOrder = 25, ScreenInsets = Enum.ScreenInsets.None, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Enabled = false }, playerGui)
	-- only to learn where the safe part of the screen is
	local safeGui = make("ScreenGui", { Name = "TargetMapSafe", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets }, playerGui)
	local controls = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, safeGui)

	local root = make("TextButton", { Name = "Map", Text = "", AutoButtonColor = false, Modal = true, BackgroundColor3 = Map.Sea, BorderSizePixel = 0, ClipsDescendants = true }, gui)
	local world = make("Frame", { Name = "World", BackgroundTransparency = 1 }, root)
	for row, line in Map.Tiles do
		for col, id in line do
			make("ImageLabel", {
				Name = `Tile{row}{col}`, BackgroundTransparency = 1, Image = image(id), ZIndex = 1,
				Position = UDim2.fromScale((col - 1) / 3, (row - 1) / 3), Size = UDim2.new(1 / 3, 1, 1 / 3, 1),
			}, world)
		end
	end
	-- the edges of the picture melt into the open sea
	for k = 1, 4 do
		local side = k % 2 == 1
		local edge = make("Frame", {
			Name = "Edge", BackgroundColor3 = Map.Sea, BorderSizePixel = 0, ZIndex = 2,
			AnchorPoint = if k > 2 then Vector2.one else Vector2.zero, Position = if k > 2 then UDim2.new(1, 1, 1, 1) else UDim2.fromOffset(-1, -1),
			Size = if side then UDim2.new(0.045, 0, 1, 2) else UDim2.new(1, 2, 0.045, 0),
		}, world)
		make("UIGradient", { Rotation = if side then 0 else 90, Transparency = if k > 2 then NumberSequence.new(1, 0) else NumberSequence.new(0, 1) }, edge)
	end
	for _, place in Map.Places do
		local spot = make("Frame", {
			Name = place.Title, AnchorPoint = CENTER, Size = UDim2.fromOffset(8, 8), BackgroundColor3 = WHITE, BorderSizePixel = 0, ZIndex = 4,
			Position = UDim2.fromScale((place.X - Map.X0) / Map.Width, (place.Z - Map.Z0) / Map.Height),
		}, world)
		round(spot)
		make("UIStroke", { Color = PIN, Thickness = 1.5 }, spot)
		text(spot, { Text = place.Title, AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 0, -2), Size = UDim2.fromOffset(120, 14), TextSize = 12, TextStrokeTransparency = 0.25, ZIndex = 4 })
	end

	local frame = make("Frame", { Name = "Panel", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), BackgroundColor3 = PANEL, BorderSizePixel = 0, Active = true }, gui)
	local scale = make("UIScale", {}, frame)
	local pad = make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingTop = UDim.new(0, 10), PaddingBottom = UDim.new(0, 12) }, frame)
	local left = Enum.TextXAlignment.Left
	text(frame, { Text = "Карта целей", Size = UDim2.new(1, -44, 0, 34), TextSize = 16, TextXAlignment = left })
	local close = button(frame, { Name = "Close", Text = "", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(1, 0), Size = UDim2.fromOffset(36, 34), BackgroundColor3 = PIN })
	icon("close", UDim2.fromOffset(18, 18), WHITE, close)
	local shot = make("ImageLabel", { Name = "Photo", Position = UDim2.fromOffset(0, 42), Size = UDim2.new(1, 0, 0, 112), Image = image(Map.Photos), ImageRectSize = Vector2.new(256, 160), ScaleType = Enum.ScaleType.Crop, BackgroundColor3 = PIN }, frame)
	round(shot, UDim.new(0, 8))
	local badge = icon("bunker", UDim2.fromOffset(84, 84), GOLD, frame)
	badge.Position = UDim2.new(0.5, 0, 0, 98)
	local title = text(frame, { Name = "Title", Position = UDim2.fromOffset(0, 162), Size = UDim2.new(1, 0, 0, 20), TextSize = 17, TextXAlignment = left, TextTruncate = Enum.TextTruncate.AtEnd })
	icon("coin", UDim2.fromOffset(18, 18), GOLD, frame).Position = UDim2.fromOffset(9, 195)
	local coins = text(frame, { Name = "Coins", Position = UDim2.fromOffset(24, 185), Size = UDim2.new(1, -24, 0, 20), TextColor3 = GOLD, TextSize = 15, TextXAlignment = left })
	local info = text(frame, { Name = "Info", Position = UDim2.fromOffset(0, 209), Size = UDim2.new(1, 0, 0, 72), TextColor3 = Color3.fromRGB(205, 216, 226), Font = Enum.Font.GothamMedium, TextSize = 13, LineHeight = 1.2, TextXAlignment = left, TextYAlignment = Enum.TextYAlignment.Top, TextWrapped = true })
	local look = button(frame, { Name = "Look", AnchorPoint = Vector2.new(0, 1), Position = UDim2.new(0, 0, 1, -50), Size = UDim2.new(1, 0, 0, 36), BackgroundColor3 = Color3.fromRGB(38, 58, 80), TextColor3 = WHITE, TextSize = 14 })
	local fly = button(frame, { Name = "Fly", AnchorPoint = Vector2.new(0, 1), Position = UDim2.fromScale(0, 1), Size = UDim2.new(1, 0, 0, 44), TextSize = 17 })

	local tools = make("Frame", { Name = "Tools", AnchorPoint = Vector2.one, Size = UDim2.fromOffset(42, 90), BackgroundTransparency = 1 }, gui)
	local toolScale = make("UIScale", {}, tools)
	for k, name in { "plus", "minus" } do
		local b = button(tools, { Name = name, Text = "", Size = UDim2.fromOffset(42, 42), Position = UDim2.fromOffset(0, (k - 1) * 48), BackgroundColor3 = PANEL })
		icon(name, UDim2.fromOffset(20, 20), WHITE, b)
		b.Activated:Connect(function()
			zoomTo(view.zoom * (if k == 1 then 1.7 else 1 / 1.7), Vector2.new(view.width, view.height) / 2)
			fillPanel()
		end)
	end
	local me = icon("me", UDim2.fromOffset(28, 28), WHITE, world)
	me.ZIndex = 8

	big = {
		gui = gui, controls = controls, root = root, world = world, details = {}, me = me, dashes = {}, players = {},
		panel = { frame = frame, scale = scale, pad = pad, photo = shot, badge = badge, title = title, coins = coins, info = info, look = look, fly = fly },
		tools = { frame = tools, scale = toolScale },
	}
	for _, base in bases do
		if #base.parts > 1 then
			table.insert(pins, pinFor(base, nil, world))
			for _, t in base.parts do
				table.insert(pins, pinFor(base, t, world))
			end
		else
			table.insert(pins, pinFor(base, nil, world))
		end
	end

	close.Activated:Connect(function()
		setOpen(false)
	end)
	fly.Activated:Connect(function()
		if not picked then
			return
		end
		if chosen == picked.base then
			chosen = nil
			fillPanel()
		else
			chosen = picked.base
			setOpen(false)
		end
	end)
	look.Activated:Connect(function()
		if picked then
			if view.zoom / view.unit >= CLOSE_ZOOM then
				zoomTo(view.least, Vector2.new(view.width, view.height) / 2)
				pick(picked.base, nil)
			else
				showBase(picked.base)
				fillPanel()
			end
		end
	end)

	-- one finger or the mouse moves the map, two fingers or the wheel change the zoom
	local held: { [InputObject]: Vector2 } = {}
	local moved = 0
	local function place(input: InputObject): Vector2
		return Vector2.new(input.Position.X, input.Position.Y) - root.AbsolutePosition
	end
	local function pressing(input: InputObject): boolean
		return input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1
	end
	root.InputBegan:Connect(function(input)
		if pressing(input) then
			if next(held) == nil then
				moved = 0
			else
				moved = 1000 -- the second finger: not a tap any more
			end
			held[input] = place(input)
		end
	end)
	root.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			zoomTo(view.zoom * (if input.Position.Z > 0 then 1.25 else 0.8), place(input))
			fillPanel()
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if not opened then
			return
		end
		local key: InputObject? = nil
		if input.UserInputType == Enum.UserInputType.Touch then
			key = if held[input] then input else nil
		elseif input.UserInputType == Enum.UserInputType.MouseMovement then
			for h in held do
				key = if h.UserInputType == Enum.UserInputType.MouseButton1 then h else key
			end
		end
		if not key then
			return
		end
		local was, now = held[key], place(input)
		local other: Vector2? = nil
		for h, at in held do
			if h ~= key then
				other = at
			end
		end
		held[key] = now
		moved += (now - was).Magnitude
		if moved < 8 * view.unit then
			return -- a finger always trembles a little
		end
		view.x -= (now.X - was.X) / view.zoom / (if other then 2 else 1)
		view.z -= (now.Y - was.Y) / view.zoom / (if other then 2 else 1)
		if other then
			local before = math.max(10, (was - other).Magnitude)
			zoomTo(view.zoom * (now - other).Magnitude / before, (now + other) / 2)
		else
			placeWorld()
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if held[input] then
			local at = held[input]
			held[input] = nil
			if opened and moved < 8 * view.unit then
				tapAt(at)
			elseif opened then
				fillPanel()
			end
		end
	end)
	big.held = held
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if opened then
			measure()
		end
	end)
	controls:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		if opened then
			measure()
		end
	end)
end

-- a line of short strokes from the jet to the picked base, the jet itself, the players who are near
local function drawMoving(body: BasePart)
	local me = body.Position
	local function onMap(at: Vector3): UDim2
		return UDim2.fromScale((at.X - Map.X0) / Map.Width, (at.Z - Map.Z0) / Map.Height)
	end
	local look = flatLook(body.CFrame)
	big.me.Position = onMap(me)
	big.me.Rotation = math.deg(math.atan2(look.X, -look.Z))
	big.me.Size = UDim2.fromOffset(28 * view.unit, 28 * view.unit)

	local used = 0
	if picked then
		local way = flat((if picked.target then picked.target.pos else picked.base.center) - me)
		local length = way.Magnitude * view.zoom
		local step = math.max(13 * view.unit, length / 60)
		for at = 22 * view.unit, length - 18 * view.unit, step do
			used += 1
			local dash = big.dashes[used]
			if not dash then
				dash = make("Frame", { AnchorPoint = CENTER, BackgroundColor3 = GOLD, BorderSizePixel = 0, ZIndex = 4 }, big.world)
				big.dashes[used] = dash
			end
			dash.Size = UDim2.fromOffset(7 * view.unit, 2.5 * view.unit)
			dash.Position = onMap(me + way * (at / length))
			dash.Rotation = math.deg(math.atan2(way.Z, way.X))
			dash.Visible = true
		end
	end
	for k = used + 1, #big.dashes do
		big.dashes[k].Visible = false
	end

	local others = nearPlayers(me)
	for k, other in others do
		local dot = big.players[k]
		if not dot then
			dot = make("Frame", { AnchorPoint = CENTER, BorderSizePixel = 0, ZIndex = 8 }, big.world)
			round(dot)
			make("UIStroke", { Color = PIN, Thickness = 1.5 }, dot)
			big.players[k] = dot
		end
		dot.Size = UDim2.fromOffset(11 * view.unit, 11 * view.unit)
		dot.Position, dot.BackgroundColor3, dot.Visible = onMap(other.pos), if other.safe then SAFE else RED, true
	end
	for k = #others + 1, #big.players do
		big.players[k].Visible = false
	end
end

local function nearest(me: Vector3): Base
	local best, bestFar = bases[1], math.huge
	for _, base in bases do
		local far = flat(base.center - me).Magnitude
		if base.group and far < bestFar and baseState(base) > 0 then
			best, bestFar = base, far
		end
	end
	return best
end

function setOpen(on: boolean)
	local body = jetBody(player.UserId)
	if on == opened then
		return
	end
	if on then
		fromMenu = body == nil
		if not big then
			build()
		end
		opened = true
		big.gui.Enabled = true
		view.zoom = 0 -- the whole island
		picked = { base = chosen or (if body then nearest(body.Position) else bases[1]), target = nil }
		measure()
		fillPanel()
		big.me.Visible = body ~= nil
		if body then
			drawMoving(body)
		else
			for _, list in { big.dashes, big.players } do
				for _, o in list do
					o.Visible = false
				end
			end
		end
	else
		opened = false
		big.gui.Enabled = false
		table.clear(big.held)
	end
	local meter = playerGui:FindFirstChild("FpsMeter")
	if meter then
		(meter :: ScreenGui).Enabled = not opened -- it would cover the map
	end
	player:SetAttribute("MapOpen", if opened then true else nil) -- the mouse and the weapons wait (FlightClient, CombatClient, TargetClient)
end

Ui.Hooks.OpenMap = setOpen -- the start menu opens it too
openButton.Activated:Connect(function()
	setOpen(true)
end)
UserInputService.InputBegan:Connect(function(input)
	if input.KeyCode == KEY and (opened or jetBody(player.UserId)) and not UserInputService:GetFocusedTextBox() then
		setOpen(not opened)
	end
end)
GuiService.MenuOpened:Connect(function()
	setOpen(false)
end)

local slowAt = 0
RunService:BindToRenderStep("TargetMap", Enum.RenderPriority.Camera.Value + 4, function(dt)
	local body = jetBody(player.UserId)
	if body and body.Parent and body.Parent:GetAttribute("Sinking") then
		body = nil
	end
	if opened then
		-- danger: the pilot must see the sky again
		if (body == nil) ~= fromMenu or player:GetAttribute("GroundAhead") or player:GetAttribute("Threat") ~= nil then
			setOpen(false)
		else
			slowAt -= dt
			if slowAt <= 0 then
				slowAt = 0.5
				paintPins()
				fillPanel()
			end
			if body then
				drawMoving(body)
			end
		end
	end
	if body and not opened then
		drawRound(body, dt)
	end
	drawMarks(if body and not opened then body.Position else nil)
end)
