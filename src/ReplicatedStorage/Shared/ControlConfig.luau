--!strict
-- Mouse steering and automatic landing. FlightConfig stays for pure flight tuning.
return {
	-- mouse: the jet flies to the circle
	StartWithMouse = true,
	Sensitivity = 0.0022,       -- radians per pixel
	MaxAimPitch = math.rad(78),
	AimGain = 2.6,              -- how eagerly the nose follows the circle
	MaxTurnRate = 1.6,          -- rad/s
	MaxClimbRate = 1.1,
	MaxDiveRate = 0.75,
	MaxBank = math.rad(80),

	-- automatic landing
	AutoRange = 2500,           -- the button appears this close to the landing place
	EntryDist = 2000,           -- start of the final approach
	TurnRadius = 260,           -- of the last turn
	JoinSpeed = 480,
	TouchSpeed = 208,
	SlowDown = 0.12,            -- allowed extra speed per stud left to the landing place
	Airbrake = 120,             -- strongest braking in the air
	Clearance = 170,            -- above the ground ahead
	AutoBank = math.rad(74),
}
