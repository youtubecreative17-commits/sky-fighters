--!strict
-- Rockets on the player's side: the button, rockets left, coins and the health bar that
-- shows up for a moment above an objective after a hit. The pilot aims alone with the cross.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("TargetConfig"))
local CombatConfig = require(ReplicatedStorage.Shared:WaitForChild("CombatConfig"))
local Ui = require(ReplicatedStorage.Shared:WaitForChild("GlassUi"))
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local FireRocket = remotes:WaitForChild("FireRocket") :: RemoteEvent
local TargetNotify = remotes:WaitForChild("TargetNotify") :: RemoteEvent

local player = Players.LocalPlayer
local jets = workspace:WaitForChild("Jets")
local RED, GREEN, GOLD = Color3.fromRGB(255, 70, 60), Color3.fromRGB(140, 255, 160), Color3.fromRGB(255, 208, 70)

local gui = Instance.new("ScreenGui")
gui.Name = "TargetHUD"
gui.ResetOnSpawn = false
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")

local function round(parent: Instance, scale: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(scale, 0)
	c.Parent = parent
end
local function text(parent: Instance, size: UDim2, pos: UDim2, color: Color3, max: number): TextLabel
	local l = Instance.new("TextLabel")
	l.Size, l.Position, l.BackgroundTransparency = size, pos, 1
	l.TextColor3, l.TextStrokeTransparency, l.Font, l.TextScaled = color, 0.4, Enum.Font.GothamBold, true
	l.Parent = parent
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = max
	c.Parent = l
	return l
end

-- coins
local hud, root = Ui.Screen("TargetPanel")
Ui.Follow(hud, gui)
local purse = Ui.Make("Frame", { Name = "Coins", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 10), AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 32) }, root)
Ui.Glass(purse)
Ui.Make("UIPadding", { PaddingLeft = UDim.new(0, 10), PaddingRight = UDim.new(0, 14) }, purse)
Ui.Icon(purse, "coin", 20, Ui.Color.Gold, { Position = UDim2.fromOffset(0, 6) })
local coinLabel = Ui.Text(purse, { Name = "Value", Text = "0", TextSize = 16, Position = UDim2.fromOffset(27, 0), Size = UDim2.fromOffset(0, 32), AutomaticSize = Enum.AutomaticSize.X })

-- what is left of the weapons; on a phone the buttons show it
local ammo = Ui.Make("Frame", { Name = "Ammo", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 50), Size = UDim2.fromOffset(164, 56), ClipsDescendants = true }, root)
Ui.Glass(ammo, 14)
local function ammoRow(icon: string, word: string, y: number): TextLabel
	Ui.Icon(ammo, icon, 17, Ui.Color.White, { Position = UDim2.fromOffset(10, y + 4) })
	Ui.Text(ammo, { Text = word, TextSize = 12, Position = UDim2.fromOffset(33, y), Size = UDim2.fromOffset(80, 25) })
	return Ui.Text(ammo, { TextSize = 13, TextXAlignment = Enum.TextXAlignment.Right, Position = UDim2.fromOffset(94, y), Size = UDim2.fromOffset(60, 25) })
end
local rocketDots, flareDots = ammoRow("rocket", "Ракеты (R)", 3), ammoRow("flare", "Ловушки (Q)", 28)
local bombDots = ammoRow("bomb", "Бомбы (C)", 53)
bombDots.Size, bombDots.Position = UDim2.fromOffset(70, 25), UDim2.fromOffset(84, 53)

-- big message
local banner = text(gui, UDim2.fromScale(0.6, 0.065), UDim2.fromScale(0.2, 0.23), GOLD, 32)
banner.TextTransparency, banner.TextStrokeTransparency = 1, 1

-- rocket button (touch)
local button, buttonWord = Ui.FlightButton(root, "Rocket", "rocket", "Ракета", 92, 288, 124, Ui.Color.Rocket)

local function isTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
local function refreshInput()
	button.Visible, ammo.Visible = isTouch(), not isTouch()
end
refreshInput()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refreshInput)

-- ===== health bar after a hit =====
local bar = Instance.new("Frame")
bar.Size, bar.AnchorPoint = UDim2.fromOffset(120, 8), Vector2.new(0.5, 1)
bar.BackgroundColor3, bar.BackgroundTransparency, bar.BorderSizePixel = Color3.fromRGB(15, 18, 22), 0.3, 0
bar.Visible = false
bar.Parent = gui
round(bar, 0.5)
local fill = Instance.new("Frame")
fill.Size, fill.BackgroundColor3, fill.BorderSizePixel = UDim2.fromScale(1, 1), GREEN, 0
fill.Parent = bar
round(fill, 0.5)
local hitTarget: Model? = nil
local hitUntil = 0

local function centerOf(t: Model): Vector3
	local p = (Config.Points :: any)[t.Name]
	return if p then Config.World(t:GetPivot(), p.Center) else t:GetPivot().Position
end

local lastFire = 0
local function myBody(): BasePart?
	local jet = jets:FindFirstChild("Jet_" .. player.UserId)
	return if jet and jet:IsA("Model") then jet.PrimaryPart else nil
end
local function fire()
	local now = os.clock()
	local body = myBody()
	if not body or now - lastFire < Config.FireInterval or player:GetAttribute("MapOpen") then
		return
	end
	if ((player:GetAttribute("Rockets") or 0) :: number) <= 0 then
		return
	end
	lastFire = now
	-- the same direction as the green cross of the gun
	-- with a finished lock (CombatClient) the rocket follows the enemy, then a new lock is needed
	local prey = player:GetAttribute("LockId")
	FireRocket:FireServer((body.CFrame.LookVector * CombatConfig.BulletSpeed + body.AssemblyLinearVelocity).Unit, prey)
	if prey then
		player:SetAttribute("LockId", nil)
	end
end

local held = false
button.InputBegan:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		held = true
		fire()
	end
end)
button.InputEnded:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		held = false
	end
end)
UserInputService.InputBegan:Connect(function(input, processed)
	if not processed and (input.KeyCode == Enum.KeyCode.R or (input.UserInputType == Enum.UserInputType.MouseButton2 and not isTouch())) then
		held = true
		fire()
	end
end)
UserInputService.InputEnded:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.R or input.UserInputType == Enum.UserInputType.MouseButton2 then
		held = false
	end
end)

local streak = { at = 0, count = 0, coins = 0 }
TargetNotify.OnClientEvent:Connect(function(kind, what, coins)
	if kind == "hit" and typeof(what) == "Instance" and what:IsA("Model") then
		hitTarget = what
		hitUntil = os.clock() + Config.BarTime
	elseif kind == "destroyed" then
		-- a bomb destroys several at once: one message with the sum
		local now = os.clock()
		if now - streak.at > 1.5 then
			streak.count, streak.coins = 0, 0
		end
		streak.at, streak.count, streak.coins = now, streak.count + 1, streak.coins + coins
		banner.Text = (if streak.count == 1 then `Цель уничтожена: {what}` else `Уничтожено целей: {streak.count}`)
			.. (if streak.coins > 0 then `   +{Ui.Spaced(streak.coins)} монет` else "") -- houses give nothing
		banner.TextTransparency, banner.TextStrokeTransparency = 0, 0.4
		TweenService:Create(banner, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 2.6), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	end
end)

local slow = 0
RunService:BindToRenderStep("TargetHUD", Enum.RenderPriority.Camera.Value + 3, function(dt)
	local body = myBody()
	if body and body.Parent and body.Parent:GetAttribute("Sinking") then
		body = nil
	end
	gui.Enabled = body ~= nil
	if not body then
		held = false
		return
	end
	if held then
		fire()
	end
	slow -= dt
	if slow <= 0 then -- texts change a few times a second
		slow = 0.1
		local stats = player:FindFirstChild("leaderstats")
		local coins = stats and stats:FindFirstChild("Монеты") :: IntValue?
		coinLabel.Text = Ui.Spaced(if coins then coins.Value else 0)
		local left = (player:GetAttribute("Rockets") or 0) :: number
		local flares = (player:GetAttribute("Flares") or 0) :: number
		buttonWord.Text = `Ракета {left}`
		local most = (player:GetAttribute("MaxRockets") or Config.MaxRockets) :: number
		-- more than 8 dots do not fit in the row
		rocketDots.Text = if most > 8 then `{left}/{most}` else string.rep("●", left) .. string.rep("○", most - left)
		flareDots.Text = string.rep("●", flares) .. string.rep("○", CombatConfig.FlareCharges - flares)
		-- not every plane has bombs
		local bombs, mostBombs = (player:GetAttribute("Bombs") or 0) :: number, (player:GetAttribute("MaxBombs") or 0) :: number
		ammo.Size = UDim2.fromOffset(164, if mostBombs > 0 then 81 else 56)
		local wait = ((player:GetAttribute("BombsBackAt") or 0) :: number) - workspace:GetServerTimeNow()
		bombDots.Text = if bombs > 0 then string.rep("●", bombs) .. string.rep("○", mostBombs - bombs) else `{math.max(0, math.ceil(wait))} с`
		bombDots.TextColor3 = if bombs > 0 then GOLD else RED
		rocketDots.TextColor3 = if left > 0 then GOLD else RED
		flareDots.TextColor3 = if flares > 0 then GOLD else RED
	end
	local t = hitTarget
	if t and t.Parent and os.clock() < hitUntil and t:GetAttribute("Condition") ~= "Destroyed" then
		local screen, on = workspace.CurrentCamera:WorldToScreenPoint(centerOf(t) + Vector3.new(0, 80, 0))
		bar.Visible = on and screen.Z > 0
		bar.Position = UDim2.fromOffset(screen.X, screen.Y)
		local part = math.clamp(((t:GetAttribute("Health") or 0) :: number) / ((t:GetAttribute("MaxHealth") or 1) :: number), 0, 1)
		fill.Size, fill.BackgroundColor3 = UDim2.fromScale(part, 1), RED:Lerp(GREEN, part)
	else
		bar.Visible = false
	end
end)
