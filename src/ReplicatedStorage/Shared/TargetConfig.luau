--!strict
-- Settings of rockets and destructible objectives (shared by server and clients).
local AimMath = require(script.Parent:WaitForChild("AimMath"))

local C = {
	-- rockets
	MaxRockets = 4, -- for a jet whose template has no attribute Rockets (each plane has its own number, 4 to 12)
	ReloadTime = 8, -- seconds after the last launch, then the whole load is back
	FireInterval = 0.35, -- between two launches
	RocketDamage = 150, -- to objectives; jets take CombatConfig.RocketDamage
	StartBoost = 160, -- added to the speed of the jet
	Accel = 700,
	MaxSpeed = 1150,
	Life = 6,
	HomingSpeed = 850, -- a rocket that follows a jet is slower, so there is time to react
	HomingTurn = 1.1, -- rad/s
	HomingSync = 0.15, -- seconds between corrections for the clients
	Rails = { Vector3.new(-9, -3, 2), Vector3.new(9, -3, 2) },
	RocketRadius = 2.5, -- thickness of the flying rocket
	BlastRadius = 20, -- a miss this close to a building still hurts it
	Converge = 1000, -- rockets from both wings meet at this distance, where the cross is drawn
	ServerAngleDeg = 25, -- how far the cross may be from the nose (the server checks)
	-- objectives
	DamagedAt = 0.5, -- part of health where the damaged look appears
	SwapDelay = 0.6, -- the ruins appear behind the first blasts
	BarTime = 3, -- seconds the health bar stays after a hit
}

-- Where things burn: x right, y back, z up in model axes (as in Blender), then size.
-- Damaged and Destroyed: fire and smoke; Blast: explosions at the moment of destruction; Steam: calm smoke of a working plant.
C.Points = {
	Refinery = {
		Center = { 0, 0, 40 },
		Damaged = { { -34, 54, 66, 1 }, { -56, -34, 12, 1.3 }, { 132, 92, 104, 0.7 } },
		Destroyed = { { -112, -60, 14, 1.8 }, { -10, 46, 40, 2 }, { 98, -62, 20, 1.5 }, { 100, 48, 18, 1.6 }, { -30, -92, 8, 1 } },
		Blast = { { -56, -34, 20, 1.6 }, { -112, -34, 20, 1.6 }, { -8, 42, 60, 2 }, { 98, -40, 24, 1.8 }, { -112, -88, 20, 1.6 }, { 84, 52, 30, 1.5 }, { 98, -86, 24, 1.8 }, { -34, 54, 100, 1.6 }, { 126, 42, 30, 1.4 }, { 0, 6, 20, 2.4 } },
		Steam = { { 126, 42, 88, 0.6 } },
	},
	PowerPlant = {
		Center = { 0, 0, 50 },
		Damaged = { { -18, 72, 96, 1.3 }, { 56, -60, 46, 1 }, { 2, -92, 8, 0.8 }, { 150, -30, 146, 0.8 } },
		Destroyed = { { -72, -40, 14, 2 }, { 50, -34, 26, 2 }, { -18, 72, 44, 1.8 }, { -118, 62, 40, 1.4 }, { 0, -95, 6, 1 } },
		Blast = { { 50, -34, 50, 2.2 }, { -72, -40, 24, 2 }, { -18, 72, 60, 2.2 }, { -118, 62, 60, 2.2 }, { 150, 20, 60, 1.4 }, { -110, -98, 14, 1.2 }, { 150, -30, 60, 1.4 }, { 0, -95, 10, 1.4 }, { 82, 62, 100, 1.8 }, { 20, -20, 20, 2.6 } },
		Steam = { { -118, 62, 130, 2.4 }, { -18, 72, 130, 2.4 }, { 82, 62, 130, 2.4 }, { 150, 20, 203, 1 }, { 150, -30, 203, 1 } },
	},
	OilRig = {
		Center = { 10, 0, 76 },
		Damaged = { { 56, -8, 86, 1.1 }, { 30, -62, 50, 0.9 }, { 24, 6, 138, 0.7 } },
		Destroyed = { { 10, -30, 60, 1.9 }, { -20, 36, 62, 1.5 }, { -60, -18, 64, 1.3 }, { 50, 10, 48, 1.8 } },
		Blast = { { 20, 10, 100, 2 }, { 56, 34, 84, 1.6 }, { -60, -18, 70, 1.8 }, { 74, -52, 60, 1.4 }, { 20, -34, 84, 1.6 }, { 0, 0, 48, 2.6 }, { 62, 46, 40, 1.4 }, { 56, -8, 84, 1.8 } },
		Steam = {},
	},
	RadarStation = {
		Center = { 0, 0, 34 },
		Damaged = { { -22, -8, 62, 0.9 }, { 5, -54, 14, 0.7 } },
		Destroyed = { { -30, 18, 20, 1.5 }, { 18, -40, 10, 1.3 }, { 66, 1, 4, 0.8 } },
		Blast = { { -30, 10, 50, 2 }, { 18, -40, 18, 1.5 }, { 44, 38, 24, 1.3 }, { 74, 62, 40, 0.9 }, { 2, 52, 40, 1.2 }, { -52, -42, 10, 1.1 }, { 0, 0, 14, 2 } },
		Steam = {},
	},
}

-- model point -> world
function C.World(pivot: CFrame, p: { number }): Vector3
	return pivot:PointToWorldSpace(Vector3.new(-p[1], p[3], p[2]))
end

-- one step of a rocket that follows a jet at `at` flying with the speed `v`
function C.Home(pos: Vector3, dir: Vector3, speed: number, at: Vector3, v: Vector3, dt: number): (Vector3, Vector3, number)
	speed = if speed > C.HomingSpeed then math.max(C.HomingSpeed, speed - C.Accel * dt) else math.min(C.HomingSpeed, speed + C.Accel * dt)
	local way = at + v * math.min((at - pos).Magnitude / speed, 1.5) - pos
	if way.Magnitude > 1 then
		dir = AimMath.Turn(dir, way.Unit, C.HomingTurn * dt)
	end
	return pos + dir * speed * dt, dir, speed
end

-- one step of flight, the same on the server and on clients
function C.Step(pos: Vector3, dir: Vector3, speed: number, dt: number): (Vector3, Vector3, number)
	speed = if speed > C.MaxSpeed then speed else math.min(C.MaxSpeed, speed + C.Accel * dt)
	return pos + dir * speed * dt, dir, speed
end

-- enemy airbase: one look per kind, the same for every copy (Hangar1 / Hangar2, Jet1..4)
do
	local P = C.Points
	local K = {
		AirbaseHangar = { Center = { 0, 0, 22 }, Damaged = { { -20, -10, 40, 1 }, { 25, 15, 30, 0.8 } }, Destroyed = { { 0, 0, 8, 1.8 }, { -30, 20, 6, 1.2 }, { 30, -10, 6, 1.2 } },
			Blast = { { 0, 0, 22, 2.2 }, { -30, 0, 15, 1.6 }, { 30, 0, 15, 1.6 }, { 0, -40, 10, 1.4 } }, Steam = {} },
		AirbaseTower = { Center = { 4, 4, 40 }, Damaged = { { 6, 10, 74, 0.8 }, { 0, -6, 12, 0.7 } }, Destroyed = { { 6, 10, 30, 1.3 }, { -16, 24, 6, 1 }, { 0, -6, 6, 1.1 } },
			Blast = { { 6, 10, 75, 1.6 }, { 6, 10, 40, 1.4 }, { 0, -6, 10, 1.6 } }, Steam = {} },
		AirbaseRadar = { Center = { 0, 0, 40 }, Damaged = { { 0, 0, 58, 0.8 } }, Destroyed = { { 20, -26, 5, 1.1 }, { 0, 0, 10, 0.8 } }, Blast = { { 0, 0, 58, 1.8 }, { 0, 0, 25, 1.2 } }, Steam = {} },
		AirbaseFuel = { Center = { 0, 0, 12 }, Damaged = { { 0, 0, 22, 1.4 }, { -34, 0, 24, 0.8 } }, Destroyed = { { -34, 0, 8, 1.6 }, { 0, 0, 8, 1.8 }, { 34, 0, 8, 1.6 } },
			Blast = { { -34, 0, 14, 2 }, { 0, 0, 14, 2.4 }, { 34, 0, 14, 2 }, { 0, 0, 30, 2.6 } }, Steam = {} },
		AirbaseStore = { Center = { 0, 0, 8 }, Damaged = { { -14, 6, 16, 0.8 }, { 30, -14, 10, 0.7 } }, Destroyed = { { -14, 6, 6, 1.3 }, { 28, 0, 4, 1 } }, Blast = { { -14, 6, 10, 1.6 }, { 30, 0, 8, 1.2 } }, Steam = {} },
		AirbaseJet = { Center = { 0, 0, 4 }, Damaged = { { 4, 4, 7, 0.5 } }, Destroyed = { { 0, 0, 3, 0.9 } }, Blast = { { 0, 0, 4, 1.2 } }, Steam = {} },
	}
	P.AirbaseHangar1, P.AirbaseHangar2 = K.AirbaseHangar, K.AirbaseHangar
	P.AirbaseTower, P.AirbaseRadar, P.AirbaseFuel, P.AirbaseStore = K.AirbaseTower, K.AirbaseRadar, K.AirbaseFuel, K.AirbaseStore
	for i = 1, 4 do
		P["AirbaseJet" .. i] = K.AirbaseJet
	end
end

-- military base (third group)
do
	local P = C.Points
	local K = {
		HQ = { Center = { 0, 0, 20 }, Damaged = { { -38, -26, 14, 1.1 }, { 0, 6, 34, 0.9 }, { 50, 10, 8, 0.7 } }, Destroyed = { { 0, 0, 8, 1.9 }, { -30, 10, 6, 1.3 }, { 30, -10, 6, 1.3 } },
			Blast = { { 0, 0, 20, 2.4 }, { -40, 0, 12, 1.6 }, { 40, 0, 12, 1.6 }, { -8, 6, 50, 1.6 } }, Steam = {} },
		Barracks = { Center = { 0, 0, 9 }, Damaged = { { -18, -12, 12, 0.9 }, { 28, -12, 6, 0.7 } }, Destroyed = { { -20, 0, 5, 1.3 }, { 25, 0, 5, 1.1 } }, Blast = { { 0, 0, 10, 1.8 }, { -30, 0, 8, 1.3 }, { 30, 0, 8, 1.3 } }, Steam = {} },
		Garage = { Center = { 0, 0, 10 }, Damaged = { { 15, -22, 10, 1 }, { -24, 0, 20, 0.8 } }, Destroyed = { { -30, 0, 5, 1.5 }, { 30, 0, 5, 1.4 } }, Blast = { { 0, 0, 12, 2.2 }, { -40, 0, 10, 1.5 }, { 40, 0, 10, 1.5 } }, Steam = {} },
		Radio = { Center = { 0, 0, 40 }, Damaged = { { 0, 0, 70, 0.7 } }, Destroyed = { { 6, -30, 4, 1 }, { 0, 0, 20, 0.8 } }, Blast = { { 0, 0, 70, 1.6 }, { 0, 0, 30, 1.3 } }, Steam = {} },
		Radome = { Center = { 0, 0, 16 }, Damaged = { { 0, 0, 24, 0.8 } }, Destroyed = { { 16, -18, 4, 1 }, { 0, 0, 6, 0.9 } }, Blast = { { 0, 0, 22, 1.7 }, { 0, 0, 8, 1.2 } }, Steam = {} },
		Fuel = { Center = { 0, 0, 12 }, Damaged = { { 17, 0, 20, 1.4 }, { -17, 0, 22, 0.7 } }, Destroyed = { { -17, 0, 8, 1.7 }, { 17, 0, 8, 1.7 } }, Blast = { { -17, 0, 14, 2.2 }, { 17, 0, 14, 2.2 }, { 0, 0, 30, 2.6 } }, Steam = {} },
		Store = { Center = { 0, 0, 8 }, Damaged = { { -30, -12, 8, 0.8 }, { 32, -16, 10, 0.6 } }, Destroyed = { { -14, 6, 5, 1.3 }, { 32, 0, 4, 1 } }, Blast = { { -14, 6, 10, 1.6 }, { 32, 0, 8, 1.2 } }, Steam = {} },
		Tank = { Center = { 0, 0, 3 }, Damaged = { { 0, 2, 5, 0.5 } }, Destroyed = { { 0, 0, 3, 0.8 } }, Blast = { { 0, 0, 3, 1.1 } }, Steam = {} },
		Heli = { Center = { 0, 0, 4 }, Damaged = { { 0, 0, 6, 0.5 } }, Destroyed = { { 0, 2, 2, 0.9 } }, Blast = { { 0, 0, 4, 1.2 } }, Steam = {} },
	}
	P.MilHQ, P.MilBarracks1, P.MilBarracks2, P.MilGarage = K.HQ, K.Barracks, K.Barracks, K.Garage
	P.MilRadio, P.MilRadome, P.MilFuel, P.MilStore = K.Radio, K.Radome, K.Fuel, K.Store
	for i = 1, 3 do
		P["MilTank" .. i] = K.Tank
	end
	for i = 1, 2 do
		P["MilApc" .. i], P["MilHeli" .. i] = K.Tank, K.Heli
	end
end

-- military factory (fourth group)
do
	local P = C.Points
	local K = {
		Main = { Center = { 0, 0, 30 }, Damaged = { { -46, -40, 24, 1.2 }, { 40, -40, 14, 1 }, { 0, -4, 60, 1 } }, Destroyed = { { 0, 0, 10, 2.2 }, { -45, 10, 6, 1.5 }, { 45, -10, 6, 1.5 } },
			Blast = { { 0, 0, 25, 2.6 }, { -50, 0, 15, 1.8 }, { 50, 0, 15, 1.8 }, { 0, -4, 60, 2 } }, Steam = {} },
		Boiler = { Center = { 0, 0, 30 }, Damaged = { { 26, -36, 18, 1.1 }, { 20, 26, 150, 1.3 } }, Destroyed = { { 0, -16, 8, 1.8 }, { -20, 26, 50, 1.2 }, { 30, -50, 6, 1.1 } },
			Blast = { { 0, -16, 20, 2.4 }, { -20, 26, 120, 1.8 }, { 20, 26, 120, 1.8 }, { 20, 26, 60, 1.6 } }, Steam = { { -20, 26, 203, 2 }, { 20, 26, 203, 2 } } },
		Hall = { Center = { 0, 0, 16 }, Damaged = { { -42, -35, 18, 1.2 }, { 50, 35, 15, 0.9 } }, Destroyed = { { -50, 0, 6, 1.7 }, { 0, 0, 6, 1.5 }, { 55, 0, 6, 1.6 } },
			Blast = { { 0, 0, 20, 2.4 }, { -55, 0, 15, 1.8 }, { 55, 0, 15, 1.8 } }, Steam = {} },
		Tanks = { Center = { 0, 0, 18 }, Damaged = { { -42, 0, 30, 1.5 }, { 0, 0, 34, 0.8 } }, Destroyed = { { -42, 0, 8, 1.8 }, { 0, 0, 8, 1.8 }, { 42, 0, 8, 1.8 } },
			Blast = { { -42, 0, 18, 2.4 }, { 0, 0, 18, 2.4 }, { 42, 0, 18, 2.4 }, { 0, 0, 40, 2.8 } }, Steam = {} },
		Store = { Center = { 0, 0, 12 }, Damaged = { { -32, -30, 10, 1 }, { 20, -10, 24, 0.8 } }, Destroyed = { { -30, 0, 5, 1.4 }, { 30, 0, 5, 1.3 } }, Blast = { { 0, 0, 14, 2 }, { -40, 0, 10, 1.4 }, { 40, 0, 10, 1.4 } }, Steam = {} },
		Gen = { Center = { 0, 0, 6 }, Damaged = { { -14, 2, 14, 0.7 } }, Destroyed = { { 0, 0, 4, 1.1 } }, Blast = { { -6, 0, 6, 1.5 }, { 14, 0, 8, 1.2 } }, Steam = {} },
		Truck = { Center = { 0, 0, 4 }, Damaged = { { 0, -5, 6, 0.5 } }, Destroyed = { { 0, 0, 3, 0.9 } }, Blast = { { 0, 0, 4, 1.2 } }, Steam = {} },
	}
	P.FacMain, P.FacBoiler, P.FacTanks = K.Main, K.Boiler, K.Tanks
	for i = 1, 3 do
		P["FacHall" .. i], P["FacTruck" .. i] = K.Hall, K.Truck
	end
	for i = 1, 2 do
		P["FacStore" .. i], P["FacGen" .. i] = K.Store, K.Gen
	end
end

-- ammo depot (fifth group)
do
	local P = C.Points
	local K = {
		Hall = { Center = { 0, 0, 14 }, Damaged = { { -14, -30, 20, 1.1 }, { 12, 30, 18, 0.9 } }, Destroyed = { { 0, -30, 6, 1.8 }, { 0, 10, 6, 1.6 }, { 0, 40, 5, 1.3 } },
			Blast = { { 0, 0, 16, 2.8 }, { 0, -40, 12, 2 }, { 0, 40, 12, 2 }, { 0, 0, 40, 2.2 } }, Steam = {} },
		Mag = { Center = { 0, 0, 10 }, Damaged = { { 0, -26, 10, 0.9 }, { 0, 6, 22, 0.7 } }, Destroyed = { { 0, -10, 6, 1.6 }, { 0, 14, 5, 1.1 } },
			Blast = { { 0, 0, 12, 2.6 }, { 0, -28, 8, 1.8 }, { 0, 0, 34, 2 } }, Steam = {} },
		Shed = { Center = { 0, 0, 10 }, Damaged = { { -20, -14, 12, 0.9 }, { 24, 4, 18, 0.7 } }, Destroyed = { { -16, 0, 5, 1.3 }, { 20, 0, 5, 1.1 } }, Blast = { { 0, 0, 12, 1.9 }, { -24, 0, 8, 1.3 }, { 24, 0, 8, 1.3 } }, Steam = {} },
		Stack = { Center = { 0, 0, 5 }, Damaged = { { -10, 0, 9, 0.8 } }, Destroyed = { { -8, 0, 3, 1.2 }, { 10, 0, 3, 1 } }, Blast = { { 0, 0, 6, 2.1 }, { -14, 0, 4, 1.4 }, { 14, 0, 4, 1.4 } }, Steam = {} },
		Truck = { Center = { 0, 0, 4 }, Damaged = { { 0, -5, 6, 0.5 } }, Destroyed = { { 0, 0, 3, 0.9 } }, Blast = { { 0, 0, 4, 1.5 } }, Steam = {} },
	}
	P.AmmoHall = K.Hall
	for i = 1, 4 do
		P["AmmoMag" .. i], P["AmmoStack" .. i] = K.Mag, K.Stack
	end
	for i = 1, 2 do
		P["AmmoShed" .. i], P["AmmoTruck" .. i] = K.Shed, K.Truck
	end
end

-- fuel station (sixth group): 2-3 flashes, fire, long smoke
do
	local P = C.Points
	local function tank(h, r, k)
		return { Center = { 0, 0, h / 2 }, Damaged = { { r * 0.5, -r * 0.4, h, 1.2 * k }, { -r * 0.6, 0, h * 0.5, 0.8 * k } },
			Destroyed = { { 0, 0, 6, 2 * k }, { r * 0.6, r * 0.3, 4, 1.4 * k }, { -r * 0.6, -r * 0.4, 4, 1.4 * k } },
			Blast = { { 0, 0, h * 0.6, 2.4 * k }, { 0, 0, h + 8, 2.8 * k }, { r * 0.7, 0, h * 0.3, 1.8 * k } }, Steam = {} }
	end
	P.FuelLarge = tank(27, 30, 1.3)
	P.FuelMed1, P.FuelMed2 = tank(35, 19, 1), tank(35, 19, 1)
	P.FuelTall1, P.FuelTall2 = tank(45, 12, 0.9), tank(45, 12, 0.9)
	P.FuelSphere = tank(33, 15, 1.1)
	P.FuelPump = { Center = { 0, 0, 8 }, Damaged = { { -8, -4, 14, 0.8 } }, Destroyed = { { 0, 0, 5, 1.3 }, { 8, 4, 4, 1 } }, Blast = { { 0, 0, 10, 1.9 }, { 10, -8, 6, 1.3 } }, Steam = {} }
	P.FuelRack = { Center = { 0, 0, 6 }, Damaged = { { 10, 0, 10, 0.9 } }, Destroyed = { { -10, 0, 4, 1.4 }, { 10, 0, 4, 1.4 } }, Blast = { { 0, 0, 8, 2.1 }, { -14, 0, 6, 1.5 }, { 14, 0, 6, 1.5 } }, Steam = {} }
end

-- small posts (seventh group)
do
	local P = C.Points
	local K = {
		R = { Center = { 0, 0, 30 }, Damaged = { { 0, 0, 60, 0.6 }, { -18, -18, 8, 0.6 } }, Destroyed = { { -18, -18, 4, 1 }, { 0, 0, 6, 0.8 } }, Blast = { { 0, 0, 60, 1.5 }, { 0, 0, 20, 1.3 }, { -18, -18, 6, 1.2 } }, Steam = {} },
		B = { Center = { 0, 0, 6 }, Damaged = { { 10, -20, 6, 0.8 } }, Destroyed = { { 0, -10, 4, 1.4 }, { 10, 10, 6, 0.9 } }, Blast = { { 0, 0, 8, 2 }, { 0, -24, 4, 1.4 } }, Steam = {} },
		S = { Center = { 0, 0, 6 }, Damaged = { { 0, 4, 9, 0.6 } }, Destroyed = { { 0, 0, 3, 1 } }, Blast = { { 0, 4, 10, 1.6 }, { 0, -6, 4, 1.2 } }, Steam = {} },
		W = { Center = { 0, 0, 5 }, Damaged = { { -10, 0, 8, 0.8 } }, Destroyed = { { -8, 0, 3, 1.2 }, { 12, 0, 3, 1 } }, Blast = { { 0, 0, 6, 1.8 }, { 14, 0, 4, 1.2 } }, Steam = {} },
		T = { Center = { 0, 0, 20 }, Damaged = { { 0, 0, 38, 0.5 } }, Destroyed = { { 2, -8, 3, 0.8 } }, Blast = { { 0, 0, 38, 1.3 }, { 0, 0, 10, 0.9 } }, Steam = {} },
	}
	for _, n in { "R1", "R2", "R3", "B1", "B2", "B3", "S1", "S2", "S3", "W1", "W2", "W3", "T1", "T2", "T3", "T4", "T5" } do
		P["Post" .. n] = K[n:sub(1, 1)]
	end
end

-- new port (eighth group)
do
	local P = C.Points
	P.PortShip82 = { Center = { 0, 0, 14 }, Damaged = { { 0, -20, 26, 1.2 }, { 4, 30, 12, 0.9 } }, Destroyed = { { 0, -20, 10, 2 }, { 0, 20, 8, 1.6 }, { 0, 45, 6, 1.2 } },
		Blast = { { 0, -20, 20, 2.6 }, { 0, 20, 12, 2.2 }, { 0, -45, 10, 1.8 }, { 0, 0, 34, 2 } }, Steam = {} }
	local Crane = { Center = { 0, 0, 30 }, Damaged = { { 0, 0, 40, 0.9 } }, Destroyed = { { 0, 0, 6, 1.3 }, { 0, -30, 4, 1 } }, Blast = { { 0, 0, 40, 1.8 }, { 0, -40, 46, 1.4 }, { 0, 0, 10, 1.4 } }, Steam = {} }
	local Cont = { Center = { 0, 0, 12 }, Damaged = { { -10, 10, 24, 0.8 } }, Destroyed = { { 0, 0, 6, 1.4 }, { 10, -20, 4, 1 } }, Blast = { { 0, 0, 16, 2 }, { 0, -22, 10, 1.4 }, { 0, 22, 10, 1.4 } }, Steam = {} }
	local Store = { Center = { 10, -8, 12 }, Damaged = { { -30, -20, 20, 1 }, { 40, 0, 18, 0.8 } }, Destroyed = { { -30, -8, 6, 1.6 }, { 20, -8, 6, 1.5 }, { 60, -8, 5, 1.1 } }, Blast = { { 10, -8, 16, 2.4 }, { -40, -8, 12, 1.7 }, { 60, -8, 12, 1.7 } }, Steam = {} }
	P.PortCrane1, P.PortCrane2 = Crane, Crane
	P.PortCont1, P.PortCont2, P.PortCont3 = Cont, Cont, Cont
	P.PortStoreB, P.PortStoreY = Store, Store
end

-- new coastal city (ninth group): one look per building kind, made on first use
do
	local City2Height = { EA = 196, EB = 140, EC = 133, ED = 112, EE = 124, EF = 62, EG = 74, EH = 55, EI = 42, EJ = 82, EK = 28, EL = 9, EM = 34, EN = 23, ES = 46, EW = 56, KA = 46, KC = 58, KD = 37, KE = 71, KF = 50, KG = 105, KH = 43, KI = 20, KJ = 24, KK = 15, KL = 20, KM = 16, KN = 5, KO = 21, KP = 44, KQ = 24, KR = 21, KS = 46, CM = 22, CA = 9, CG = 17 }
	local made = {}
	setmetatable(C.Points, {
		__index = function(_, name)
			if type(name) ~= "string" or name:sub(1, 4) ~= "City" then
				return nil
			end
			local kind = name:sub(5, 6)
			local h = City2Height[kind]
			if not h then
				return nil
			end
			if not made[kind] then
				local s = math.clamp(h / 30, 0.6, 1.8)
				made[kind] = { Center = { 0, 0, h / 2 }, Damaged = { { -6, -4, h * 0.7, 0.8 * s }, { 8, 4, h * 0.3, 0.6 * s } },
					Destroyed = { { 0, 0, 5, 1.4 * s }, { -10, 4, 3, 1 * s } }, Blast = { { 0, 0, h * 0.5, 2 * s }, { 0, 0, h * 0.9, 1.4 * s }, { 10, 0, 6, 1.2 * s } }, Steam = {} }
			end
			return made[kind]
		end,
	})
end

return C
