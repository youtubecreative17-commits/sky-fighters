--!strict
-- Vertical take-off, hover and landing (so far only the Harrier: PlaneConfig.Planes.<Id>.Hover).
-- FlightClient asks this module every step; there is only one own jet, so the state lives here.
-- On = the pilot wants to hover. Blend = how much the nozzles carry the jet: 1 hover, 0 the usual flight.
-- From the hover to the usual flight the jet first runs forward: the nozzles turn back as the wing takes over.
local Flight = require(script.Parent:WaitForChild("FlightConfig"))
local Airfield = require(script.Parent:WaitForChild("AirfieldConfig"))

local UP, DOWN = 38, 26 -- studs/s, fastest climb and descent in the hover
local AHEAD, BACK, SIDE = 105, 32, 32 -- studs/s
local BRAKE = 85 -- studs/s^2, how hard the jet slows down when it goes into the hover at speed
local RUN = 95 -- studs/s^2, pushes the jet forward when it leaves the hover
local WING = 230 * Flight.Pace -- studs/s: from here the wing carries the jet alone
local INTO, OUT = 1.5, 0.7 -- seconds the nozzles need
local CEILING = 900 -- studs, no climb above this in the hover
local SEA = 18 -- studs, it does not go lower over the sea by itself

local Hover = { Able = false, On = false, Blend = 0, Landing = false, Sea = false, Since = 0, Lean = 0, Push = 0 }

function Hover.Reset(able: boolean, on: boolean)
	Hover.Able, Hover.On, Hover.Landing = able, able and on, false
	Hover.Blend = if Hover.On then 1 else 0
	Hover.Since, Hover.Lean, Hover.Push = os.clock(), 0, 0
end

-- returns true when the jet hovers from now on
function Hover.Toggle(grounded: boolean): boolean
	Hover.On, Hover.Landing, Hover.Since = not Hover.On, false, os.clock()
	if grounded then
		Hover.Blend = if Hover.On then 1 else 0
	end
	return Hover.On
end

function Hover.Active(): boolean
	return Hover.On or Hover.Blend > 0
end

-- + and − move the jet up and down while they are held; let go = it keeps its height
function Hover.Throttle(throttle: number, held: boolean, grounded: boolean, dt: number): number
	if held then
		Hover.Landing = Hover.Landing and throttle < 0.45
		return throttle
	elseif Hover.Landing then
		return if grounded then 0 else throttle
	end
	local rest = if grounded then 0 else 0.5
	return throttle + (rest - throttle) * (1 - math.exp(-dt * 5))
end

export type Now = {
	cf: CFrame, v: Vector3, air: Vector3, -- air: acceleration of wing, drag and engine in the usual flight
	dt: number, throttle: number, height: number, sea: boolean, grounded: boolean, -- height: of the wheels
	ahead: number, side: number, -- what the pilot wants, -1..1
}

local function limit(v: Vector3, most: number): Vector3
	return if v.Magnitude > most then v.Unit * most else v
end

-- the acceleration of the jet, without the wheels
function Hover.Force(n: Now): Vector3
	Hover.Sea = n.sea
	if n.grounded then
		Hover.Landing = false
	end
	if n.grounded and not Hover.On then
		Hover.Blend = 0
		return n.air
	end
	local look = n.cf.LookVector * Vector3.new(1, 0, 1)
	look = if look.Magnitude > 0.05 then look.Unit else Vector3.zAxis
	local right = look:Cross(Vector3.yAxis)
	local flat = Vector3.new(n.v.X, 0, n.v.Z)
	local goal = if Hover.On then 1 else 1 - math.clamp((flat:Dot(look) - 40) / (WING - 40), 0, 1)
	Hover.Blend += math.clamp(goal - Hover.Blend, -n.dt / OUT, n.dt / INTO)
	local b = Hover.Blend
	if b <= 0 then
		return n.air
	end

	local push, climb
	if Hover.On then
		local want = look * (n.ahead * (if n.ahead > 0 then AHEAD else BACK)) + right * (n.side * SIDE)
		push = limit((want - flat) * 1.6, if flat.Magnitude > 130 then BRAKE else 60)
		climb = if n.throttle > 0.55 then (n.throttle - 0.55) / 0.45 * UP elseif n.throttle < 0.45 then (n.throttle - 0.45) / 0.45 * DOWN else 0
		climb = if Hover.Landing then -DOWN else climb
		climb = math.min(climb, (CEILING - n.cf.Position.Y) * 0.5)
		-- softly to the ground, and not into the sea
		climb = math.max(climb, if n.sea then (SEA - n.height) * 0.6 else -(5 + math.max(n.height, 0) * 0.4))
	else
		push = look * RUN - right * (flat:Dot(right) * 2)
		climb = 7
	end
	Hover.Push += (push:Dot(look) - Hover.Push) * math.min(1, n.dt * 4)
	Hover.Lean += (push:Dot(right) - Hover.Lean) * math.min(1, n.dt * 4)
	if n.grounded and climb <= 0 then
		return Vector3.zero -- stands on its wheels
	end
	if n.grounded then
		push = Vector3.zero -- straight up first
	end
	local g = workspace.Gravity
	local own = n.air * (1 - b)
	local lift = math.clamp(g + math.clamp((climb - n.v.Y) * 3.5, -70, 70) - own.Y, 0, (g + 70) * math.min(1, b * 2))
	return own + push * b + Vector3.new(0, lift, 0)
end

-- turning rates (pitch, yaw, roll) that keep the jet level; aim = where the mouse looks (yaw, pitch), without it the stick turns the nose
function Hover.Turn(cf: CFrame, aim: Vector2?, stick: number, height: number): (number, number, number)
	local nose = math.asin(math.clamp(cf.LookVector.Y, -1, 1))
	local bank = math.atan2(-cf.RightVector.Y, cf.UpVector.Y)
	local yaw = -stick * 0.95
	local want = if Hover.On then -math.clamp(Hover.Push / 450, -0.12, 0.12) else 0.07
	if aim then
		local heading = math.atan2(-cf.LookVector.X, -cf.LookVector.Z)
		yaw = math.clamp(((aim.X - heading + math.pi) % (2 * math.pi) - math.pi) * 2.6, -1.2, 1.2)
		want += if Hover.On then math.clamp(aim.Y, -0.3, 0.2) else 0
	end
	if height < 25 then -- never into the ground with the nose
		want = math.clamp(want, -0.05, 0.1)
	end
	local lean = math.clamp(Hover.Lean / 260 - yaw * 0.12, -0.28, 0.28)
	return math.clamp((want - nose) * 3.2, -1, 1), yaw, math.clamp((bank - lean) * 4, -2, 2)
end

-- angle of the nozzles in degrees: 0 back, 90 down
function Hover.Nozzles(): number
	return math.round(Hover.Blend * 88 - (if Hover.On then math.clamp(Hover.Push / 60, -1, 1) * 10 * Hover.Blend else 0))
end

function Hover.Guide(grounded: boolean, touch: boolean): string
	if not Hover.On then
		return "Разгон"
	elseif grounded then
		return if touch then "Держи + для взлёта вверх" else "Держи X для взлёта вверх · H: обычный взлёт"
	elseif Hover.Landing then
		return "Сажусь здесь"
	elseif os.clock() - Hover.Since < 12 then
		return if touch then "Стик: лететь и поворачивать · + выше · − ниже" else "W/S: вперёд и назад · X/Z: выше и ниже · H: лететь"
	end
	return "Висение"
end

return Hover
