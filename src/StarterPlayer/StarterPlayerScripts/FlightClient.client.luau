--!strict
-- Client flight model for the player's own jet (the client owns its physics).
-- Semi-realistic: thrust, lift with angle of attack, drag, stall, inertia.
-- The stick commands rotation rates through a simple fly-by-wire.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FlightConfig"))
local CombatConfig = require(ReplicatedStorage.Shared:WaitForChild("CombatConfig"))
local Airfield = require(ReplicatedStorage.Shared:WaitForChild("AirfieldConfig"))
local Control = require(ReplicatedStorage.Shared:WaitForChild("ControlConfig"))
local airport = workspace:WaitForChild("World"):WaitForChild("Airport")
local RUNWAY = airport:GetAttribute("RunwayCFrame") :: CFrame
local RUNWAY_LENGTH = airport:GetAttribute("RunwayLength") :: number
local RUNWAY_WIDTH = airport:GetAttribute("RunwayWidth") :: number
-- aircraft carrier: angled landing lane (centre of the deck, landing towards -z)
local carrier = workspace.World:WaitForChild("AircraftCarrier", 5)
local LANE = carrier and carrier:GetAttribute("LaneCFrame") :: CFrame?
local ToCatapult = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("ToCatapult") :: RemoteEvent
type Site = { cf: CFrame, touch: number, twoWay: boolean, title: string }
local SITES: { Site } = { { cf = RUNWAY, touch = RUNWAY_LENGTH / 2 - 350, twoWay = true, title = "ПОСАДКА" } }
if LANE then
	table.insert(SITES, { cf = LANE, touch = Airfield.DeckTouchZ, twoWay = false, title = "АВИАНОСЕЦ" })
end
local CrashEvent = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("JetCrash") :: RemoteEvent

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

-- ===== state =====
local jet: Model? = nil
local body: BasePart? = nil
local aero: VectorForce? = nil
local rates: AngularVelocity? = nil
local flames: { BasePart } = {}
local gearParts: { BasePart } = {}
local throttle = Config.StartThrottle
local crashed = false
local jetConnections: { RBXScriptConnection } = {}

local touchStick = Vector2.zero
local touchAfterburner = false
local lastAlpha = 0
local camPos: Vector3? = nil
-- the camera is smoothed around the jet, not in the world: at low and uneven FPS a world
-- lerp leaves the camera behind by a different distance every frame and the jet shakes
local camOffset: Vector3? = nil

-- ground handling
local gearDown = false
local gearManualAt = -100 -- when the pilot moved the gear himself, the automatics wait
local grounded = false
local airTime = 0
local thrustBlend = 1 -- share of engine power, low on the ground
local climbAssist = false -- gentle climb after take-off until the pilot takes over
local heightAboveGround = math.huge
local noticeText, noticeUntil = "", 0
-- carrier
local catapult: { cf: CFrame, length: number, state: string, at: number }? = nil
local launched = false -- just left the catapult: full power at once
local arrest: { decel: number, stoppedAt: number? }? = nil
local lastHookZ: number? = nil

local function notice(text: string, seconds: number)
	noticeText = text
	noticeUntil = os.clock() + seconds
end

-- mouse steering: direction of the circle (yaw: + = left, pitch: + = up)
local mouse = { on = Control.StartWithMouse, yaw = 0, pitch = 0, camDir = nil :: Vector3?, was = false }
-- automatic landing
type Auto = { frame: CFrame, touch: number, title: string, ship: boolean, phase: string, since: number, side: number }
local auto: Auto? = nil
local airbrake = 0 -- only the automatic landing uses it

local function aimVector(): Vector3
	return CFrame.fromEulerAnglesYXZ(mouse.pitch, mouse.yaw, 0).LookVector
end
local function syncAim(look: Vector3)
	mouse.yaw = math.atan2(-look.X, -look.Z)
	mouse.pitch = math.clamp(math.asin(math.clamp(look.Y, -1, 1)), -Control.MaxAimPitch, Control.MaxAimPitch)
end
local function wrap(a: number): number
	return (a + math.pi) % (2 * math.pi) - math.pi
end

-- ===== HUD =====
local gui = Instance.new("ScreenGui")
gui.Name = "FlightHUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = false
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")

local function corner(parent: Instance, scale: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(scale, 0)
	c.Parent = parent
end

local function label(name: string, parent: Instance, size: UDim2, pos: UDim2): TextLabel
	local l = Instance.new("TextLabel")
	l.Name = name
	l.Size = size
	l.Position = pos
	l.BackgroundTransparency = 1
	l.TextColor3 = Color3.fromRGB(140, 255, 160)
	l.TextStrokeTransparency = 0.5
	l.Font = Enum.Font.GothamBold
	l.TextScaled = true
	l.Parent = parent
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = 28
	c.Parent = l
	return l
end

local panel = Instance.new("Frame")
panel.Name = "Instruments"
panel.Size = UDim2.fromScale(0.5, 0.09)
panel.Position = UDim2.fromScale(0.25, 0.02)
panel.BackgroundTransparency = 1
panel.Parent = gui
local speedLabel = label("Speed", panel, UDim2.fromScale(0.33, 1), UDim2.fromScale(0, 0))
local altLabel = label("Altitude", panel, UDim2.fromScale(0.33, 1), UDim2.fromScale(0.335, 0))
local thrLabel = label("Throttle", panel, UDim2.fromScale(0.33, 1), UDim2.fromScale(0.67, 0))
local stallLabel = label("Stall", gui, UDim2.fromScale(0.4, 0.07), UDim2.fromScale(0.3, 0.13))
stallLabel.Text = "СРЫВ ПОТОКА"
stallLabel.TextColor3 = Color3.fromRGB(255, 70, 60)
stallLabel.Visible = false
local boundsLabel = label("Bounds", gui, UDim2.fromScale(0.6, 0.07), UDim2.fromScale(0.2, 0.2))
boundsLabel.TextColor3 = Color3.fromRGB(255, 200, 60)
boundsLabel.Visible = false

local hint = label("KeyboardHint", gui, UDim2.fromScale(0.6, 0.04), UDim2.fromScale(0.2, 0.94))
hint.TextColor3 = Color3.fromRGB(230, 230, 230)
hint.Text = (if Config.InvertPitch then "W/S нос вверх/вниз" else "W/S нос вниз/вверх") .. " · A/D крен · Shift/Ctrl газ · Пробел форсаж · G шасси"
local guideLabel = label("Guide", gui, UDim2.fromScale(0.7, 0.06), UDim2.fromScale(0.15, 0.27))
guideLabel.TextColor3 = Color3.fromRGB(255, 236, 150)
guideLabel.Visible = false
local gearLabel = label("Gear", gui, UDim2.fromScale(0.2, 0.035), UDim2.fromScale(0.4, 0.105))
gearLabel.Text = "ШАССИ ВЫПУЩЕНО"
gearLabel.Visible = false

-- touch controls
local touchRoot = Instance.new("Frame")
touchRoot.Name = "TouchControls"
touchRoot.Size = UDim2.fromScale(1, 1)
touchRoot.BackgroundTransparency = 1
touchRoot.Parent = gui

-- a finger needs at least 44 points; on tablets the controls stop growing
local function fingerSize(target: Instance, min: number, max: number)
	local c = Instance.new("UISizeConstraint")
	c.MinSize = Vector2.new(min, min)
	c.MaxSize = Vector2.new(max, max)
	c.Parent = target
end

local stickBase = Instance.new("Frame")
stickBase.Name = "StickBase"
stickBase.Size = UDim2.fromScale(0.5, 0.46)
stickBase.AnchorPoint = Vector2.new(0, 1)
stickBase.Position = UDim2.fromScale(0.02, 0.97)
fingerSize(stickBase, 110, 190)
stickBase.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
stickBase.BackgroundTransparency = 0.8
stickBase.Active = true
stickBase.Parent = touchRoot
corner(stickBase, 0.5)
local aspect = Instance.new("UIAspectRatioConstraint")
aspect.Parent = stickBase
local knob = Instance.new("Frame")
knob.Name = "Knob"
knob.Size = UDim2.fromScale(0.42, 0.42)
knob.AnchorPoint = Vector2.new(0.5, 0.5)
knob.Position = UDim2.fromScale(0.5, 0.5)
knob.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
knob.BackgroundTransparency = 0.35
knob.Parent = stickBase
corner(knob, 0.5)

local throttleBar = Instance.new("Frame")
throttleBar.Name = "ThrottleBar"
throttleBar.Size = UDim2.fromScale(0.07, 0.5)
throttleBar.Position = UDim2.fromScale(0.9, 0.38)
throttleBar.BackgroundColor3 = Color3.fromRGB(20, 20, 20)
throttleBar.BackgroundTransparency = 0.4
throttleBar.Active = true
throttleBar.Parent = touchRoot
corner(throttleBar, 0.2)
local throttleFill = Instance.new("Frame")
throttleFill.Name = "Fill"
throttleFill.AnchorPoint = Vector2.new(0, 1)
throttleFill.Position = UDim2.fromScale(0, 1)
throttleFill.Size = UDim2.fromScale(1, Config.StartThrottle)
throttleFill.BackgroundColor3 = Color3.fromRGB(120, 230, 140)
throttleFill.Parent = throttleBar
corner(throttleFill, 0.2)
local thrText = label("Caption", throttleBar, UDim2.fromScale(1.6, 0.08), UDim2.fromScale(-0.3, -0.1))
thrText.Text = "ГАЗ"

-- throttle steps for phones: hold + / − beside the slider (the slider still works);
-- holding − at zero throttle opens the air brake
local function throttleButton(name: string, text: string, y: number): TextButton
	local b = Instance.new("TextButton")
	b.Name = name
	b.Size = UDim2.fromScale(0.07, 0.1)
	b.AnchorPoint = Vector2.new(0, 1) -- y is the bottom edge
	b.Position = UDim2.fromScale(0.9, y)
	b.BackgroundColor3 = Color3.fromRGB(20, 20, 20)
	b.BackgroundTransparency = 0.35
	b.Text = text
	b.TextScaled = true
	b.Font = Enum.Font.GothamBold
	b.TextColor3 = Color3.fromRGB(140, 255, 160)
	b.AutoButtonColor = false
	b.Parent = touchRoot
	corner(b, 0.25)
	local c = Instance.new("UISizeConstraint")
	c.MinSize = Vector2.new(46, 44)
	c.Parent = b
	return b
end
local thrUpButton = throttleButton("ThrottleUp", "+", 0.315)
local thrDownButton = throttleButton("ThrottleDown", "−", 0.99)
local touchThrottle = 0 -- +1 / -1 while a button is held
local brakeHeld = false

local abButton = Instance.new("TextButton")
abButton.Name = "Afterburner"
abButton.Size = UDim2.fromScale(0.21, 0.21)
abButton.AnchorPoint = Vector2.new(1, 1)
abButton.Position = UDim2.fromScale(0.875, 0.97)
fingerSize(abButton, 54, 92)
abButton.BackgroundColor3 = Color3.fromRGB(255, 120, 40)
abButton.BackgroundTransparency = 0.3
abButton.Text = "ФОРСАЖ"
abButton.TextScaled = true
abButton.Font = Enum.Font.GothamBold
abButton.TextColor3 = Color3.new(1, 1, 1)
abButton.AutoButtonColor = false
abButton.Parent = touchRoot
corner(abButton, 0.5)
local abAspect = Instance.new("UIAspectRatioConstraint")
abAspect.Parent = abButton

local gearButton = Instance.new("TextButton")
gearButton.Name = "GearButton"
gearButton.Size = UDim2.fromScale(0.17, 0.17)
gearButton.AnchorPoint = Vector2.new(1, 1)
gearButton.Position = UDim2.fromScale(0.765, 0.97)
fingerSize(gearButton, 46, 76)
gearButton.BackgroundColor3 = Color3.fromRGB(70, 110, 150)
gearButton.BackgroundTransparency = 0.3
gearButton.Text = "ШАССИ"
gearButton.TextScaled = true
gearButton.Font = Enum.Font.GothamBold
gearButton.TextColor3 = Color3.new(1, 1, 1)
gearButton.AutoButtonColor = false
gearButton.Parent = touchRoot
corner(gearButton, 0.5)
local gearAspect = Instance.new("UIAspectRatioConstraint")
gearAspect.Parent = gearButton

local function setGear(down: boolean)
	gearDown = down
	for _, p in ipairs(gearParts) do
		p.Transparency = if down then 0 else 1
	end
end

-- shown while the jet stands on the carrier deck
local catapultButton = Instance.new("TextButton")
catapultButton.Name = "ToCatapult"
catapultButton.Size = UDim2.fromScale(0.3, 0.1)
catapultButton.Position = UDim2.fromScale(0.35, 0.72)
catapultButton.BackgroundColor3 = Color3.fromRGB(58, 120, 78)
catapultButton.BackgroundTransparency = 0.15
catapultButton.Text = "НА КАТАПУЛЬТУ (E)"
catapultButton.TextScaled = true
catapultButton.Font = Enum.Font.GothamBold
catapultButton.TextColor3 = Color3.new(1, 1, 1)
catapultButton.Visible = false
catapultButton.Parent = gui
corner(catapultButton, 0.3)
local catapultPad = Instance.new("UIPadding")
catapultPad.PaddingTop = UDim.new(0.2, 0)
catapultPad.PaddingBottom = UDim.new(0.2, 0)
catapultPad.Parent = catapultButton
local function askCatapult()
	if catapultButton.Visible then
		ToCatapult:FireServer()
	end
end
catapultButton.Activated:Connect(askCatapult)

local autoButton = catapultButton:Clone()
autoButton.Name = "AutoLand"
autoButton.Size = UDim2.fromScale(0.28, 0.075)
autoButton.Position = UDim2.fromScale(0.36, 0.79)
autoButton.BackgroundColor3 = Color3.fromRGB(52, 96, 150)
autoButton.Parent = gui
local modeLabel = label("Mode", gui, UDim2.fromScale(0.24, 0.04), UDim2.fromScale(0.75, 0.94))
modeLabel.TextColor3 = Color3.fromRGB(230, 230, 230)
modeLabel.TextXAlignment = Enum.TextXAlignment.Right
local aimRing = Instance.new("Frame")
aimRing.Name = "AimRing"
aimRing.Size = UDim2.fromOffset(18, 18)
aimRing.AnchorPoint = Vector2.new(0.5, 0.5)
aimRing.BackgroundTransparency = 1
aimRing.Visible = false
aimRing.Parent = gui
corner(aimRing, 0.5)
local aimStroke = Instance.new("UIStroke")
aimStroke.Color = Color3.new(1, 1, 1)
aimStroke.Thickness = 2.5
aimStroke.Parent = aimRing

local function usingTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
local refreshHint: () -> ()
local toggleAuto: () -> ()
autoButton.Activated:Connect(function()
	toggleAuto()
end)

local function toggleGear()
	if grounded or not jet then
		return -- no belly landing by accident
	end
	gearManualAt = os.clock()
	setGear(not gearDown)
end
gearButton.Activated:Connect(toggleGear)
UserInputService.InputBegan:Connect(function(input, processed)
	if not processed and input.KeyCode == Enum.KeyCode.G then
		toggleGear()
	elseif not processed and input.KeyCode == Enum.KeyCode.E then
		askCatapult()
	elseif not processed and input.KeyCode == Enum.KeyCode.L then
		toggleAuto()
	elseif not processed and input.KeyCode == Enum.KeyCode.M and not usingTouch() then
		mouse.on = not mouse.on
		if body then
			syncAim(body.CFrame.LookVector)
		end
		notice(if mouse.on then "УПРАВЛЕНИЕ: МЫШЬ" else "УПРАВЛЕНИЕ: КЛАВИШИ", 1.5)
		refreshHint()
	end
end)
UserInputService.InputChanged:Connect(function(input)
	if mouse.was and input.UserInputType == Enum.UserInputType.MouseMovement then
		mouse.yaw = wrap(mouse.yaw - input.Delta.X * Control.Sensitivity)
		mouse.pitch = math.clamp(mouse.pitch - input.Delta.Y * Control.Sensitivity, -Control.MaxAimPitch, Control.MaxAimPitch)
	end
end)

local function refreshInputMode()
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	touchRoot.Visible = touch
	hint.Visible = not touch
	catapultButton.Text = if touch then "НА КАТАПУЛЬТУ" else "НА КАТАПУЛЬТУ (E)"
	modeLabel.Visible = not touch
	-- fingers need taller buttons than the mouse
	catapultButton.Size = UDim2.fromScale(0.3, if touch then 0.17 else 0.1)
	catapultButton.Position = UDim2.fromScale(0.35, if touch then 0.68 else 0.72)
	autoButton.Size = UDim2.fromScale(0.28, if touch then 0.16 else 0.075)
	autoButton.Position = UDim2.fromScale(0.36, if touch then 0.7 else 0.79)
	modeLabel.Text = if mouse.on then "МЫШЬ · сменить: M" else "КЛАВИШИ · сменить: M"
	hint.Text = (if mouse.on then "Мышь: куда лететь · ЛКМ огонь" else "W/S нос вверх/вниз · A/D поворот · ЛКМ огонь") .. " · X/Z или колесо газ · Пробел форсаж · G шасси · L посадка"
end
refreshHint = refreshInputMode
refreshInputMode()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refreshInputMode)

-- ===== touch input tracking =====
local stickInput: InputObject? = nil
local throttleInput: InputObject? = nil

local function isPress(input: InputObject): boolean
	return input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1
end

local function updateStick(pos: Vector3)
	local center = stickBase.AbsolutePosition + stickBase.AbsoluteSize / 2
	local radius = stickBase.AbsoluteSize.X / 2
	local offset = Vector2.new(pos.X, pos.Y) - center
	if offset.Magnitude > radius then
		offset = offset.Unit * radius
	end
	touchStick = offset / radius -- x: right = +, y: down = + (pull back)
	knob.Position = UDim2.new(0.5, offset.X, 0.5, offset.Y)
end

local function resetStick()
	stickInput = nil
	touchStick = Vector2.zero
	knob.Position = UDim2.fromScale(0.5, 0.5)
end

local function updateThrottle(pos: Vector3)
	local top = throttleBar.AbsolutePosition.Y
	local h = throttleBar.AbsoluteSize.Y
	throttle = math.clamp(1 - (pos.Y - top) / h, 0, 1)
end

stickBase.InputBegan:Connect(function(input)
	if isPress(input) and not stickInput then
		stickInput = input
		updateStick(input.Position)
	end
end)
throttleBar.InputBegan:Connect(function(input)
	if isPress(input) and not throttleInput then
		throttleInput = input
		updateThrottle(input.Position)
	end
end)
abButton.InputBegan:Connect(function(input)
	if isPress(input) then
		touchAfterburner = true
	end
end)
for _, pair in ipairs({ { thrUpButton, 1 }, { thrDownButton, -1 } }) do
	local b, dir = pair[1] :: TextButton, pair[2] :: number
	b.InputBegan:Connect(function(input)
		if isPress(input) then
			touchThrottle = dir
			throttle = math.clamp(throttle + dir * 0.05, 0, 1) -- a short tap still moves it
		end
	end)
	b.InputEnded:Connect(function(input)
		if isPress(input) and touchThrottle == dir then
			touchThrottle = 0
		end
	end)
end
-- mouse wheel: 10% per notch
UserInputService.InputChanged:Connect(function(input, processed)
	if not processed and gui.Enabled and input.UserInputType == Enum.UserInputType.MouseWheel and not usingTouch() then
		throttle = math.clamp(throttle + (if input.Position.Z > 0 then 0.1 else -0.1), 0, 1)
	end
end)
abButton.InputEnded:Connect(function(input)
	if isPress(input) then
		touchAfterburner = false
	end
end)

UserInputService.InputChanged:Connect(function(input)
	local mouseMove = input.UserInputType == Enum.UserInputType.MouseMovement
	if stickInput and (input == stickInput or (mouseMove and stickInput.UserInputType == Enum.UserInputType.MouseButton1)) then
		updateStick(input.Position)
	end
	if throttleInput and (input == throttleInput or (mouseMove and throttleInput.UserInputType == Enum.UserInputType.MouseButton1)) then
		updateThrottle(input.Position)
	end
end)
UserInputService.InputEnded:Connect(function(input)
	local mouseUp = input.UserInputType == Enum.UserInputType.MouseButton1
	if stickInput and (input == stickInput or (mouseUp and stickInput.UserInputType == Enum.UserInputType.MouseButton1)) then
		resetStick()
	end
	if throttleInput and (input == throttleInput or (mouseUp and throttleInput.UserInputType == Enum.UserInputType.MouseButton1)) then
		throttleInput = nil
	end
end)

-- ===== keyboard =====
local function key(k: Enum.KeyCode): boolean
	return UserInputService:IsKeyDown(k)
end

local function readControls(dt: number): (number, number, boolean)
	local x, y = touchStick.X, touchStick.Y
	if not UserInputService:GetFocusedTextBox() then
		if key(Enum.KeyCode.A) or key(Enum.KeyCode.Left) then x -= 1 end
		if key(Enum.KeyCode.D) or key(Enum.KeyCode.Right) then x += 1 end
		if key(Enum.KeyCode.S) or key(Enum.KeyCode.Down) then y += 1 end
		if key(Enum.KeyCode.W) or key(Enum.KeyCode.Up) then y -= 1 end
		if key(Enum.KeyCode.LeftShift) then throttle = math.min(1, throttle + Config.ThrottleRate * dt) end
		if key(Enum.KeyCode.LeftControl) then throttle = math.max(0, throttle - Config.ThrottleRate * dt) end
		if key(Enum.KeyCode.X) then throttle = math.min(1, throttle + Config.ThrottleRate * dt) end
		if key(Enum.KeyCode.Z) then throttle = math.max(0, throttle - Config.ThrottleRate * dt) end
	end
	if touchThrottle ~= 0 then
		throttle = math.clamp(throttle + touchThrottle * Config.ThrottleRate * dt, 0, 1)
	end
	brakeHeld = touchThrottle < 0 or (not UserInputService:GetFocusedTextBox() and (key(Enum.KeyCode.Z) or key(Enum.KeyCode.LeftControl)))
	if Config.InvertPitch then
		y = -y
	end
	local ab = touchAfterburner or key(Enum.KeyCode.Space)
	if RunService:IsStudio() then
		-- Studio-only test hook: set player attributes from the command bar
		local dbg = player:GetAttribute("DebugStick")
		if typeof(dbg) == "Vector2" then
			x += dbg.X
			y += dbg.Y
		end
		local dbgThrottle = player:GetAttribute("DebugThrottle")
		if typeof(dbgThrottle) == "number" then
			throttle = math.clamp(dbgThrottle, 0, 1)
		end
		if player:GetAttribute("DebugAfterburner") == true then
			ab = true
		end
	end
	return math.clamp(x, -1, 1), math.clamp(y, -1, 1), ab
end

-- ===== flight model =====
local function liftCoefficient(alpha: number): number
	local a = math.abs(alpha)
	local peak = Config.CLSlope * Config.StallAlpha
	local cl
	if a <= Config.StallAlpha then
		cl = Config.CLSlope * a
	else
		local t = math.clamp((a - Config.StallAlpha) / 0.2, 0, 1)
		cl = peak + (Config.CLPostStall - peak) * t
	end
	return cl * math.sign(alpha)
end

-- damaged jets respond slower and lose thrust
local function damageFactor(): number
	if not jet then
		return 1
	end
	local hp = jet:GetAttribute("Health")
	local maxHp = jet:GetAttribute("MaxHealth")
	if typeof(hp) ~= "number" or typeof(maxHp) ~= "number" or maxHp <= 0 then
		return 1
	end
	local m = CombatConfig.MinControlWhenDamaged
	return m + (1 - m) * math.clamp(hp / maxHp, 0, 1)
end

-- ===== ground =====
local probeParams = RaycastParams.new()
probeParams.FilterType = Enum.RaycastFilterType.Exclude

-- height of the ground under a point and its normal; the runway is known even when
-- its parts have not streamed in yet
local function probeGround(pos: Vector3): (number?, Vector3)
	local y: number? = nil
	local normal = Vector3.yAxis
	local hit = workspace:Raycast(pos, Vector3.new(0, -600, 0), probeParams)
	if hit and hit.Material ~= Enum.Material.Water then
		y = hit.Position.Y
		normal = hit.Normal
	end
	local l = RUNWAY:PointToObjectSpace(pos)
	if math.abs(l.X) < RUNWAY_WIDTH / 2 and math.abs(l.Z) < RUNWAY_LENGTH / 2 and l.Y > -8 and (not y or y < RUNWAY.Y) then
		y = RUNWAY.Y
		normal = Vector3.yAxis
	end
	return y, normal
end

local function crashNow()
	if not crashed then
		crashed = true
		CrashEvent:FireServer()
		if body then
			body.Anchored = true -- stop here at once; the server removes the jet a moment later
		end
	end
end

-- falling into the sea: the water stops the jet softly and it goes down; WaterFx shows the
-- splash, the server takes the jet away a few seconds later
local function sinkNow()
	local part, force, turn, model = body, aero, rates, jet
	if crashed or not part or not force or not turn or not model then
		return
	end
	crashed = true
	model:SetAttribute("Sinking", true)
	CrashEvent:FireServer("water")
	for _, f in ipairs(flames) do
		f.Transparency = 1
	end
	gui.Enabled = false
	force.Force = Vector3.new(0, workspace.Gravity * part.AssemblyMass, 0)
	local spin = part.AssemblyAngularVelocity * 0.4 + part.CFrame.RightVector * -0.25
	turn.Enabled = false
	local connection: RBXScriptConnection
	connection = RunService.PreSimulation:Connect(function(dt)
		if not part.Parent then
			connection:Disconnect()
			return
		end
		local rest = Vector3.new(0, -12, 0)
		part.AssemblyLinearVelocity = rest + (part.AssemblyLinearVelocity - rest) * math.exp(-dt * 4.2)
		spin *= math.exp(-dt * 0.8)
		part.AssemblyAngularVelocity = spin
	end)
end

-- wheels: support, brakes and side grip. Returns the extra acceleration.
local function groundForces(cf: CFrame, v: Vector3, accel: Vector3, dt: number): Vector3
	local y, normal = probeGround(cf.Position)
	local real = if y then cf.Position.Y - y else math.huge
	heightAboveGround = math.min(real, cf.Position.Y) -- the sea counts for the pilot, but not for the wheels
	local gap = real - Airfield.GearHeight
	local vn = v:Dot(normal)
	if not gearDown or gap > 1 or gap < -8 or normal.Y < 0.85 then
		if grounded then
			grounded = false
			airTime = 0
			climbAssist = v.Magnitude > Airfield.RotateSpeed * 0.8
			if launched then
				launched = false
				thrustBlend = 1
			end
		end
		airTime += dt
		thrustBlend = math.min(1, thrustBlend + Airfield.ThrustRecover * dt)
		if heightAboveGround > 160 then
			climbAssist = false
		end
		-- forgiving touchdown: a cushion of air slows down a fast descent over flat ground
		if gearDown and gap < 40 and vn < -20 and normal.Y > 0.95 then
			return normal * math.min((-vn - 20) * 3, 260)
		end
		return Vector3.zero
	end

	if not grounded then
		local bank = math.abs(math.atan2(-cf.RightVector.Y, cf.UpVector.Y))
		if airTime > 1 and (-vn > Airfield.MaxSink or bank > Airfield.MaxTouchBank or cf.LookVector.Y < -math.sin(Airfield.MaxTouchNoseDown)) then
			crashNow()
			return Vector3.zero
		end
		local deck = LANE and LANE:PointToObjectSpace(cf.Position)
		local onShip = deck and math.abs(deck.X) < Airfield.DeckHalfX and math.abs(deck.Z) < Airfield.DeckHalfZ
		if airTime > 4 and not onShip then
			notice(if -vn < 22 then "ОТЛИЧНАЯ ПОСАДКА! УБЕРИ ГАЗ" else "ПОСАДКА! УБЕРИ ГАЗ", 3)
		end
		grounded = true
	end
	airTime = 0
	thrustBlend = Airfield.GroundThrust
	climbAssist = false

	local fade = 1 - math.clamp(gap, 0, 1)
	local support = math.max(0, workspace.Gravity - accel.Y) * fade + Airfield.SpringK * math.max(-gap, 0) - Airfield.SpringDamp * vn * fade
	local out = normal * math.clamp(support, 0, 1200)
	local flat = v - normal * vn
	local speed = flat.Magnitude
	local right = cf.RightVector
	out -= right * flat:Dot(right) * 5
	if speed > 2 then
		local brake = if throttle < 0.03 then Airfield.Brake else Airfield.RollDrag
		out -= flat.Unit * math.min(brake, speed / math.max(dt, 1 / 240) * 0.5)
	elseif throttle < 0.03 then
		out -= flat * 6
	end
	return out
end

-- rotation rates for a wanted turn: the bank, the angle of attack and the turning of the
-- nose together with the path are computed at once, so turns are quick and level
local function steer(cf: CFrame, v: Vector3, alpha: number, beta: number, yawRate: number, climbRate: number, maxBank: number): (number, number, number)
	local speed = math.max(v.Magnitude, 60)
	local dir = if v.Magnitude > 1 then v.Unit else cf.LookVector
	local side = dir:Cross(Vector3.yAxis)
	side = if side.Magnitude > 0.1 then side.Unit else cf.RightVector
	local up = side:Cross(dir)
	local g = workspace.Gravity * up.Y
	local perAlpha = Config.LiftK * speed * speed * Config.CLSlope
	local maxLift = perAlpha * Config.StallAlpha * 0.8
	local vertical = math.min(math.max(speed * climbRate + g, 0.2 * workspace.Gravity), maxLift * 0.96)
	local lateral = math.sqrt(math.max(maxLift ^ 2 - vertical ^ 2, 0))
	lateral = math.clamp(speed * yawRate, -lateral, lateral)
	local target = math.clamp(math.atan2(lateral, vertical), -maxBank, maxBank)
	local bank = math.atan2(-cf.RightVector:Dot(up), cf.UpVector:Dot(up))
	local lift = math.min(vertical / math.cos(target), maxLift) * math.max(0.2, math.cos(target - bank))
	local roll = -math.clamp(Config.BankK * wrap(target - bank), -Config.MaxRollRate, Config.MaxRollRate)
	local pitch = (lift - g * math.cos(bank)) / speed - Config.AlignK * (alpha - lift / perAlpha)
	local yaw = -g * math.sin(bank) / speed - Config.YawAlignK * beta
	return pitch, roll, yaw
end

-- ===== automatic landing =====
-- the best landing place around: nearest start of a final approach
local function findLanding(pos: Vector3): Auto?
	local best: Auto?, bestCost = nil, math.huge
	for i, site in ipairs(SITES) do
		for turn = 0, if site.twoWay then 1 else 0 do
			local frame = site.cf * CFrame.Angles(0, turn * math.pi, 0)
			local l = frame:PointToObjectSpace(pos)
			local reach = Vector3.new(l.X, 0, l.Z - site.touch).Magnitude
			local cost = Vector3.new(l.X, 0, l.Z - site.touch - Control.EntryDist).Magnitude
			if reach < Control.AutoRange and cost < bestCost then
				bestCost = cost
				best = { frame = frame, touch = site.touch, title = if i == 1 then "АЭРОДРОМ" else "АВИАНОСЕЦ", ship = i > 1, phase = "join", since = os.clock(), side = if l.X > 0 then 1 else -1 }
			end
		end
	end
	return best
end

local function stopAuto(text: string?)
	if auto then
		auto = nil
		if not grounded then
			throttle = math.max(throttle, Config.StartThrottle) -- do not leave the pilot slow and low
		end
		if body then
			syncAim(body.CFrame.LookVector)
		end
		if text then
			notice(text, 2)
		end
	end
end

toggleAuto = function()
	if auto then
		stopAuto("АВТОПОСАДКА ВЫКЛЮЧЕНА")
	elseif body and not grounded and not crashed and not catapult then
		auto = findLanding(body.Position)
		if auto then
			notice(`АВТОПОСАДКА: {auto.title}`, 2.5)
		end
	end
end

-- wanted turn and climb rates; also moves the throttle and the gear
local function fly(a: Auto, cf: CFrame, v: Vector3): (number, number)
	local pos = cf.Position
	local speed = math.max(v.Magnitude, 1)
	local l = a.frame:PointToObjectSpace(pos)
	local dist = l.Z - a.touch
	local slope = math.tan(Airfield.GlideSlope)
	local gamma = math.asin(math.clamp(v.Y / speed, -1, 1))
	local heading = math.atan2(v.X, -v.Z)
	local goal: Vector3 -- flat direction to fly
	local wantGamma, wantSpeed, gain = 0, Control.JoinSpeed, 2
	local flatLook = a.frame.LookVector

	if a.phase == "join" then
		-- stay beside the centre line so that the last turn ends exactly on it
		local beside = Control.TurnRadius * (1 - v:Dot(flatLook) / speed)
		local entry = (a.frame * CFrame.new(a.side * beside, 0, a.touch + Control.EntryDist)).Position
		goal = Vector3.new(entry.X - pos.X, 0, entry.Z - pos.Z)
		local aligned = v:Dot(flatLook) / speed
		if goal.Magnitude < 400 or (dist > 1000 and dist < 4500 and math.abs(l.X) < dist * 0.2 and aligned > 0.7) then
			a.phase = "final"
		end
		-- keep above the ground ahead
		local height = a.frame.Y + Control.EntryDist * slope + 30
		for _, t in ipairs({ 0, 0.8, 1.8, 3 }) do
			local hit = workspace:Raycast(Vector3.new(pos.X + v.X * t, 3000, pos.Z + v.Z * t), Vector3.new(0, -3100, 0), probeParams)
			if hit then
				height = math.max(height, hit.Position.Y + Control.Clearance)
			end
		end
		wantGamma = math.clamp((height - pos.Y) / 420, -0.5, 0.55)
	elseif a.phase == "around" then
		goal = flatLook
		wantGamma = 0.24
		wantSpeed = 600
		if l.Y > 200 and os.clock() - a.since > 2 then
			a.phase = "join"
		end
	else
		local ahead = math.max(420, speed * 1.7)
		local point = (a.frame * CFrame.new(0, 0, l.Z - ahead)).Position
		goal = Vector3.new(point.X - pos.X, 0, point.Z - pos.Z)
		local height = l.Y - Airfield.GearHeight
		local path = math.max(dist, 0) * slope
		local sink = (path - height) * 0.7 - (if dist > 0 then speed * slope else 14)
		if not a.ship and height < 22 then
			sink = -9
		end
		wantGamma = math.clamp(sink / speed, if dist > 900 then -0.42 else -0.26, 0.2)
		gain = 3
		wantSpeed = math.clamp(Control.TouchSpeed + (dist - 300) * Control.SlowDown, Control.TouchSpeed, Control.JoinSpeed)
		if dist < 3200 and speed < 430 and not gearDown then
			gearManualAt = -100
			setGear(true)
		end
		if dist < 600 and dist > -100 and height > 6 and (math.abs(l.X) > (if a.ship then 28 else 45) or math.abs(height - path) > 45) then
			a.phase = "around"
			a.since = os.clock()
			notice("УХОЖУ НА ВТОРОЙ КРУГ", 2)
		end
	end
	throttle = math.clamp(0.32 + (wantSpeed - speed) * 0.012, 0, 1)
	airbrake = math.clamp((speed - wantSpeed - 8) * 4, 0, Control.Airbrake)
	local turn = wrap(math.atan2(goal.X, -goal.Z) - heading)
	return math.clamp(turn * 2.2, -1.6, 1.6), math.clamp((wantGamma - gamma) * gain, -0.6, 0.7)
end

-- on the wheels: keep to the centre line and brake; returns the stick
local function rollOut(a: Auto, cf: CFrame, v: Vector3): (number, number)
	local l = a.frame:PointToObjectSpace(cf.Position)
	local lv = a.frame:VectorToObjectSpace(v)
	if a.phase == "around" or (a.ship and not arrest and v.Magnitude > 60 and l.Z < Airfield.WireZ[#Airfield.WireZ] - Airfield.HookBack) then
		if a.phase ~= "around" then -- missed all the wires
			a.phase = "around"
			a.since = os.clock()
		end
		throttle = 1
		return math.clamp(-l.X * 0.01 - lv.X * 0.02, -0.3, 0.3), 1
	end
	throttle = 0
	if v.Magnitude < 3 and not arrest then
		stopAuto("ПОСАДКА ВЫПОЛНЕНА")
	end
	return math.clamp(-l.X * 0.01 - lv.X * 0.02, -0.3, 0.3), 0
end

-- guidance to the nearest landing place (either end of the runway or the carrier);
-- nil when the jet is not on an approach
local function approach(pos: Vector3, v: Vector3): (number?, number, number, Site, number)
	local bestDist: number?, bestAbove, bestSide, bestSite, bestHeight = nil, 0, 0, SITES[1], 0
	if v.Magnitude < 60 then
		return nil, 0, 0, bestSite, 0
	end
	for _, site in ipairs(SITES) do
		local l = site.cf:PointToObjectSpace(pos)
		local dir = site.cf:VectorToObjectSpace(v)
		local along = if dir.Z < 0 or not site.twoWay then 1 else -1 -- 1: landing towards -z
		local dist = l.Z * along - site.touch
		if l.Y < 1100 and -dir.Z * along / v.Magnitude > 0.86 and dist > 0 and dist < Airfield.GuideRange and math.abs(l.X) < 250 + dist * 0.35 and dist < (bestDist or math.huge) then
			bestDist = dist
			bestAbove = l.Y - Airfield.GearHeight - dist * math.tan(Airfield.GlideSlope)
			bestSide = l.X * along -- + = right of the centre line
			bestSite = site
			bestHeight = l.Y
		end
	end
	return bestDist, bestAbove, bestSide, bestSite, bestHeight
end

-- catapult: holds the jet, waits for full throttle, then pulls it to the bow
local function catapultForces(cf: CFrame, v: Vector3, accel: Vector3): Vector3
	local c = catapult
	if not c then
		return accel
	end
	local l = c.cf:PointToObjectSpace(cf.Position)
	local lv = c.cf:VectorToObjectSpace(v)
	local now = os.clock()
	local want
	if c.state == "run" then
		if -l.Z >= c.length then
			catapult = nil
			launched = true
			return accel
		end
		want = Vector3.new(-30 * l.X - 10 * lv.X, 0, -Airfield.CatapultEndSpeed ^ 2 / (2 * c.length))
	else
		if c.state == "hold" and throttle >= 0.9 then
			c.state = "count"
			c.at = now
		elseif c.state == "count" then
			if throttle < 0.5 then
				c.state = "hold"
			elseif now - c.at > Airfield.CatapultCountdown then
				c.state = "run"
				notice("ПУСК!", 1.5)
			end
		end
		want = Vector3.new(-30 * l.X - 10 * lv.X, 0, -30 * l.Z - 10 * lv.Z)
	end
	want = c.cf:VectorToWorldSpace(want)
	return Vector3.new(want.X, accel.Y, want.Z)
end

-- arresting wires: the hook catches one when the wheels are (almost) on the deck
local function arrestForces(cf: CFrame, v: Vector3, accel: Vector3): Vector3
	if not LANE then
		return accel
	end
	local a: any = arrest
	if not a then
		local l = LANE:PointToObjectSpace(cf.Position)
		local hookZ = l.Z + Airfield.HookBack
		local last = lastHookZ
		lastHookZ = hookZ
		local forward = -LANE:VectorToObjectSpace(v).Z
		if not last or not gearDown or catapult or forward < 70 or forward < v.Magnitude * 0.9
			or math.abs(l.X) > Airfield.WireHalfX or l.Y < 2 or l.Y > Airfield.GearHeight + Airfield.HookReach then
			return accel
		end
		for i, z in ipairs(Airfield.WireZ) do
			if last > z and hookZ <= z then
				a = { decel = math.clamp(v.Magnitude ^ 2 / (2 * Airfield.ArrestDistance), 60, 280) }
				arrest = a
				throttle = 0
				notice(`ЗАЦЕП! ТРОС {i}`, 2.5)
				break
			end
		end
		if not a then
			return accel
		end
	end
	throttle = 0
	local flat = Vector3.new(v.X, 0, v.Z)
	local speed = flat.Magnitude
	if speed > 6 then
		flat = -flat.Unit * a.decel
	else
		flat = -flat * 10
		local now = os.clock()
		local since = a.stoppedAt or now
		a.stoppedAt = since
		if now - since > 0.8 then
			arrest = nil
			lastHookZ = nil
		end
	end
	-- the wire pulls the jet down to the deck, but the wheels still carry it
	return Vector3.new(flat.X, if grounded then accel.Y else math.min(accel.Y, 60), flat.Z)
end

local function step(dt: number)
	if not (body and aero and rates) or crashed or not body.Parent then
		return
	end
	local cf = body.CFrame
	local v = body.AssemblyLinearVelocity
	local speed = v.Magnitude
	local lv = cf:VectorToObjectSpace(v)
	local alpha, beta = 0, 0
	if speed > 1 then
		alpha = math.atan2(-lv.Y, -lv.Z)
		beta = math.atan2(lv.X, -lv.Z)
	end
	lastAlpha = alpha

	local stickX, stickY, afterburner = readControls(dt)
	local manual = math.abs(stickX) > 0.05 or math.abs(stickY) > 0.05
	if auto and manual then
		stopAuto("АВТОПОСАДКА ВЫКЛЮЧЕНА")
	end
	local turnRate: number?, climbRate = nil, 0
	airbrake = 0
	if auto then
		afterburner = false
		if grounded then
			stickX, stickY = rollOut(auto, cf, v)
		else
			turnRate, climbRate = fly(auto, cf, v)
		end
	elseif manual or catapult or arrest then
		syncAim(cf.LookVector)
	elseif mouse.was then
		local aim = aimVector()
		if grounded then
			stickX = math.clamp(wrap(math.atan2(aim.X, -aim.Z) - math.atan2(cf.LookVector.X, -cf.LookVector.Z)) * 2.5, -1, 1)
			stickY = if mouse.pitch > 0.06 then 1 else 0
		else
			if climbAssist then
				climbAssist = false
				mouse.pitch = math.max(mouse.pitch, 0.17)
				aim = aimVector()
			end
			-- bullets, not the nose, go to the circle
			local gun = (cf.LookVector * CombatConfig.BulletSpeed + v).Unit
			local turn = wrap(math.atan2(aim.X, -aim.Z) - math.atan2(gun.X, -gun.Z))
			turnRate = math.clamp(turn * Control.AimGain, -Control.MaxTurnRate, Control.MaxTurnRate)
			climbRate = math.clamp((mouse.pitch - math.asin(gun.Y)) * Control.AimGain, -Control.MaxDiveRate, Control.MaxClimbRate)
		end
	end

	-- air brake: the pilot keeps holding "less throttle" at zero
	if not auto and brakeHeld and throttle <= 0.001 and not grounded then
		airbrake = Control.Airbrake * 0.7
	end

	-- forces (as accelerations, multiplied by mass below)
	local q = speed * speed
	local cl = liftCoefficient(alpha)
	local damage = damageFactor()
	local thrust = Config.MaxThrustAccel * throttle * (afterburner and Config.AfterburnerMult or 1) * damage * thrustBlend
	local accel = cf.LookVector * thrust
	if speed > 1 then
		local vUnit = v / speed
		local liftDir = cf.RightVector:Cross(vUnit)
		if liftDir.Magnitude > 1e-3 then
			accel += liftDir.Unit * (Config.LiftK * q * cl)
		end
		accel -= vUnit * (Config.DragK * q * (Config.CD0 + Config.InducedK * cl * cl))
		accel += cf.RightVector * (-lv.X * Config.SideDamp)
		accel -= vUnit * airbrake
	end
	accel += groundForces(cf, v, accel, dt)
	if cf.Position.Y < 1 then
		sinkNow() -- the sea
	end
	if crashed then
		return
	end
	accel = catapultForces(cf, v, accel)
	accel = arrestForces(cf, v, accel)
	aero.Force = accel * body.AssemblyMass

	-- automatic landing gear (the pilot's own command wins for 12 seconds)
	if os.clock() - gearManualAt > 12 and not grounded then
		if gearDown then
			local dist = approach(cf.Position, v)
			if airTime > 1.5 and heightAboveGround > Airfield.AutoGearUpHeight and (not dist or dist > 3200) then
				setGear(false)
			end
		else
			local dist, _, _, _, height = approach(cf.Position, v)
			if dist and dist < 2800 and math.min(heightAboveGround, height) < 480 and speed < 330 then
				setGear(true)
			end
		end
	end

	-- fly-by-wire rotation rates (pitch about X, yaw about Y, roll about Z)
	local eff = math.clamp((speed - Config.MinControlSpeed) / (Config.FullControlSpeed - Config.MinControlSpeed), 0.3, 1) * damage
	-- bank angle: + = right wing down, full -180..180 range
	local bank = math.atan2(-cf.RightVector.Y, cf.UpVector.Y)
	local upY = cf.UpVector.Y

	-- 1g trim, and in a bank the extra lift needed for a level turn
	local trimAlpha = 0
	if speed > 30 then
		local limit = Config.StallAlpha * 0.8
		local needed = if upY > 0 then workspace.Gravity / math.max(upY, 0.35)
			elseif stickY > 0.05 then 0 -- pulling through upside down: don't fight the pilot
			else workspace.Gravity * upY
		trimAlpha = needed / (Config.LiftK * q * Config.CLSlope)
		-- phone assist: with the stick centred, hold altitude (also in banked turns)
		if Config.BankCommand and math.abs(stickY) < 0.05 and upY > 0.3 then
			local gamma = math.asin(math.clamp(v.Y / speed, -1, 1))
			local wanted = if climbAssist then 0.16 else 0
			trimAlpha += Config.PathHoldK * (wanted - gamma) / math.max(upY, 0.35)
		end
		trimAlpha = math.clamp(trimAlpha, -limit, limit)
	end
	local pitch = stickY * Config.MaxPitchRate * eff - Config.AlignK * (alpha - trimAlpha)

	local roll
	-- bank command is off near vertical and while pulling through a loop upside down
	local aerobatic = math.abs(cf.LookVector.Y) > 0.85 or (stickY > 0.3 and upY < 0)
	if Config.BankCommand and not aerobatic then
		local targetBank = stickX * Config.MaxBank
		local err = targetBank - bank
		roll = -math.clamp(Config.BankK * err, -Config.MaxRollRate, Config.MaxRollRate) * math.max(eff, 0.4)
	else
		roll = -stickX * Config.MaxRollRate * eff
	end
	local yaw = -Config.YawAlignK * beta
	if turnRate then
		pitch, roll, yaw = steer(cf, v, alpha, beta, turnRate, climbRate, if auto then Control.AutoBank else Control.MaxBank)
		pitch, roll = pitch * damage, roll * math.max(eff, 0.4)
	elseif Config.BankCommand and not aerobatic and math.abs(stickY) < 0.05 and upY > 0.3 and speed > 30 then
		-- keys or touch stick: the bank is given, the jet turns level (or climbs after take-off)
		local gamma = math.asin(math.clamp(v.Y / speed, -1, 1))
		local rate = workspace.Gravity * math.tan(stickX * Config.MaxBank) / speed
		pitch, roll, yaw = steer(cf, v, alpha, beta, rate, math.clamp(((if climbAssist then 0.16 else 0) - gamma) * 1.5, -0.4, 0.4), Config.MaxBank)
		pitch, roll = pitch * damage, roll * math.max(eff, 0.4)
	elseif upY > 0.35 then -- pulling in a turn: the nose turns together with the path
		pitch += math.min(workspace.Gravity / upY - workspace.Gravity * upY, 400) / math.max(speed, 60)
	end
	if grounded then
		-- on the wheels: steer with the stick, keep level, lift the nose when fast enough
		local nose = math.asin(math.clamp(cf.LookVector.Y, -1, 1))
		local wantedNose = 0
		if speed > Airfield.RotateSpeed and stickY > 0.05 then
			wantedNose = stickY * Airfield.MaxRotate
		end
		if speed > Airfield.AutoRotateSpeed and throttle > 0.3 then
			wantedNose = math.max(wantedNose, Airfield.MaxRotate * 0.85)
		end
		if catapult or arrest then
			wantedNose = 0
		end
		pitch = math.clamp((wantedNose - nose) * 3.5, -0.6, 0.6)
		roll = math.clamp(bank * 5, -2, 2)
		yaw = -stickX * Airfield.SteerRate * math.clamp(speed / 25, 0, 1) * (1 - 0.8 * math.clamp(speed / 200, 0, 1))
		if catapult then -- along the track
			local look = catapult.cf:VectorToObjectSpace(cf.LookVector)
			yaw = math.atan2(look.X, -look.Z) * 5
		elseif arrest then
			yaw = 0
		end
	end
	rates.AngularVelocity = Vector3.new(pitch, yaw, roll)

	for _, f in ipairs(flames) do
		f.Transparency = afterburner and 0.25 or 1
	end
	if jet then -- heard by JetSounds, only on this client
		jet:SetAttribute("Throttle", math.round(throttle * 50) / 50)
		jet:SetAttribute("Afterburner", afterburner)
		jet:SetAttribute("Gear", gearDown)
		jet:SetAttribute("Ground", grounded)
		jet:SetAttribute("Brake", airbrake > 0 and not auto)
		jet:SetAttribute("Catapult", catapult ~= nil and catapult.state == "run")
		jet:SetAttribute("Wire", arrest ~= nil)
		jet:SetAttribute("Stall", not grounded and airTime > 2 and (math.abs(lastAlpha) > Config.StallAlpha or speed < Config.StallWarnSpeed))
	end
end

-- ===== camera & HUD =====
-- camera shake: very high speed, afterburner, and hits (the jet's Health going down)
local shakeHit, shakeStall, shakeLow, lastHealth = 0, 0, 0, nil :: number?
local function shake(dt: number, speed: number): CFrame
	local amp = 0
	if not grounded then
		amp = math.clamp((speed - 430) / 220, 0, 1) * 0.35
		if flames[1] and flames[1].Transparency < 1 then
			amp += 0.3
		end
	end
	-- without speed the air tears off the wings and the whole jet trembles
	local stalled = not gearDown and jet ~= nil and jet:GetAttribute("Stall") == true
	shakeStall += ((if stalled then 1 else 0) - shakeStall) * (1 - math.exp(-dt * 4))
	amp += shakeStall * 0.9
	-- the ground is straight ahead (JetSounds looks for it): a light tremble instead of an alarm
	shakeLow += ((if player:GetAttribute("GroundAhead") then 1 else 0) - shakeLow) * (1 - math.exp(-dt * 6))
	amp += shakeLow * 0.6
	local h = jet and jet:GetAttribute("Health")
	if typeof(h) == "number" then
		if lastHealth and h < lastHealth - 0.5 then
			shakeHit = 1
		end
		lastHealth = h
	end
	shakeHit = math.max(0, shakeHit - dt * 2.2)
	amp += shakeHit * shakeHit * 2.2
	if amp <= 0.001 then
		return CFrame.identity
	end
	local t = os.clock() * 17
	local r = math.rad(amp)
	return CFrame.Angles(math.noise(t, 0.3) * r, math.noise(t, 7.1) * r, math.noise(t, 13.7) * r * 0.6)
end

local HUD_EVERY = 1 / 12 -- seconds; laying out text on every frame slows phones down
local hudAt = 0
local function render(dt: number)
	if not body or not body.Parent then
		return
	end
	local cf = body.CFrame
	local speed = body.AssemblyLinearVelocity.Magnitude
	-- the mouse is free in menus and while the jet stands still (to press the buttons)
	local steering = mouse.on and not usingTouch() and not crashed and not (grounded and speed < 6)
	if steering and not mouse.was then
		syncAim(cf.LookVector)
	end
	mouse.was = steering
	UserInputService.MouseBehavior = if steering then Enum.MouseBehavior.LockCenter else Enum.MouseBehavior.Default
	UserInputService.MouseIconEnabled = not steering
	if RunService:IsStudio() then
		local dbg = player:GetAttribute("DebugAim")
		if typeof(dbg) == "Vector2" then
			mouse.yaw, mouse.pitch = dbg.X, dbg.Y
		end
	end
	local k = 1 - math.exp(-dt * 14)
	local dir = (mouse.camDir or cf.LookVector) :: Vector3
	if steering and not auto then
		-- the camera looks where the pilot looks, the horizon stays level
		dir = dir:Lerp(aimVector(), 1 - math.exp(-dt * 11))
		dir = if dir.Magnitude > 0.05 then dir.Unit else aimVector()
		local target = cf.Position - dir * 31 + Vector3.new(0, 8, 0)
		local off = target - cf.Position
		camOffset = camOffset and camOffset:Lerp(off, k) or off
		camPos = cf.Position + (camOffset :: Vector3)
		camera.CFrame = CFrame.lookAt(camPos :: Vector3, cf.Position + dir * 90 + Vector3.new(0, 5, 0))
		mouse.camDir = dir
		local point, visible = camera:WorldToScreenPoint(cf.Position + aimVector() * 1000)
		aimRing.Visible = visible and not grounded
		aimRing.Position = UDim2.fromOffset(point.X, point.Y)
	else
		aimRing.Visible = false
		mouse.camDir = cf.LookVector
		local target = (cf * CFrame.new(0, 7, 30)).Position
		local off = target - cf.Position
		camOffset = camOffset and camOffset:Lerp(off, k) or off
		camPos = cf.Position + (camOffset :: Vector3)
		local lookAt = cf.Position + cf.LookVector * 80 + cf.UpVector * 4
		camera.CFrame = CFrame.lookAt(camPos :: Vector3, lookAt, cf.UpVector)
	end
	camera.CFrame *= shake(dt, speed)
	camera.FieldOfView = 70 + math.clamp(speed / 550, 0, 1) * 18

	if os.clock() < hudAt then
		return
	end
	hudAt = os.clock() + HUD_EVERY
	speedLabel.Text = `{math.floor(speed * Config.SpeedDisplayFactor)} км/ч`
	altLabel.Text = `{math.floor(cf.Position.Y)} м`
	thrLabel.Text = if airbrake > 0 and not auto then "ТОРМОЗ" else `ГАЗ {math.floor(throttle * 100)}%`
	throttleFill.Size = UDim2.fromScale(1, throttle)
	stallLabel.Visible = not grounded and airTime > 2 and (math.abs(lastAlpha) > Config.StallAlpha or speed < Config.StallWarnSpeed)
	gearLabel.Visible = gearDown
	local onDeck = grounded and jet ~= nil and jet:GetAttribute("OnCarrier") == true
	catapultButton.Visible = onDeck and speed < 6 and not catapult and not arrest
	local place = if grounded or catapult then nil else (auto or findLanding(cf.Position))
	autoButton.Visible = place ~= nil and airTime > 3
	if place then
		autoButton.Text = (if auto then "ОТМЕНИТЬ ПОСАДКУ" else `АВТОПОСАДКА: {place.title}`) .. (if usingTouch() then "" else " (L)")
	end
	local guide = ""
	if os.clock() < noticeUntil then
		guide = noticeText
	elseif grounded then
		local hp = jet and jet:GetAttribute("Health")
		local maxHp = jet and jet:GetAttribute("MaxHealth")
		if catapult then
			guide = if catapult.state == "hold" then "ДАЙ ПОЛНЫЙ ГАЗ ДЛЯ ПУСКА" elseif catapult.state == "count" then "ПРИГОТОВЬСЯ..." else "ПУСК!"
		elseif arrest then
			guide = "ТОРМОЖЕНИЕ"
		elseif onDeck and speed > 60 and LANE and LANE:PointToObjectSpace(cf.Position).Z < Airfield.WireZ[#Airfield.WireZ] - Airfield.HookBack then
			guide = "МИМО ТРОСОВ! ПОЛНЫЙ ГАЗ"
		elseif speed < 6 and typeof(hp) == "number" and typeof(maxHp) == "number" and hp < maxHp then
			guide = `РЕМОНТ {math.floor(hp / maxHp * 100)}%`
		elseif onDeck then
			guide = "ВСТАНЬ НА КАТАПУЛЬТУ"
		elseif throttle < 0.03 then
			guide = if speed < 6 then "ДОБАВЬ ГАЗ ДЛЯ ВЗЛЁТА" else "ТОРМОЖЕНИЕ"
		elseif speed < Airfield.RotateSpeed then
			guide = "РАЗБЕГ"
		else
			guide = "ТЯНИ НОС ВВЕРХ"
		end
	elseif auto then
		guide = if auto.phase == "final" then "АВТОПОСАДКА: СНИЖЕНИЕ" elseif auto.phase == "around" then "АВТОПОСАДКА: ВТОРОЙ КРУГ" else "АВТОПОСАДКА: ЗАХОД НА ПОЛОСУ"
	elseif airTime > 6 then
		local dist, above, side, site = approach(cf.Position, body.AssemblyLinearVelocity)
		if dist then
			local words = { `{site.title} {math.floor(dist / 10) * 10} м` }
			local tolY, tolX = 15 + dist * 0.025, 18 + dist * 0.03
			if above > tolY then
				table.insert(words, "▼ НИЖЕ")
			elseif above < -tolY then
				table.insert(words, "▲ ВЫШЕ")
			end
			if side > tolX then
				table.insert(words, "◀ ЛЕВЕЕ")
			elseif side < -tolX then
				table.insert(words, "ПРАВЕЕ ▶")
			end
			if speed > Airfield.MaxLandingSpeed and dist < 4000 then
				table.insert(words, "СБАВЬ ГАЗ")
			elseif speed < 155 then
				table.insert(words, "ДОБАВЬ ГАЗ")
			end
			if #words == 1 then
				table.insert(words, "КУРС ВЕРНЫЙ")
			end
			guide = table.concat(words, " · ")
		end
	end
	guideLabel.Text = guide
	guideLabel.Visible = guide ~= ""
	local deadline = jet and jet:GetAttribute("OutOfBoundsDeadline")
	if typeof(deadline) == "number" then
		local left = math.max(0, math.ceil(deadline - workspace:GetServerTimeNow()))
		boundsLabel.Text = `ВЕРНИТЕСЬ В ЗОНУ БОЯ: {left}`
		boundsLabel.Visible = true
	else
		boundsLabel.Visible = false
	end
end

-- ===== binding to the jet =====
local function unbind()
	for _, c in ipairs(jetConnections) do
		c:Disconnect()
	end
	table.clear(jetConnections)
	jet, body, aero, rates = nil, nil, nil, nil
	table.clear(flames)
	table.clear(gearParts)
	catapult, arrest, lastHookZ, launched = nil, nil, nil, false
	catapultButton.Visible = false
	auto = nil
	mouse.was, mouse.camDir = false, nil
	autoButton.Visible, aimRing.Visible = false, false
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	UserInputService.MouseIconEnabled = true
	camPos = nil
	camOffset = nil
	gui.Enabled = false
	camera.CameraType = Enum.CameraType.Custom
	camera.FieldOfView = 70
	RunService:UnbindFromRenderStep("JetCamera")
end

local function bind(model: Model)
	unbind()
	local primary = model.PrimaryPart or model:WaitForChild("Body") :: BasePart
	jet = model
	body = primary
	aero = primary:WaitForChild("Aero") :: VectorForce
	rates = primary:WaitForChild("Rates") :: AngularVelocity
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("BasePart") then
			if d.Name == "Flame" then
				table.insert(flames, d)
			elseif d:GetAttribute("GearPart") then
				table.insert(gearParts, d)
			end
		end
	end
	probeParams.FilterDescendantsInstances = { model, player.Character :: Instance, workspace:WaitForChild("Bots") }
	local onGround = model:GetAttribute("GroundStart") == true
	grounded = onGround
	airTime = 0
	climbAssist = false
	gearManualAt = -100
	thrustBlend = if onGround then Airfield.GroundThrust else 1
	throttle = if onGround then 0 else Config.StartThrottle
	setGear(onGround)
	crashed = false
	resetStick()

	-- carrier: stand on the catapult at the start and whenever the server offers one
	local function takeCatapult()
		local place = model:GetAttribute("Catapult")
		local length = model:GetAttribute("CatapultLength")
		if typeof(place) ~= "CFrame" or typeof(length) ~= "number" or crashed then
			return
		end
		model:PivotTo(place)
		primary.AssemblyLinearVelocity = Vector3.zero
		primary.AssemblyAngularVelocity = Vector3.zero
		throttle = 0
		throttleInput = nil
		grounded = true
		arrest, lastHookZ, launched = nil, nil, false
		setGear(true)
		camPos = nil
		camOffset = nil
		catapult = { cf = place, length = length, state = "hold", at = 0 }
	end
	takeCatapult()
	table.insert(jetConnections, model:GetAttributeChangedSignal("CatapultId"):Connect(takeCatapult))

	for _, p in ipairs(model:GetDescendants()) do
		if p:IsA("BasePart") and p.CanCollide then
			table.insert(jetConnections, p.Touched:Connect(function(hit)
				if crashed or not jet then return end
				if hit:IsDescendantOf(jet) then return end
				local character = player.Character
				if character and hit:IsDescendantOf(character) then return end
				if not hit.CanCollide then return end
				local b = body
				if b and gearDown then
					-- the wheels carry the jet: scraping the ground upright or a slow bump is no crash
					local ground = hit:IsA("Terrain") or (hit.Parent ~= nil and hit.Parent.Name == "Ground" and hit:IsDescendantOf(airport))
						or (hit.Name == "Deck" and carrier ~= nil and hit:IsDescendantOf(carrier))
					if ground and b.CFrame.UpVector.Y > 0.85 and heightAboveGround < Airfield.GearHeight + 4 then return end
					if grounded and b.AssemblyLinearVelocity.Magnitude < 18 then return end
				end
				crashNow()
			end))
		end
	end

	gui.Enabled = true
	camera.CameraType = Enum.CameraType.Scriptable
	RunService:BindToRenderStep("JetCamera", Enum.RenderPriority.Camera.Value + 1, render)
end

RunService.PreSimulation:Connect(step)

local function onCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
	local function check()
		local seatPart = humanoid.SeatPart
		local model = seatPart and seatPart.Parent
		if model and model:IsA("Model") and model.Name:sub(1, 4) == "Jet_" then
			bind(model)
		else
			unbind()
		end
	end
	humanoid:GetPropertyChangedSignal("SeatPart"):Connect(check)
	check()
	character.AncestryChanged:Connect(function()
		if not character.Parent then
			unbind()
		end
	end)
end

player.CharacterAdded:Connect(onCharacter)
if player.Character then
	onCharacter(player.Character)
end

-- ===== loading =====
-- Ask the server for the first jet only when the game is loaded and drawing
-- smoothly (or after MAX_WAIT seconds on slow devices).
local SMOOTH_FRAMES = 30
local MAX_WAIT = 20

local loadingGui = Instance.new("ScreenGui")
loadingGui.Name = "LoadingHUD"
loadingGui.ResetOnSpawn = false
loadingGui.IgnoreGuiInset = true
loadingGui.DisplayOrder = 10
local loadingBack = Instance.new("Frame")
loadingBack.Size = UDim2.fromScale(1, 1)
loadingBack.BackgroundColor3 = Color3.fromRGB(12, 20, 30)
loadingBack.BorderSizePixel = 0
loadingBack.Parent = loadingGui
local loadingLabel = label("Loading", loadingBack, UDim2.fromScale(0.6, 0.1), UDim2.fromScale(0.2, 0.45))
loadingLabel.Text = "ПОДГОТОВКА К ВЫЛЕТУ..."
loadingGui.Parent = player:WaitForChild("PlayerGui")

if not game:IsLoaded() then
	game.Loaded:Wait()
end
-- look at the base while waiting, so it is drawn first (the start menu shows it)
if not jet then
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt((RUNWAY * CFrame.new(60, 120, 900)).Position, (RUNWAY * CFrame.new(-330, 20, 100)).Position)
end
local smooth = 0
local waitStart = os.clock()
while smooth < SMOOTH_FRAMES and os.clock() - waitStart < MAX_WAIT do
	local dt = RunService.RenderStepped:Wait()
	smooth = if dt < 0.1 then smooth + 1 else 0
end

-- StartMenu takes over: it asks for the start place and tells the server
player:SetAttribute("ClientLoaded", true)
loadingGui:Destroy()
