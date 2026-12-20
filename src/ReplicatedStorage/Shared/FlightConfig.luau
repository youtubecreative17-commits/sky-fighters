--!strict
-- Flight model tuning. All accelerations are in studs/s^2 (multiplied by mass in the client).
local FlightConfig = {
	-- Spawning
	SpawnHeight = 900,
	SpawnZ = 5900,             -- over the southern sea, heading north to the islands
	MapHalf = 7200,            -- battle zone half-size (studs)
	MapCenter = Vector3.new(1000, 0, -500), -- middle of the battle zone
	OutOfBoundsTime = 10,      -- seconds to come back before the jet is destroyed
	SpawnSpeed = 300,
	StartThrottle = 0.6,
	RespawnDelay = 3,

	-- Engine
	MaxThrustAccel = 190,      -- full military power
	AfterburnerMult = 1.6,     -- afterburner multiplier
	ThrottleRate = 0.6,        -- throttle change per second from keys

	-- Aerodynamics
	LiftK = 0.0091,            -- lift accel = LiftK * v^2 * CL
	CLSlope = 5,               -- CL per radian of angle of attack
	StallAlpha = 0.30,         -- radians (~17 deg)
	CLPostStall = 0.45,        -- CL left after a full stall
	DragK = 0.037,             -- drag accel = DragK * v^2 * CD
	CD0 = 0.02,
	InducedK = 0.045,
	SideDamp = 2.5,            -- kills sideslip

	-- Fly-by-wire control (rad/s)
	InvertPitch = true,       -- true: stick up = nose up (arcade style)
	MaxPitchRate = 1.2,
	MaxRollRate = 4.5,
	AlignK = 3.5,              -- nose follows the airflow (stability)
	YawAlignK = 3.0,
	BankCommand = true,        -- phone assist: stick sideways sets a bank angle, release = wings level
	MaxBank = math.rad(70),
	BankK = 6.0,
	PathHoldK = 0.8,         -- gently levels the flight path when stick is released
	MinControlSpeed = 60,      -- below this controls are very weak
	FullControlSpeed = 260,

	-- HUD / safety
	SpeedDisplayFactor = 3,    -- studs/s -> "km/h" shown on HUD
	StallWarnSpeed = 140,
	MaxSpeed = 700,            -- server sanity limit (studs/s)
	MinAltitude = -5,
}

return FlightConfig
