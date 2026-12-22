--!strict
-- Combat HUD and input: fire button, tracers, gun cross, lead markers,
-- enemy boxes, off-screen arrows, radar, health bar, score popups.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CombatConfig"))
local Remotes = ReplicatedStorage:WaitForChild("Remotes")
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

-- gun cross (moves with the nose)
local gunCross = Instance.new("Frame")
gunCross.Size = UDim2.fromOffset(26, 26)
gunCross.AnchorPoint = Vector2.new(0.5, 0.5)
gunCross.BackgroundTransparency = 1
gunCross.Parent = gui
for _, sz in ipairs({ UDim2.new(1, 0, 0, 2), UDim2.new(0, 2, 1, 0) }) do
	local bar = Instance.new("Frame")
	bar.Size = sz
	bar.AnchorPoint = Vector2.new(0.5, 0.5)
	bar.Position = UDim2.fromScale(0.5, 0.5)
	bar.BackgroundColor3 = GREEN
	bar.BorderSizePixel = 0
	bar.Parent = gunCross
end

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

local function refreshInputMode()
	fireButton.Visible = UserInputService.PreferredInput == Enum.PreferredInput.Touch
end
refreshInputMode()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refreshInputMode)

-- ===== per-enemy widgets (pooled) =====
type Widgets = { box: Frame, dist: TextLabel, hp: Frame, lead: Frame, arrow: TextLabel, blip: Frame }
local widgets: { [Instance]: Widgets } = {} -- by bot model or by Player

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
	lead.Size = UDim2.fromOffset(18, 18)
	lead.AnchorPoint = Vector2.new(0.5, 0.5)
	lead.BackgroundTransparency = 1
	lead.Parent = gui
	corner(lead, 0.5)
	stroke(lead, Color3.fromRGB(255, 230, 120), 2)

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
local function spawnTracer(body: BasePart, velocity: Vector3, spreadDeg: number, color: Color3)
	local spread = math.rad(spreadDeg)
	local cf = body.CFrame
	local dir = (cf * CFrame.Angles(rng:NextNumber(-spread, spread), rng:NextNumber(-spread, spread), 0)).LookVector
	local pos = cf:PointToWorldSpace(Config.MuzzleOffset)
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
	updateFiring()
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

-- where to put the gun cross to hit: bullets carry the speed of the jet, and so does the cross
local function updateLead(w: Widgets, ePos: Vector3, ev: Vector3, myPos: Vector3, myV: Vector3)
	w.lead.Visible = false
	local dist = (ePos - myPos).Magnitude
	if dist >= Config.LeadRange then
		return
	end
	local t = dist / Config.BulletSpeed
	for _ = 1, 3 do
		t = (ePos + (ev - myV) * t - myPos).Magnitude / Config.BulletSpeed
	end
	local screen, on = camera:WorldToScreenPoint(ePos + ev * t)
	if on and screen.Z > 0 then
		w.lead.Visible = true
		w.lead.Position = UDim2.fromOffset(screen.X, screen.Y)
	end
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

-- other players: dots on the radar, boxes with names, the arrow to the closest far one
local function updatePlayers(seen: { [Instance]: boolean }, myPos: Vector3, myV: Vector3, flatRight: Vector3, flatLook: Vector3)
	local farName, farDist, farOffset = "", math.huge, Vector3.zero
	for _, other in Players:GetPlayers() do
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
	local function shooterTick(model: Model, firing: boolean, spreadDeg: number, color: Color3)
		local interval = 1 / (if model:GetAttribute("IsBot") then Config.BotFireRate else Config.FireRate)
		local body = model.PrimaryPart
		if not firing or not body then
			tracerCooldown[model] = nil
			return
		end
		local cd = (tracerCooldown[model] or 0) - dt
		while cd <= 0 do
			cd += interval
			spawnTracer(body, velocityOf(model), spreadDeg, color)
		end
		tracerCooldown[model] = cd
	end
	if jet then
		shooterTick(jet, localFiring, Config.PlayerSpreadDeg, Color3.fromRGB(255, 220, 120))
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
	local seen: { [Instance]: boolean } = {}
	local flatLook = Vector3.new(myCf.LookVector.X, 0, myCf.LookVector.Z)
	if flatLook.Magnitude < 0.05 then
		flatLook = Vector3.new(myCf.UpVector.X, 0, myCf.UpVector.Z) * -math.sign(myCf.LookVector.Y)
	end
	flatLook = flatLook.Unit
	local flatRight = Vector3.new(-flatLook.Z, 0, flatLook.X)

	updatePlayers(seen, myPos, body.AssemblyLinearVelocity, flatRight, flatLook)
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
