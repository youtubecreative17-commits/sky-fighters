--!strict
-- Settings of rockets and destructible objectives (shared by server and clients).
local C = {
	-- rockets
	MaxRockets = 8,
	ReloadTime = 1.6, -- seconds for one rocket
	FireInterval = 0.35, -- between two launches
	RocketDamage = 100,
	StartBoost = 160, -- added to the speed of the jet
	Accel = 700,
	MaxSpeed = 1150,
	Life = 6,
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

return C
