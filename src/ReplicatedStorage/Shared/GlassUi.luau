--!strict
-- The one look of the whole interface: dark glass and gold. Sizes are written for a phone screen
-- 390 points high and grow with the screen, so every script uses the same numbers.
local GlassUi = {}

GlassUi.Color = {
	Glass = Color3.fromRGB(10, 24, 40),
	Ink = Color3.fromRGB(20, 34, 49), -- text on gold
	Gold = Color3.fromRGB(255, 208, 70),
	White = Color3.new(1, 1, 1),
	Soft = Color3.fromRGB(190, 207, 222),
	Red = Color3.fromRGB(235, 64, 54),
	Rocket = Color3.fromRGB(240, 150, 30),
	Green = Color3.fromRGB(111, 232, 138),
	Safe = Color3.fromRGB(150, 195, 230),
}
GlassUi.GlassTransparency = 0.34
GlassUi.Font = Enum.Font.GothamBold
-- other scripts leave functions here (TargetMap: OpenMap)
GlassUi.Hooks = {} :: { [string]: (...any) -> () }

local ICONS = "rbxassetid://80346749995315" -- 4 x 4 cells of 128 pixels
local CELL = 128
local CELLS: { [string]: number } = {
	rocket = 0, gun = 1, flare = 2, burn = 3, gear = 4, map = 5, plane = 6, settings = 7,
	ok = 8, lock = 9, coin = 10, paint = 11, trail = 12, badge = 13, up = 14, back = 15,
}

local OWN: { [string]: string } = { bomb = "rbxassetid://83266665392571" } -- later icons, each is its own picture

local UserInputService = game:GetService("UserInputService")
local playerGui = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")

function GlassUi.Make(class: string, props: { [string]: any }, parent: Instance?): any
	local o = Instance.new(class)
	for k, v in props do
		(o :: any)[k] = v
	end
	o.Parent = parent
	return o
end
local make = GlassUi.Make

function GlassUi.Round(o: Instance, radius: number?)
	make("UICorner", { CornerRadius = if radius then UDim.new(0, radius) else UDim.new(0.5, 0) }, o)
end

function GlassUi.Line(o: Instance, color: Color3, thickness: number, transparency: number?): UIStroke
	return make("UIStroke", {
		Name = "Line", Color = color, Thickness = thickness, Transparency = transparency or 0, ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	}, o)
end

-- dark glass with a thin light edge; no radius = a pill or a circle
function GlassUi.Glass(o: any, radius: number?)
	o.BackgroundColor3, o.BackgroundTransparency, o.BorderSizePixel = GlassUi.Color.Glass, GlassUi.GlassTransparency, 0
	GlassUi.Round(o, radius)
	GlassUi.Line(o, GlassUi.Color.White, 1, 0.8)
end

function GlassUi.Icon(parent: Instance, name: string, size: number, color: Color3, props: { [string]: any }?): ImageLabel
	local own = OWN[name]
	local cell = CELLS[name] or 0
	local o = make("ImageLabel", {
		Name = "Icon", BackgroundTransparency = 1, Image = own or ICONS, ImageRectSize = if own then Vector2.zero else Vector2.new(CELL, CELL),
		ImageRectOffset = if own then Vector2.zero else Vector2.new(cell % 4 * CELL, cell // 4 * CELL), ImageColor3 = color, Size = UDim2.fromOffset(size, size),
	}, nil)
	for k, v in props or {} do
		o[k] = v
	end
	o.Parent = parent
	return o
end

function GlassUi.Text(parent: Instance, props: { [string]: any }): TextLabel
	local o = make("TextLabel", {
		BackgroundTransparency = 1, Font = GlassUi.Font, TextColor3 = GlassUi.Color.White, TextSize = 14, TextXAlignment = Enum.TextXAlignment.Left,
	}, nil)
	for k, v in props do
		o[k] = v
	end
	o.Parent = parent
	return o
end

-- how much bigger than on the 390-point phone everything is drawn
function GlassUi.Unit(size: Vector2): number
	return math.clamp(math.min(size.Y / 390, size.X / 700), 0.78, 1.6)
end

-- a screen inside the safe part of the display; its Root measures in phone points
function GlassUi.Screen(name: string, order: number?): (ScreenGui, Frame)
	local gui = make("ScreenGui", {
		Name = name, ResetOnSpawn = false, DisplayOrder = order or 0, ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
		ClipToDeviceSafeArea = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	}, nil)
	local root = make("Frame", { Name = "Root", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1) }, gui)
	local scale = make("UIScale", {}, root)
	local function fit()
		if gui.AbsoluteSize.Y > 0 then
			scale.Scale = GlassUi.Unit(gui.AbsoluteSize)
			root.Size = UDim2.fromScale(1 / scale.Scale, 1 / scale.Scale)
		end
	end
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
	gui.Parent = playerGui
	fit()
	return gui, root
end

-- the static screen is seen together with the screen of the same script
function GlassUi.Follow(gui: ScreenGui, leader: ScreenGui)
	local function copy()
		gui.Enabled = leader.Enabled
	end
	leader:GetPropertyChangedSignal("Enabled"):Connect(copy)
	copy()
end

local function lit(o: GuiButton, on: boolean)
	o.BackgroundTransparency = if on then 0.05 else (o:GetAttribute("Rest") or GlassUi.GlassTransparency) :: number
end
function GlassUi.PressLook(o: GuiButton)
	o:SetAttribute("Rest", o.BackgroundTransparency)
	local press: InputObject? = nil
	o.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			press = input
			lit(o, true)
		end
	end)
	-- not the event of the button: it stays silent if the button is hidden under the finger
	UserInputService.InputEnded:Connect(function(input)
		if press and input == press then
			press = nil
			lit(o, false)
		end
	end)
end

-- a round flight button: icon and word. right / bottom = its centre, counted from the lower right corner
function GlassUi.FlightButton(parent: Instance, name: string, icon: string, word: string, size: number, right: number, bottom: number, color: Color3?): (TextButton, TextLabel)
	local b = make("TextButton", {
		Name = name, Text = "", AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.new(1, -right, 1, -bottom), Size = UDim2.fromOffset(size, size),
	}, parent)
	GlassUi.Glass(b)
	if color then
		b.BackgroundColor3, b.BackgroundTransparency = color, 0.18
	end
	local text = math.clamp(math.round(size * 0.155), 10, 14)
	local pic = math.round(size * 0.42)
	GlassUi.Icon(b, icon, pic, GlassUi.Color.White, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, -math.round(text * 0.62)) })
	local label = GlassUi.Text(b, {
		Name = "Word", Text = word, TextSize = text, TextXAlignment = Enum.TextXAlignment.Center, AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0.5, math.round(pic / 2 - text * 0.45)), Size = UDim2.new(1, 0, 0, text + 3),
	})
	GlassUi.PressLook(b)
	return b, label
end

-- messages for the pilot under the speed: hidden ones take no place
local notices: Frame? = nil
function GlassUi.Notices(): (ScreenGui, Frame)
	if notices then
		return (notices.Parent :: Instance).Parent :: ScreenGui, notices
	end
	local gui, root = GlassUi.Screen("HudNotices")
	local list = make("Frame", { Name = "List", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 54), Size = UDim2.fromOffset(420, 150) }, root)
	make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 5), SortOrder = Enum.SortOrder.LayoutOrder }, list)
	notices = list
	return gui, list
end
function GlassUi.Notice(name: string, order: number, color: Color3?): TextLabel
	local _, list = GlassUi.Notices()
	local l = GlassUi.Text(list, {
		Name = name, LayoutOrder = order, TextSize = 13, TextColor3 = color or GlassUi.Color.White, AutomaticSize = Enum.AutomaticSize.X,
		Size = UDim2.fromOffset(0, 25), TextXAlignment = Enum.TextXAlignment.Center, Visible = false,
	})
	GlassUi.Glass(l)
	make("UIPadding", { PaddingLeft = UDim.new(0, 14), PaddingRight = UDim.new(0, 14) }, l)
	return l
end

-- the face of a player; the golden frame (sold in the shop) is the second result
local FRAME = "rbxassetid://135978620386685"
function GlassUi.Avatar(parent: Instance, userId: number, size: number, props: { [string]: any }?, framed: boolean?): (Frame, ImageLabel)
	local box = make("Frame", { Name = "Avatar", BackgroundTransparency = 1, Size = UDim2.fromOffset(size, size) }, nil)
	for k, v in props or {} do
		box[k] = v
	end
	local face = make("ImageLabel", {
		Name = "Face", Image = `rbxthumb://type=AvatarHeadShot&id={math.max(userId, 1)}&w=150&h=150`, BackgroundColor3 = GlassUi.Color.Glass, BackgroundTransparency = 0.2,
		BorderSizePixel = 0, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.66, 0.66),
	}, box)
	GlassUi.Round(face, 6)
	local frame = make("ImageLabel", { Name = "Frame", Image = FRAME, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 2, Visible = framed == true }, box)
	box.Parent = parent
	return box, frame
end

function GlassUi.Spaced(n: number): string -- 12650 -> 12 650
	local s = tostring(math.floor(n))
	local left = string.reverse((string.gsub(string.reverse(s), "(%d%d%d)", "%1 ")))
	return (string.gsub(left, "^%s+", ""))
end

return GlassUi
