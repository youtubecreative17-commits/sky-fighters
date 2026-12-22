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
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local FireRocket = remotes:WaitForChild("FireRocket") :: RemoteEvent
local TargetNotify = remotes:WaitForChild("TargetNotify") :: RemoteEvent

local player = Players.LocalPlayer
local jets = workspace:WaitForChild("Jets")
local ORANGE, RED, GREEN, GOLD = Color3.fromRGB(255, 160, 50), Color3.fromRGB(255, 70, 60), Color3.fromRGB(140, 255, 160), Color3.fromRGB(255, 208, 70)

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

-- coins in the place of the old points
local coinLabel = text(gui, UDim2.fromScale(0.3, 0.05), UDim2.fromScale(0.68, 0.02), GOLD, 24)
coinLabel.TextXAlignment = Enum.TextXAlignment.Right
task.spawn(function()
	local hud = player.PlayerGui:WaitForChild("CombatHUD", 30)
	for _, l in if hud then hud:GetChildren() else {} do
		if l:IsA("TextLabel") and l.Position.X.Scale > 0.6 and l.Position.Y.Scale < 0.05 then
			l.Visible = false
		end
	end
end)

-- rockets left
local ammoLabel = text(gui, UDim2.fromScale(0.3, 0.04), UDim2.fromScale(0.68, 0.075), Color3.new(1, 1, 1), 18)
ammoLabel.TextXAlignment = Enum.TextXAlignment.Right

-- big message
local banner = text(gui, UDim2.fromScale(0.6, 0.08), UDim2.fromScale(0.2, 0.2), GOLD, 40)
banner.TextTransparency, banner.TextStrokeTransparency = 1, 1

-- rocket button (touch)
local button = Instance.new("TextButton")
button.Name = "Rocket"
button.Size, button.Position = UDim2.fromScale(0.22, 0.22), UDim2.fromScale(0.575, 0.45)
button.BackgroundColor3, button.BackgroundTransparency = ORANGE, 0.25
button.Text, button.TextScaled, button.Font = "РАКЕТА", true, Enum.Font.GothamBold
button.TextColor3, button.AutoButtonColor = Color3.new(1, 1, 1), false
button.Parent = gui
round(button, 0.5)
Instance.new("UIAspectRatioConstraint").Parent = button
local pad = Instance.new("UIPadding")
pad.PaddingLeft, pad.PaddingRight = UDim.new(0.1, 0), UDim.new(0.1, 0)
pad.Parent = button

local function isTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
local function refreshInput()
	button.Visible = isTouch()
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
	if not body or now - lastFire < Config.FireInterval then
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

TargetNotify.OnClientEvent:Connect(function(kind, what, coins)
	if kind == "hit" and typeof(what) == "Instance" and what:IsA("Model") then
		hitTarget = what
		hitUntil = os.clock() + Config.BarTime
	elseif kind == "destroyed" then
		banner.Text = `Цель уничтожена: {what}   +{coins} монет`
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
		coinLabel.Text = `Монеты {coins and coins.Value or 0}`
		local left = (player:GetAttribute("Rockets") or 0) :: number
		ammoLabel.Text = (if isTouch() then "Ракеты " else "Ракеты (R) ") .. string.rep("●", left) .. string.rep("○", Config.MaxRockets - left)
		ammoLabel.TextColor3 = if left > 0 then Color3.new(1, 1, 1) else RED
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
