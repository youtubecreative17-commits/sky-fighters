--!strict
-- Combat HUD and input: fire button, tracers, gun cross, lead markers,
-- enemy boxes, off-screen arrows, radar, health bar, score popups.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CombatConfig"))
local AimMath = require(ReplicatedStorage.Shared:WaitForChild("AimMath"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
local Flares = Remotes:WaitForChild("Flares") :: RemoteEvent
local FireState = Remotes:WaitForChild("FireState") :: RemoteEvent
local Notify = Remotes:WaitForChild("CombatNotify") :: RemoteEvent
local RadarData = Remotes:WaitForChild("RadarData") :: UnreliableRemoteEvent

local player = Players.LocalPlayer
local camera = workspace.CurrentCamera
local jetsFolder = workspace:WaitForChild("Jets")
local botsFolder = workspace:WaitForChild("Bots")

local RED = Color3.fromRGB(255, 70, 60)
local GREEN = Color3.fromRGB(140, 255, 160)
local SAFE = Color3.fromRGB(150, 195, 230) -- players who cannot be hit now

-- ===== GUI helpers =====
local gui = Instance.new("ScreenGui")
gui.Name = "CombatHUD"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = false
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")

local function corner(parent: Instance, scale: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(scale, 0)
	c.Parent = parent
end

local function stroke(parent: Instance, color: Color3, thickness: number)
	local st = Instance.new("UIStroke")
	st.Color = color
	st.Thickness = thickness
	st.Parent = parent
	return st
end

local function textLabel(parent: Instance, size: UDim2, pos: UDim2, color: Color3, maxSize: number): TextLabel
	local l = Instance.new("TextLabel")
	l.Size = size
	l.Position = pos
	l.BackgroundTransparency = 1
	l.TextColor3 = color
	l.TextStrokeTransparency = 0.4
	l.Font = Enum.Font.GothamBold
	l.TextScaled = true
	l.Parent = parent
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = maxSize
	c.Parent = l
	return l
end

-- ===== static HUD =====
local damageFlash = Instance.new("Frame")
damageFlash.Size = UDim2.fromScale(1, 1)
damageFlash.BackgroundColor3 = RED
damageFlash.BackgroundTransparency = 1
damageFlash.BorderSizePixel = 0
damageFlash.ZIndex = 0
damageFlash.Parent = gui

local scoreLabel = textLabel(gui, UDim2.fromScale(0.3, 0.05), UDim2.fromScale(0.68, 0.02), Color3.new(1, 1, 1), 24)
scoreLabel.TextXAlignment = Enum.TextXAlignment.Right

local healthBack = Instance.new("Frame")
healthBack.Size = UDim2.fromScale(0.3, 0.025)
healthBack.Position = UDim2.fromScale(0.35, 0.89)
healthBack.BackgroundColor3 = Color3.fromRGB(20, 20, 20)
healthBack.BackgroundTransparency = 0.3
healthBack.Parent = gui
corner(healthBack, 0.5)
local healthFill = Instance.new("Frame")
healthFill.Size = UDim2.fromScale(1, 1)
healthFill.BackgroundColor3 = GREEN
healthFill.Parent = healthBack
corner(healthFill, 0.5)

-- the dot in the middle of the sight (moves with the nose)
local gunCross = Instance.new("Frame")
gunCross.Size = UDim2.fromOffset(12, 12)
gunCross.AnchorPoint = Vector2.new(0.5, 0.5)
gunCross.BackgroundColor3 = Color3.new(1, 1, 1)
gunCross.ZIndex = 5
gunCross.Parent = gui
corner(gunCross, 0.5)
stroke(gunCross, Color3.fromRGB(20, 28, 40), 2).Transparency = 0.45

-- popups
local hitPopup = textLabel(gui, UDim2.fromScale(0.2, 0.05), UDim2.fromScale(0.4, 0.55), Color3.fromRGB(255, 230, 120), 26)
hitPopup.TextTransparency = 1
hitPopup.TextStrokeTransparency = 1
local killPopup = textLabel(gui, UDim2.fromScale(0.5, 0.08), UDim2.fromScale(0.25, 0.3), Color3.fromRGB(255, 200, 60), 44)
killPopup.TextTransparency = 1
killPopup.TextStrokeTransparency = 1

-- seconds of protection left after the take-off
local safeLabel = textLabel(gui, UDim2.fromScale(0.4, 0.045), UDim2.fromScale(0.3, 0.385), SAFE, 22)
safeLabel.Visible = false

-- "shot down by": the HUD is off by then, so it has its own screen
local noticeGui = Instance.new("ScreenGui")
noticeGui.Name = "CombatNotice"
noticeGui.ResetOnSpawn = false
noticeGui.DisplayOrder = 21 -- above the start menu
noticeGui.Parent = player.PlayerGui
local notice = textLabel(noticeGui, UDim2.fromScale(0.6, 0.09), UDim2.fromScale(0.2, 0.25), RED, 44)
notice.TextTransparency = 1
notice.TextStrokeTransparency = 1

local function flashText(l: TextLabel, text: string, hold: number)
	l.Text = text
	l.TextTransparency = 0
	l.TextStrokeTransparency = 0.4
	TweenService:Create(l, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, hold), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
end

-- fire button (touch)
local fireButton = Instance.new("TextButton")
fireButton.Name = "Fire"
fireButton.Size = UDim2.fromScale(0.17, 0.17)
fireButton.Position = UDim2.fromScale(0.72, 0.5)
fireButton.BackgroundColor3 = RED
fireButton.BackgroundTransparency = 0.25
fireButton.Text = "ОГОНЬ"
fireButton.TextScaled = true
fireButton.Font = Enum.Font.GothamBold
fireButton.TextColor3 = Color3.new(1, 1, 1)
fireButton.AutoButtonColor = false
fireButton.Parent = gui
corner(fireButton, 0.5)
local fireAspect = Instance.new("UIAspectRatioConstraint")
fireAspect.Parent = fireButton

-- radar
local radar = Instance.new("Frame")
radar.Name = "Radar"
radar.Size = UDim2.fromScale(0.2, 0.2)
radar.Position = UDim2.fromScale(0.015, 0.13)
radar.BackgroundColor3 = Color3.fromRGB(10, 30, 15)
radar.BackgroundTransparency = 0.35
radar.Parent = gui
corner(radar, 0.5)
stroke(radar, GREEN, 1.5)
local radarAspect = Instance.new("UIAspectRatioConstraint")
radarAspect.Parent = radar
local selfDot = Instance.new("Frame")
selfDot.Size = UDim2.fromScale(0.06, 0.06)
selfDot.AnchorPoint = Vector2.new(0.5, 0.5)
selfDot.Position = UDim2.fromScale(0.5, 0.5)
selfDot.BackgroundColor3 = GREEN
selfDot.Parent = radar
corner(selfDot, 0.5)

-- arrow on the rim of the radar: the closest player beyond its range
local farArrow = textLabel(radar, UDim2.fromScale(0.24, 0.24), UDim2.fromScale(0.5, 0.5), RED, 40)
farArrow.AnchorPoint = Vector2.new(0.5, 0.5)
farArrow.Text = "▲"
farArrow.Visible = false
local farText = textLabel(radar, UDim2.fromScale(1.5, 0.17), UDim2.fromScale(0, 1.12), RED, 16)
farText.TextXAlignment = Enum.TextXAlignment.Left
farText.Visible = false

-- flares: a button for the phone, the key Q on a computer
local flareButton = Instance.new("TextButton")
flareButton.Name = "Flares"
flareButton.Size = UDim2.fromScale(0.16, 0.16)
flareButton.Position = UDim2.fromScale(0.79, 0.28)
flareButton.BackgroundColor3 = Color3.fromRGB(60, 120, 170)
flareButton.BackgroundTransparency = 0.25
flareButton.TextScaled = true
flareButton.Font = Enum.Font.GothamBold
flareButton.TextColor3 = Color3.new(1, 1, 1)
flareButton.AutoButtonColor = false
flareButton.Parent = gui
corner(flareButton, 0.5)
Instance.new("UIAspectRatioConstraint").Parent = flareButton
local flarePad = Instance.new("UIPadding")
flarePad.PaddingLeft, flarePad.PaddingRight = UDim.new(0.08, 0), UDim.new(0.08, 0)
flarePad.PaddingTop, flarePad.PaddingBottom = UDim.new(0.2, 0), UDim.new(0.2, 0)
flarePad.Parent = flareButton
local flareLabel = textLabel(gui, UDim2.fromScale(0.3, 0.04), UDim2.fromScale(0.68, 0.12), Color3.new(1, 1, 1), 18)
flareLabel.TextXAlignment = Enum.TextXAlignment.Right

-- a rocket follows me
local threatLabel = textLabel(gui, UDim2.fromScale(0.6, 0.075), UDim2.fromScale(0.2, 0.2), RED, 34)
threatLabel.Visible = false

local function refreshInputMode()
	flareButton.Visible = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	fireButton.Visible = UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
refreshInputMode()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refreshInputMode)

-- ===== per-enemy widgets (pooled) =====
type Widgets = { box: Frame, dist: TextLabel, hp: Frame, lead: Frame, arrow: TextLabel, blip: Frame }
local widgets: { [any]: Widgets } = {} -- by bot model or by Player

local function makeWidgets(): Widgets
	local box = Instance.new("Frame")
	box.Size = UDim2.fromOffset(34, 34)
	box.AnchorPoint = Vector2.new(0.5, 0.5)
	box.BackgroundTransparency = 1
	box.Parent = gui
	stroke(box, RED, 2)
	local dist = textLabel(box, UDim2.new(3, 0, 0.5, 0), UDim2.new(-1, 0, 1.1, 0), RED, 16)
	local hpBack = Instance.new("Frame")
	hpBack.Size = UDim2.new(1, 0, 0, 4)
	hpBack.Position = UDim2.new(0, 0, 0, -8)
	hpBack.BackgroundColor3 = Color3.fromRGB(30, 30, 30)
	hpBack.BorderSizePixel = 0
	hpBack.Parent = box
	local hp = Instance.new("Frame")
	hp.Size = UDim2.fromScale(1, 1)
	hp.BackgroundColor3 = RED
	hp.BorderSizePixel = 0
	hp.Parent = hpBack

	local lead = Instance.new("Frame")
	lead.Size = UDim2.fromOffset(22, 22)
	lead.ZIndex = 4
	lead.AnchorPoint = Vector2.new(0.5, 0.5)
	lead.BackgroundTransparency = 1
	lead.Parent = gui
	corner(lead, 0.5)
	stroke(lead, Color3.fromRGB(255, 230, 120), 3)

	local arrow = textLabel(gui, UDim2.fromOffset(30, 30), UDim2.new(), RED, 30)
	arrow.AnchorPoint = Vector2.new(0.5, 0.5)
	arrow.Text = "▲"

	local blip = Instance.new("Frame")
	blip.Size = UDim2.fromScale(0.06, 0.06)
	blip.AnchorPoint = Vector2.new(0.5, 0.5)
	blip.BackgroundColor3 = RED
	blip.Parent = radar
	corner(blip, 0.5)
	return { box = box, dist = dist, hp = hp, lead = lead, arrow = arrow, blip = blip }
end

local function paint(w: Widgets, color: Color3)
	if w.blip.BackgroundColor3 ~= color then
		w.blip.BackgroundColor3 = color
		w.hp.BackgroundColor3 = color
		w.dist.TextColor3 = color
		;(w.box:FindFirstChildOfClass("UIStroke") :: UIStroke).Color = color
	end
end

local function paintLead(w: Widgets, close: boolean)
	local color = if close then GREEN else Color3.fromRGB(255, 230, 120)
	local line = w.lead:FindFirstChildOfClass("UIStroke") :: UIStroke
	if line.Color ~= color then
		line.Color = color
	end
end

local function destroyWidgets(w: Widgets)
	w.box:Destroy()
	w.lead:Destroy()
	w.arrow:Destroy()
	w.blip:Destroy()
end

-- ===== tracers (client-only visuals) =====
type Tracer = { part: BasePart, vel: Vector3, life: number }
local tracers: { Tracer } = {}
local tracerPool: { BasePart } = {}
local tracerFolder = Instance.new("Folder")
tracerFolder.Name = "LocalTracers"
tracerFolder.Parent = workspace

local function getTracerPart(): BasePart
	local p = table.remove(tracerPool)
	if p then
		return p
	end
	local np = Instance.new("Part")
	np.Anchored = true
	np.CanCollide = false
	np.CanTouch = false
	np.CanQuery = false
	np.CastShadow = false
	np.Material = Enum.Material.Neon
	np.Color = Color3.fromRGB(255, 220, 120)
	np.Size = Vector3.new(0.3, 0.3, 10)
	np.Parent = tracerFolder
	return np
end

local rng = Random.new()
local function spawnTracer(body: BasePart, velocity: Vector3, spreadDeg: number, color: Color3, look: Vector3?)
	local spread = math.rad(spreadDeg)
	local cf = if look then CFrame.lookAt(body.Position, body.Position + look) else body.CFrame
	local dir = (cf * CFrame.Angles(rng:NextNumber(-spread, spread), rng:NextNumber(-spread, spread), 0)).LookVector
	local pos = body.CFrame:PointToWorldSpace(Config.MuzzleOffset)
	local vel = dir * Config.BulletSpeed + velocity
	local part = getTracerPart()
	part.Color = color
	part.CFrame = CFrame.lookAt(pos, pos + vel)
	part.Transparency = 0
	table.insert(tracers, { part = part, vel = vel, life = 1.2 })
end

local tracerCooldown: { [Model]: number } = {}

-- ===== firing input =====
local myJet: Model? = nil
local localFiring = false
local touchFiring = false
local mouseFiring = false
local keyFiring = false

local function updateFiring()
	local want = (touchFiring or mouseFiring or keyFiring) and myJet ~= nil
	if want ~= localFiring then
		localFiring = want
		player:SetAttribute("Shooting", want) -- heard by JetSounds
		FireState:FireServer(want)
	end
end

fireButton.InputBegan:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		touchFiring = true
		updateFiring()
	end
end)
fireButton.InputEnded:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		touchFiring = false
		updateFiring()
	end
end)
UserInputService.InputBegan:Connect(function(input, processed)
	if processed then
		return
	end
	if input.UserInputType == Enum.UserInputType.MouseButton1 and UserInputService.PreferredInput ~= Enum.PreferredInput.Touch then
		mouseFiring = true
	elseif input.KeyCode == Enum.KeyCode.F then
		keyFiring = true
	end
	if input.KeyCode == Enum.KeyCode.Q and myJet then
		Flares:FireServer()
	end
	updateFiring()
end)
flareButton.InputBegan:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
		Flares:FireServer()
	end
end)
UserInputService.InputEnded:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.MouseButton1 then
		mouseFiring = false
	elseif input.KeyCode == Enum.KeyCode.F then
		keyFiring = false
	end
	updateFiring()
end)

-- ===== notifications =====
local lastHealth = -1
Notify.OnClientEvent:Connect(function(kind, a, b, name)
	if kind == "hit" then
		flashText(hitPopup, `+{a}`, 0.15)
	elseif kind == "kill" then
		local streakText = if typeof(b) == "number" and b > 1 then `  СЕРИЯ x{b}` else ""
		flashText(killPopup, if name then `СБИТ {name}! +{a} монет{streakText}` else `СБИТ! +{a}{streakText}`, if name then 2 else 1.2)
	elseif kind == "hitPlayer" then
		flashText(hitPopup, "ПОПАДАНИЕ", 0.15)
	elseif kind == "dodged" then
		flashText(hitPopup, "УВЕРНУЛСЯ!", 1)
	elseif kind == "flared" then
		flashText(hitPopup, "ЛОВУШКИ СРАБОТАЛИ!", 1)
	elseif kind == "info" then
		flashText(hitPopup, a, 1.2)
	elseif kind == "shotDown" then
		flashText(notice, `Тебя сбил {a}`, 3)
	elseif kind == "damaged" then
		damageFlash.BackgroundTransparency = 0.75
		TweenService:Create(damageFlash, TweenInfo.new(0.35), { BackgroundTransparency = 1 }):Play()
	end
end)

-- ===== per-frame HUD =====
local function velocityOf(m: Model): Vector3
	local attr = m:GetAttribute("Velocity")
	if typeof(attr) == "Vector3" then
		return attr
	end
	return (m.PrimaryPart :: BasePart).AssemblyLinearVelocity
end

-- ===== aiming =====
local aim = {
	look = Vector3.zAxis, -- the nose of my jet
	cross = Vector2.zero, -- where the cross is on the screen
	ring = 60, -- radius of the lock ring, pixels
	wanted = nil :: Vector3?, -- where the nose should look to hit the closest target
	angle = math.huge, -- and how far it is from there
}
local lock = { id = nil :: number?, held = 0, done = false, seen = false, pos = Vector3.zero, best = nil :: number?, bestOff = math.huge, bestPos = Vector3.zero, checkAt = 0 }

-- the circle ahead of an enemy: put the cross there and shoot
local function updateLead(w: Widgets, ePos: Vector3, ev: Vector3, myPos: Vector3, myV: Vector3)
	w.lead.Visible = false
	if (ePos - myPos).Magnitude >= Config.LeadRange then
		return
	end
	local wanted, t = AimMath.Lead(myPos, myV, ePos, ev, Config.BulletSpeed)
	local screen, on = camera:WorldToScreenPoint(ePos + ev * t)
	if on and screen.Z > 0 then
		w.lead.Visible = true
		w.lead.Position = UDim2.fromOffset(screen.X, screen.Y)
		local angle = AimMath.Angle(aim.look, wanted)
		paintLead(w, angle < math.rad(Config.AssistDeg))
		if angle < aim.angle then
			aim.wanted, aim.angle = wanted, angle
		end
	end
end

local solid = RaycastParams.new()
solid.FilterType = Enum.RaycastFilterType.Include
solid.FilterDescendantsInstances = { workspace.Terrain, workspace:WaitForChild("World") }
solid.IgnoreWater = true

local function dropLock()
	lock.id, lock.held, lock.done = nil, 0, false
	player:SetAttribute("Seeker", 0)
	if player:GetAttribute("LockId") ~= nil then
		player:SetAttribute("LockId", nil)
	end
end

-- an enemy that can be locked is on the screen
local function offerLock(id: number, at: Vector2, pos: Vector3)
	local off = (at - aim.cross).Magnitude
	if id == lock.id then
		lock.pos = pos
		lock.seen = off < aim.ring * (if lock.done then Config.LockKeep else 1)
	end
	if off < aim.ring and off < lock.bestOff then
		lock.best, lock.bestOff, lock.bestPos = id, off, pos
	end
end

local function updateLock(myPos: Vector3, dt: number)
	if lock.done and player:GetAttribute("LockId") == nil then
		lock.done, lock.held = false, 0 -- the rocket is away
	end
	if lock.id and not lock.seen then
		dropLock()
	end
	if not lock.done and lock.best and lock.best ~= lock.id then
		lock.id, lock.held, lock.pos = lock.best, 0, lock.bestPos
	end
	if lock.id then
		if os.clock() > lock.checkAt then
			lock.checkAt = os.clock() + 0.25
			if workspace:Raycast(myPos, lock.pos - myPos, solid) then
				dropLock()
			end
		end
	end
	if lock.id and not lock.done then
		lock.held += dt
		if lock.held >= Config.LockTime then
			lock.done = true
			player:SetAttribute("LockId", lock.id)
		end
	end
	lock.seen, lock.best, lock.bestOff = false, nil, math.huge
	player:SetAttribute("Seeker", if lock.done then 2 elseif lock.id then 1 else 0) -- heard by JetSounds
end

-- places of the players who are too far to be streamed in, sent by RadarService
type Far = { pos: Vector3, safe: boolean, at: number }
local farPlayers: { [number]: Far } = {}
RadarData.OnClientEvent:Connect(function(data)
	if typeof(data) ~= "buffer" then
		return
	end
	table.clear(farPlayers)
	for at = 0, buffer.len(data) - 15, 15 do
		farPlayers[buffer.readf64(data, at)] = {
			pos = Vector3.new(buffer.readi16(data, at + 8), buffer.readi16(data, at + 10), buffer.readi16(data, at + 12)),
			safe = buffer.readu8(data, at + 14) == 1,
			at = os.clock(),
		}
	end
end)

local function safeLeft(jet: Model): number
	local safe = jet:GetAttribute("SafeUntil")
	return if typeof(safe) == "number" then safe - workspace:GetServerTimeNow() else 0
end

local TEST_BOT = { UserId = Config.TestBotId, DisplayName = Config.TestBotName }

-- other players and the test bot: dots on the radar, boxes with names, the arrow to the closest far one
local function updatePlayers(seen: { [any]: boolean }, myPos: Vector3, myV: Vector3, flatRight: Vector3, flatLook: Vector3)
	local farName, farDist, farOffset = "", math.huge, Vector3.zero
	local others: { any } = Players:GetPlayers()
	table.insert(others, TEST_BOT)
	for _, other in others do
		if other == player then
			continue
		end
		local model = jetsFolder:FindFirstChild("Jet_" .. other.UserId) :: Model?
		local body = model and model.PrimaryPart
		local far = farPlayers[other.UserId]
		if model and body and ((model:GetAttribute("Health") or 0) :: number) <= 0 then
			continue
		end
		if not body and (not far or os.clock() - far.at > 2) then
			continue -- at the base or waiting for a new jet
		end
		local ePos = if body then body.Position else far.pos
		local offset = ePos - myPos
		local dist = offset.Magnitude
		if dist > Config.RadarRange then
			if dist < farDist then
				farName, farDist, farOffset = other.DisplayName, dist, offset
			end
			if not body or dist > Config.MarkerRange then
				continue
			end
		end

		seen[other] = true
		local w = widgets[other]
		if not w then
			w = makeWidgets()
			w.dist.Size = UDim2.new(6, 0, 0.5, 0)
			w.dist.Position = UDim2.new(-2.5, 0, 1.1, 0)
			w.arrow.Visible = false
			widgets[other] = w
		end
		local safe = if model and body then safeLeft(model) > 0 else far.safe
		paint(w, if safe then SAFE else RED)
		w.blip.Visible = dist <= Config.RadarRange
		w.blip.Position = UDim2.fromScale(0.5 + offset:Dot(flatRight) / Config.RadarRange * 0.47, 0.5 - offset:Dot(flatLook) / Config.RadarRange * 0.47)

		w.box.Visible = false
		w.lead.Visible = false
		if model and body then
			local screen, on = camera:WorldToScreenPoint(ePos)
			if on and screen.Z > 0 and dist < Config.MarkerRange then
				w.box.Visible = true
				w.box.Position = UDim2.fromOffset(screen.X, screen.Y)
				w.dist.Text = if safe then `{other.DisplayName} · защита` else `{other.DisplayName} · {math.floor(dist)} м`
				w.hp.Size = UDim2.fromScale(math.clamp(((model:GetAttribute("Health") or 100) :: number) / ((model:GetAttribute("MaxHealth") or 100) :: number), 0, 1), 1)
			end
			local flare = model:GetAttribute("FlareUntil")
			if w.box.Visible and not safe and dist < Config.LockRange and not (typeof(flare) == "number" and flare > workspace:GetServerTimeNow()) then
				offerLock(other.UserId, Vector2.new(screen.X, screen.Y), ePos)
			end
			if not safe then
				updateLead(w, ePos, body.AssemblyLinearVelocity, myPos, myV)
			end
		end
	end

	farArrow.Visible = farDist < math.huge
	farText.Visible = farArrow.Visible
	if farArrow.Visible then
		local dir = Vector2.new(farOffset:Dot(flatRight), -farOffset:Dot(flatLook))
		dir = if dir.Magnitude > 1 then dir.Unit else Vector2.new(0, -1)
		farArrow.Position = UDim2.fromScale(0.5 + dir.X * 0.56, 0.5 + dir.Y * 0.56)
		farArrow.Rotation = math.deg(math.atan2(dir.Y, dir.X)) + 90
		farText.Text = `{farName} · {math.floor(farDist)} м`
	end
end

local function placeArrow(w: Widgets, screen: Vector3, behind: boolean)
	local view = camera.ViewportSize
	local center = view / 2
	local dir = Vector2.new(screen.X, screen.Y) - center
	if behind then
		dir = -dir
	end
	if dir.Magnitude < 1 then
		dir = Vector2.new(0, 1)
	end
	dir = dir.Unit
	local r = math.min(view.X, view.Y) * 0.42
	local p = center + Vector2.new(dir.X * r * (view.X / view.Y), dir.Y * r)
	p = Vector2.new(math.clamp(p.X, 30, math.max(30, view.X - 30)), math.clamp(p.Y, 30, math.max(30, view.Y - 60)))
	w.arrow.Position = UDim2.fromOffset(p.X, p.Y)
	w.arrow.Rotation = math.deg(math.atan2(dir.Y, dir.X)) + 90
	w.arrow.Visible = true
end

-- ===== look of the sight: a white circle with a dot; it fills with red while the lock is made =====
local DARK = Color3.fromRGB(20, 28, 40)
local function ringFrame(parent: Instance, color: Color3, z: number): (Frame, UIStroke)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.BackgroundTransparency = 1
	f.ZIndex = z
	f.Parent = parent
	corner(f, 0.5)
	return f, stroke(f, color, 4)
end
local lockRing = Instance.new("Frame")
lockRing.Name = "LockRing"
lockRing.AnchorPoint = Vector2.new(0.5, 0.5)
lockRing.BackgroundTransparency = 1
lockRing.Parent = gui
local darkRing, darkLine = ringFrame(lockRing, DARK, 1) -- keeps the circle visible on white clouds
darkLine.Transparency = 0.5
local whiteRing, whiteLine = ringFrame(lockRing, Color3.new(1, 1, 1), 2)
whiteRing.BackgroundColor3 = RED
-- the red part grows clockwise: two halves, each shows a turned half of a red circle
local halves = {}
for k = 1, 2 do
	local clip = Instance.new("Frame")
	clip.AnchorPoint = Vector2.new(if k == 1 then 0 else 1, 0.5)
	clip.Position = UDim2.fromScale(0.5, 0.5)
	clip.Size = UDim2.fromScale(0.5, 1)
	clip.BackgroundTransparency = 1
	clip.ClipsDescendants = true
	clip.ZIndex = 3
	clip.Parent = lockRing
	local ring, line = ringFrame(clip, RED, 3)
	ring.Position = UDim2.fromScale(if k == 1 then 0 else 1, 0.5)
	local grad = Instance.new("UIGradient")
	local a, b = if k == 1 then 0 else 1, if k == 1 then 1 else 0
	grad.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(0.499, a),
		NumberSequenceKeypoint.new(0.501, b), NumberSequenceKeypoint.new(1, b),
	})
	grad.Parent = line
	halves[k] = { clip = clip, ring = ring, line = line, grad = grad }
end
local lockText = textLabel(gui, UDim2.fromScale(0.36, 0.045), UDim2.new(), Color3.new(1, 1, 1), 20)
lockText.AnchorPoint = Vector2.new(0.5, 1)

local function drawReticle()
	local on = gunCross.Visible
	lockRing.Visible = on
	lockText.Visible = on and lock.id ~= nil
	if not on then
		return
	end
	local d = math.round(aim.ring * 2)
	local thick = math.clamp(math.round(aim.ring * 0.05), 3, 6)
	lockRing.Position = UDim2.fromOffset(aim.cross.X, aim.cross.Y)
	lockRing.Size = UDim2.fromOffset(d + 24, d + 24)
	local size = UDim2.fromOffset(d, d)
	darkRing.Position, whiteRing.Position = UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
	darkRing.Size, darkLine.Thickness = UDim2.fromOffset(d - 3, d - 3), thick + 3
	whiteRing.Size, whiteLine.Thickness = size, thick
	whiteLine.Color = if lock.done then RED else Color3.new(1, 1, 1)
	whiteRing.BackgroundTransparency = if lock.done then 0.88 else 1

	local part = if lock.id then math.clamp(lock.held / Config.LockTime, 0, 1) else 0
	for k, h in halves do
		local own = math.clamp(part * 2 - (k - 1), 0, 1)
		h.clip.Visible = own > 0
		h.ring.Size, h.line.Thickness = size, thick
		h.grad.Rotation = own * 180
	end
	if lockText.Visible then
		lockText.Position = UDim2.fromOffset(aim.cross.X, aim.cross.Y - aim.ring - 10)
		lockText.Text = if lock.done then (if flareButton.Visible then "ЗАХВАТ! ПУСКАЙ РАКЕТУ" else "ЗАХВАТ! РАКЕТА (R)") else "ДЕРЖИ В КРУГЕ"
		lockText.TextColor3 = if lock.done then RED else Color3.new(1, 1, 1)
	end
end

local function updateHud(dt: number)
	local jet = jetsFolder:FindFirstChild("Jet_" .. player.UserId) :: Model?
	if jet and not jet.PrimaryPart then
		jet = nil
	end
	if jet ~= myJet then
		myJet = jet
		gui.Enabled = jet ~= nil
		lastHealth = -1
		updateFiring()
	end

	-- tracers move (always, so they finish after death)
	for i = #tracers, 1, -1 do
		local t = tracers[i]
		t.life -= dt
		if t.life <= 0 then
			t.part.Transparency = 1
			table.insert(tracerPool, t.part)
			table.remove(tracers, i)
		else
			local pos = t.part.Position + t.vel * dt
			t.part.CFrame = CFrame.lookAt(pos, pos + t.vel)
		end
	end

	-- spawn tracers for everyone shooting
	local function shooterTick(model: Model, firing: boolean, spreadDeg: number, color: Color3, look: Vector3?)
		local interval = 1 / (if model:GetAttribute("IsBot") then Config.BotFireRate else Config.FireRate)
		local body = model.PrimaryPart
		if not firing or not body then
			tracerCooldown[model] = nil
			return
		end
		local cd = (tracerCooldown[model] or 0) - dt
		while cd <= 0 do
			cd += interval
			spawnTracer(body, velocityOf(model), spreadDeg, color, look)
		end
		tracerCooldown[model] = cd
	end
	if jet then
		local bent = if aim.wanted and aim.angle < math.rad(Config.AssistDeg) and jet.PrimaryPart
			then AimMath.Turn(jet.PrimaryPart.CFrame.LookVector, aim.wanted, math.rad(Config.AssistMostDeg)) else nil
		shooterTick(jet, localFiring, Config.PlayerSpreadDeg, Color3.fromRGB(255, 220, 120), bent)
	end
	for _, other in ipairs(jetsFolder:GetChildren()) do
		if other ~= jet and other:IsA("Model") then
			shooterTick(other, other:GetAttribute("Firing") == true, Config.PlayerSpreadDeg, Color3.fromRGB(255, 220, 120))
		end
	end
	for _, bot in ipairs(botsFolder:GetChildren()) do
		if bot:IsA("Model") then
			shooterTick(bot, bot:GetAttribute("Firing") == true, Config.BotSpreadDeg, Color3.fromRGB(255, 120, 90))
		end
	end

	if not jet then
		if lock.id then
			dropLock()
		end
		for model, w in pairs(widgets) do
			destroyWidgets(w)
			widgets[model] = nil
		end
		return
	end
	local body = jet.PrimaryPart :: BasePart
	local myPos = body.Position
	local myCf = body.CFrame

	-- health + score
	local hp = (jet:GetAttribute("Health") or 100) :: number
	local maxHp = (jet:GetAttribute("MaxHealth") or 100) :: number
	local frac = math.clamp(hp / maxHp, 0, 1)
	healthFill.Size = UDim2.fromScale(frac, 1)
	healthFill.BackgroundColor3 = RED:Lerp(GREEN, frac)
	lastHealth = hp
	local stats = player:FindFirstChild("leaderstats")
	if stats then
		local score = stats:FindFirstChild("Очки") :: IntValue?
		local kills = stats:FindFirstChild("Сбито") :: IntValue?
		local streak = (player:GetAttribute("Streak") or 0) :: number
		scoreLabel.Text = `Очки {score and score.Value or 0} · Сбито {kills and kills.Value or 0}` .. (if streak > 1 then ` · Серия {streak}` else "")
	end

	-- gun cross
	-- bullets inherit the jet's velocity, so the cross shows where they really go
	local bulletDir = (myCf.LookVector * Config.BulletSpeed + body.AssemblyLinearVelocity).Unit
	local boresight = myPos + bulletDir * 1000
	local gs, gOn = camera:WorldToScreenPoint(boresight)
	gunCross.Visible = gOn
	gunCross.Position = UDim2.fromOffset(gs.X, gs.Y)

	-- enemies
	local seen: { [any]: boolean } = {}
	local flatLook = Vector3.new(myCf.LookVector.X, 0, myCf.LookVector.Z)
	if flatLook.Magnitude < 0.05 then
		flatLook = Vector3.new(myCf.UpVector.X, 0, myCf.UpVector.Z) * -math.sign(myCf.LookVector.Y)
	end
	flatLook = flatLook.Unit
	local flatRight = Vector3.new(-flatLook.Z, 0, flatLook.X)

	aim.look, aim.cross = myCf.LookVector, Vector2.new(gs.X, gs.Y)
	aim.ring = math.tan(math.rad(Config.LockDeg)) / math.tan(math.rad(camera.FieldOfView / 2)) * camera.ViewportSize.Y / 2
	aim.wanted, aim.angle = nil, math.huge
	updatePlayers(seen, myPos, body.AssemblyLinearVelocity, flatRight, flatLook)
	updateLock(myPos, dt)
	drawReticle()

	local touch = flareButton.Visible
	local threat = player:GetAttribute("Threat")
	threatLabel.Visible = typeof(threat) == "number"
	if threatLabel.Visible then
		threatLabel.Text = `РАКЕТА {threat} м · {if threat < Config.DodgeRange then "РЕЗКО ПОВЕРНИ!" else "ЛОВУШКИ" .. (if touch then "" else " (Q)")}`
		threatLabel.TextColor3 = if os.clock() % 0.4 < 0.2 then RED else Color3.new(1, 1, 1)
	end
	local flaresLeft = (player:GetAttribute("Flares") or 0) :: number
	flareLabel.Text = (if touch then "Ловушки " else "Ловушки (Q) ") .. string.rep("●", flaresLeft) .. string.rep("○", Config.FlareCharges - flaresLeft)
	flareLabel.TextColor3 = if flaresLeft > 0 then Color3.new(1, 1, 1) else RED
	flareButton.Text = `ЛОВУШКИ {flaresLeft}`
	local safe = safeLeft(jet)
	safeLabel.Visible = safe > 0
	if safe > 0 then
		safeLabel.Text = `Защита {math.ceil(safe)} с · выстрел её снимет`
	end

	for _, enemy in ipairs(botsFolder:GetChildren()) do
		if not enemy:IsA("Model") or not enemy.PrimaryPart then
			continue
		end
		seen[enemy] = true
		local w = widgets[enemy]
		if not w then
			w = makeWidgets()
			widgets[enemy] = w
		end
		local ePos = enemy.PrimaryPart.Position
		local offset = ePos - myPos
		local dist = offset.Magnitude

		-- radar blip
		local rx = offset:Dot(flatRight) / Config.RadarRange
		local ry = -offset:Dot(flatLook) / Config.RadarRange
		local rv = Vector2.new(rx, ry)
		if rv.Magnitude > 1 then
			rv = rv.Unit
		end
		w.blip.Position = UDim2.fromScale(0.5 + rv.X * 0.47, 0.5 + rv.Y * 0.47)

		-- box / arrow
		local screen, onScreen = camera:WorldToScreenPoint(ePos)
		local behind = screen.Z < 0
		if onScreen and not behind and dist < Config.MarkerRange then
			w.box.Visible = true
			w.arrow.Visible = false
			w.box.Position = UDim2.fromOffset(screen.X, screen.Y)
			w.dist.Text = `{math.floor(dist)} м`
			local eh = (enemy:GetAttribute("Health") or 100) :: number
			local emax = (enemy:GetAttribute("MaxHealth") or 100) :: number
			w.hp.Size = UDim2.fromScale(math.clamp(eh / emax, 0, 1), 1)
		else
			w.box.Visible = false
			placeArrow(w, screen, behind)
		end

		updateLead(w, ePos, velocityOf(enemy), myPos, body.AssemblyLinearVelocity)
	end
	for model, w in pairs(widgets) do
		if not seen[model] then
			destroyWidgets(w)
			widgets[model] = nil
		end
	end
end

RunService:BindToRenderStep("CombatHUD", Enum.RenderPriority.Camera.Value + 2, updateHud)
