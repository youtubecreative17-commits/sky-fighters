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

return C
