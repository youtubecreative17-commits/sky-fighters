-- Adds the Harrier and its vertical flight to the scripts of the game (run once in Studio, Edit, after build_in_studio.luau).
-- First the module: ReplicatedStorage.Shared.HoverFlight = HoverFlight.luau. Works on the scripts as they are now.
-- Way back: ScriptBackup *_before_harrier (HoverFlight can stay, nobody asks it then).
local SES, backup = game:GetService("ScriptEditorService"), game:GetService("ServerStorage").ScriptBackup
local CARD = 75469311682887 -- cards.png
assert(CARD ~= 0, "no card")
local new: { [LuaSourceContainer]: string } = {}
local function source(s: LuaSourceContainer): string
	return new[s] or SES:GetEditorSource(s)
end
-- puts text before the only place of mark that comes after start
local function add(s: LuaSourceContainer, start: string, mark: string, text: string)
	local src = source(s)
	assert(not string.find(src, text, 1, true), s.Name .. ": already there " .. text)
	local _, from = string.find(src, start, 1, true)
	assert(from, s.Name .. ": no start " .. start)
	local at = string.find(src, mark, from + 1, true)
	assert(at, s.Name .. ": no mark " .. mark)
	new[s] = string.sub(src, 1, at - 1) .. text .. string.sub(src, at)
end
-- replaces a text that is there exactly once
local function swap(s: LuaSourceContainer, old: string, text: string)
	local src = source(s)
	local a, b = string.find(src, old, 1, true)
	assert(a and b, s.Name .. ": missing " .. old)
	assert(not string.find(src, old, b + 1, true), s.Name .. ": twice " .. old)
	new[s] = string.sub(src, 1, a - 1) .. text .. string.sub(src, b + 1)
end
-- puts text after a text that is there exactly once
local function after(s: LuaSourceContainer, old: string, text: string)
	swap(s, old, old .. text)
end
local shared, client = game:GetService("ReplicatedStorage").Shared, game:GetService("StarterPlayer").StarterPlayerScripts
assert(shared:FindFirstChild("HoverFlight"), "first the module HoverFlight")

-- ===== the plane =====
after(shared.PlaneConfig, "\tEmblemText: string?,\n", "\tHover: boolean?, -- takes off and lands straight up (Shared.HoverFlight)\n")
add(shared.PlaneConfig, "PlaneConfig.Planes = {", "} :: { [string]: Plane }", [==[
	HARRIER = {
		Id = "HARRIER", Item = "plane_harrier", Title = "Harrier", Text = "Взлетает и садится вертикально, может висеть", Template = "JetTemplate_HARRIER", Model = "HARRIER",
		Nozzles = { Vector3.new(-1.73, -1.7, 1.9), Vector3.new(1.73, -1.7, 1.9) },
		Pins = {
			Sticker = Vector3.new(-0.8, -1.7, -7.3), Skin = Vector3.new(-5, -1, 0.9), Canopy = Vector3.new(0, 0.5, -7),
			Emblem = Vector3.new(-0.2, 0.55, 9.2), Trail = Vector3.new(-1.73, -1.7, 1.8),
		},
		Skins = {}, -- none yet: the hangar says so
		CardImage = "rbxassetid://]==] .. CARD .. [==[",
		Cards = { plane_harrier = 0, canopy_gold = 1 },
		EmblemText = "На киле с двух сторон",
		Hover = true,
	},
]==])
-- speed, turning, health and price are chosen by Claude (2 Jan): slow, but the only one that hovers
add(shared.PlaneConfig, "PlaneConfig.TopSpeed =", "\n\t", "\n\tHARRIER = 1200,")
add(shared.PlaneConfig, "PlaneConfig.Turn =", "\n\t", "\n\tHARRIER = 1.05,")
add(shared.PlaneConfig, "PlaneConfig.Health =", "\n\t", "\n\tHARRIER = 95,")
add(shared.ShopCatalog, 'Id = "plane_f16"', "\t\t\t{ Id", '\t\t\t{ Id = "plane_harrier", Slot = "Plane", Title = "Harrier", Text = "Взлетает и садится вертикально, может висеть", Price = 30000, Image = "" },\n')
add(client.Hangar, 'real("F15"),', "\n}", '\n\treal("HARRIER"),')

-- ===== moving parts =====
local parts = client.JetParts
add(parts, "local KINDS: { [string]: Kind } = {", "\n}\n", "\n\t-- the small wheels below the wings (GearSide*) have no attribute Wheels: folded back they stay outside, as on the real jet"
	.. "\n\tHARRIER = { Legs = { GearNose = rad(96), GearMain = -rad(92), GearSideL = -rad(84), GearSideR = -rad(84) }, Smoke = true, Vector = true },")
after(parts, "\tFins: number?, -- the whole fins turn, by this much of what a rudder does\n", "\tVector: boolean?, -- Vector* = nozzles that turn down for the hover\n")
after(parts, "sweep: number?, -- sweep: 0 = spread, 1 = back\n", "\tvector: number, blow: { ParticleEmitter }, dust: ParticleEmitter?, look: number, -- vector: degrees of the nozzles; blow: their gas; dust: on the ground below\n")
swap(parts, "gear = if jet.Parent and jet.Parent.Name == \"ParkedJets\" then 1 else 0, shown = nil,\n",
	"gear = if jet.Parent and jet.Parent.Name == \"ParkedJets\" then 1 else 0, shown = nil,\n\t\tvector = 0, blow = {}, look = 0,\n")
add(parts, "local function make(jet: Model): State?", "\tfor _, at in if kind.Smoke then", [==[
	if kind.Vector then
		for name, hinge in s.hinges do -- the gas leaves the mouth and turns with the nozzle
			if string.match(name, "^Vector") and hinge.Part1 then
				local front = string.match(name, "^VectorF") ~= nil
				local fx = smoke(hinge.Part1, Vector3.zero)
				local mouth = Vector3.new((if front then 2.03 else 1.73) * math.sign(hinge.C0.X), if front then -1.59 else -1.7, if front then -1.25 else 1.9)
				local at = fx.Parent :: Attachment
				at.Name, at.CFrame = "HoverGas", (hinge.C0 * hinge.C1:Inverse()):Inverse() * CFrame.new(mouth)
				fx.Color, fx.Transparency = ColorSequence.new(Color3.fromRGB(190, 190, 186)), NumberSequence.new(0.8, 1)
				fx.Lifetime, fx.Rate = NumberRange.new(0.16, 0.26), 30
				table.insert(s.blow, fx)
			end
		end
	end
]==])
add(parts, "local function make(jet: Model): State?", "local function turn(s: State", [==[
-- the gas of the nozzles on the ground or on the water below a hovering jet
local below = RaycastParams.new()
below.FilterType, below.FilterDescendantsInstances = Enum.RaycastFilterType.Exclude, {}
local function dust(s: State, dt: number)
	s.look -= dt
	if s.look > 0 then
		return
	end
	s.look = 0.1
	local seen = false
	if s.vector > 45 then
		local hit = workspace:Raycast(s.root.Position - Vector3.new(0, 5.5, 0), Vector3.new(0, -45, 0), below)
		if hit then
			local fx = s.dust
			if not fx then
				fx = smoke(workspace.Terrain :: any, Vector3.zero)
				fx.Color = ColorSequence.new(Color3.fromRGB(176, 170, 158))
				fx.Size, fx.Transparency = NumberSequence.new(2.5, 9), NumberSequence.new(0.72, 1)
				fx.Lifetime, fx.Rate, fx.Speed = NumberRange.new(0.5, 0.9), 45, NumberRange.new(26, 40)
				fx.EmissionDirection, fx.SpreadAngle, fx.VelocityInheritance, fx.Drag = Enum.NormalId.Front, Vector2.new(0, 180), 0, 2
				s.dust = fx
			end
			local at = (fx :: ParticleEmitter).Parent :: Attachment
			at.WorldPosition = hit.Position + Vector3.new(0, 0.8, 0)
			seen = true
		end
	end
	if s.dust and s.dust.Enabled ~= seen then
		s.dust.Enabled = seen
	end
end

]==])
add(parts, "local function move(s: State", "\t-- control surfaces: what the pilot", [==[
	if s.kind.Vector then
		-- the own jet knows its nozzles, of the others one sees how slow they fly
		local own = s.jet:GetAttribute("Nozzles")
		local v = s.root.AssemblyLinearVelocity
		local want = if s.own and typeof(own) == "number" then own else 88 * (1 - math.clamp((Vector2.new(v.X, v.Z).Magnitude - 70) / 70, 0, 1))
		s.vector += math.clamp(want - s.vector, -dt * 80, dt * 80)
		for _, name in { "VectorFL", "VectorFR", "VectorBL", "VectorBR" } do
			turn(s, name, rad(s.vector))
		end
		local flies = s.jet.Parent ~= nil and (s.jet.Parent.Name ~= "ParkedJets" or v.Magnitude > 3 or (s.own and (s.jet:GetAttribute("Throttle") or 0) :: number > 0.1))
		for _, fx in s.blow do
			if fx.Enabled ~= (flies and s.vector > 15) then
				fx.Enabled = not fx.Enabled
			end
		end
		if flies or s.dust then
			dust(s, if flies then dt else 1)
		end
		if s.dust and not flies then
			s.dust.Enabled = false
		end
	end
]==])
swap(parts, "\t\telse\n\t\t\tstates[jet] = nil\n", "\t\telse\n\t\t\tif s.dust then\n\t\t\t\t(s.dust.Parent :: Instance):Destroy()\n\t\t\tend\n\t\t\tstates[jet] = nil\n")

-- ===== flight =====
local flight = client.FlightClient
after(flight, 'local Planes = require(ReplicatedStorage.Shared:WaitForChild("PlaneConfig"))\n', 'local Hover = require(ReplicatedStorage.Shared:WaitForChild("HoverFlight")) -- vertical take-off and landing of the Harrier\n')
after(flight, 'local gearButton = Ui.FlightButton(touchRoot, "GearButton", "gear", "Шасси", 54, 284, 45)\n', 'ui.hoverButton, ui.hoverWord = Ui.FlightButton(touchRoot, "HoverButton", "up", "Зависнуть", 54, 346, 45)\nui.hoverButton.Visible = false -- only for planes that can\n')
after(flight, "gearButton.Activated:Connect(toggleGear)\n", "ui.hoverButton.Activated:Connect(function()\n\tui.toggleHover()\nend)\n")
after(flight, "\telseif not processed and input.KeyCode == Enum.KeyCode.E then\n\t\taskCatapult()\n", "\telseif not processed and input.KeyCode == Enum.KeyCode.H then\n\t\tui.toggleHover()\n")
swap(flight, '(if mouse.on then "клавиши" else "мышь")\nend\nrefreshHint', '(if mouse.on then "клавиши" else "мышь") .. (if Hover.Able then " · H: зависнуть" else "")\nend\nrefreshHint')
swap(flight, 'notice(if -vn < 22 then', 'notice(if Hover.On then "Отличная посадка!" elseif -vn < 22 then')
after(flight, 'toggleAuto = function()\n', [==[
	if Hover.On then -- in the hover: straight down, here
		if Hover.Sea and body and body.Position.Y < 600 and not Hover.Landing then
			notice("Под тобой море, сесть нельзя", 2)
		elseif not grounded and not catapult then
			Hover.Landing = not Hover.Landing
		end
		return
	end
]==])
add(flight, "toggleAuto = function()", "-- wanted turn and climb rates; also moves", [==[
-- hover <-> usual flight, in the air and on the ground (the Harrier)
ui.toggleHover = function()
	if not Hover.Able or not body or crashed or arrest or (catapult and catapult.state == "run") then
		return
	end
	stopAuto()
	catapult = nil
	if Hover.Toggle(grounded) then
		throttle = if grounded then 0 else 0.5
		climbAssist = false
	elseif not grounded then
		throttle = 1
		mouse.pitch = math.max(mouse.pitch, 0)
	end
end

]==])
after(flight, "\tlocal stickX, stickY, afterburner = readControls(dt)\n", [==[
	local push = Vector2.new(stickX, if Config.InvertPitch then stickY else -stickY) -- for the hover: right and forward
	if Hover.On and not catapult then
		local held = touchThrottle ~= 0 or throttleInput ~= nil or brakeHeld or key(Enum.KeyCode.X) or key(Enum.KeyCode.LeftShift)
			or (RunService:IsStudio() and player:GetAttribute("DebugThrottle") ~= nil)
		throttle = Hover.Throttle(throttle, held, grounded, dt)
		afterburner = false
	end
]==])
swap(flight, "\telseif manual or catapult or arrest then\n\t\tsyncAim(cf.LookVector)\n", "\telseif (manual and not (Hover.On and mouse.was)) or catapult or arrest then\n\t\tsyncAim(cf.LookVector)\n")
swap(flight, "if not auto and brakeHeld and throttle <= 0.001 and not grounded then", "if not auto and brakeHeld and throttle <= 0.001 and not grounded and not Hover.Active() then")
add(flight, "a slower pace: climbing and diving", "\taccel += groundForces(cf, v, accel, dt)", [==[
	if Hover.Active() and not catapult then
		accel = Hover.Force({
			cf = cf, v = v, air = accel, dt = dt, throttle = throttle, grounded = grounded,
			height = heightAboveGround - Airfield.GearHeight, sea = heightAboveGround >= cf.Position.Y - 0.01,
			ahead = push.Y, side = if mouse.was then push.X else 0,
		})
		if not Hover.Active() and not grounded then
			climbAssist = true -- the wing carries: on with a gentle climb
		end
	end
]==])
swap(flight, "\tif os.clock() - gearManualAt > 12 and not grounded then\n", "\tif Hover.On then\n\t\tif not gearDown and Hover.Blend > 0.5 and heightAboveGround < 110 then\n\t\t\tsetGear(true)\n\t\tend\n\telseif os.clock() - gearManualAt > 12 and not grounded then\n")
add(flight, "elseif arrest then\n\t\t\tyaw = 0", "\trates.AngularVelocity = Vector3.new(pitch, yaw, roll)", [==[
	if not grounded and Hover.Blend > 0 then
		local p, y, r = Hover.Turn(cf, if mouse.was then Vector2.new(mouse.yaw, mouse.pitch) else nil, push.X, heightAboveGround)
		pitch, yaw, roll = pitch + (p - pitch) * Hover.Blend, yaw + (y - yaw) * Hover.Blend, roll + (r - roll) * Hover.Blend
	end
]==])
swap(flight, 'jet:SetAttribute("Stall", not grounded and airTime > 2 and', 'jet:SetAttribute("Nozzles", if Hover.Able then Hover.Nozzles() else nil) -- JetParts turns them\n\t\tjet:SetAttribute("Stall", not Hover.Active() and not grounded and airTime > 2 and')
swap(flight, "stallLabel.Visible = not grounded and", "stallLabel.Visible = not Hover.Active() and not grounded and")
add(flight, 'else "Сесть на полосу")', '\tlocal guide = ""\n', [==[
	if Hover.Able then
		ui.hoverWord.Text = if Hover.On then "Лететь" else "Зависнуть"
		if Hover.On and not catapult then
			autoButton.Visible = not grounded and airTime > 2
			autoButton.Text = (if Hover.Landing then "Не садиться" else "Сесть здесь") .. (if usingTouch() then "" else " (L)")
		end
	end
]==])
swap(flight, "\t\tguide = noticeText\n\telseif grounded then\n", "\t\tguide = noticeText\n\telseif Hover.Active() and not catapult and not (grounded and damageFactor() < 1) then\n\t\tguide = Hover.Guide(grounded, usingTouch())\n\telseif grounded then\n")
after(flight, "\tcatapultButton.Visible = false\n\tauto = nil\n", "\tHover.Reset(false, false)\n")
after(flight, "\tsetGear(onGround)\n\tcrashed = false\n", "\tHover.Reset(Planes.Kind(model).Hover == true, onGround) -- it starts from the runway straight up\n\tui.hoverButton.Visible = Hover.Able\n\trefreshHint()\n")
after(flight, "\t\tarrest, lastHookZ, launched = nil, nil, false\n\t\tsetGear(true)\n", "\t\tHover.Reset(Hover.Able, false)\n")

local count = 0
for s, text in new do
	local ok, why = loadstring(text)
	assert(ok, s.Name .. " does not compile: " .. tostring(why))
end
for s, text in new do -- only when all places were found
	local copy = s:Clone()
	copy.Name = s.Name .. "_before_harrier"
	if copy:IsA("LocalScript") or copy:IsA("Script") then
		copy.Enabled = false
	end
	if not backup:FindFirstChild(copy.Name) then
		copy.Parent = backup
	end
	SES:UpdateSourceAsync(s, function() return text end)
	count += 1
end
return count
