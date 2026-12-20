--!strict
-- Take-off, landing and base settings. FlightConfig stays for pure flight tuning.
local AirfieldConfig = {
	-- Geometry of the base in its own axes (see workspace.World.Airport attributes)
	BaseHalfX = 700,           -- studs across the runway axis of the base
	BaseHalfZ = 1700,          -- studs along the runway
	ParkedBelow = 26,          -- lower than this above the base = on the ground, protected from bots
	AirborneAbove = 45,        -- higher than this = in the fight again

	-- Landing gear
	GearHeight = 4.35,         -- jet centre above the ground when standing on the wheels
	SpringK = 81,
	SpringDamp = 13,
	MaxSink = 62,              -- studs/s, a harder touchdown breaks the jet
	MaxTouchBank = math.rad(28),
	MaxTouchNoseDown = math.rad(12),
	AutoGearUpHeight = 110,    -- the gear retracts by itself after take-off

	-- Rolling
	GroundThrust = 0.27,       -- share of engine power on the ground (a visible take-off run)
	ThrustRecover = 0.45,      -- per second, how fast full power returns after lift-off
	RollDrag = 4,
	Brake = 62,                -- studs/s^2 with the throttle at zero
	SteerRate = 0.75,          -- rad/s at taxi speed
	RotateSpeed = 150,         -- the nose can be lifted from this speed
	AutoRotateSpeed = 185,     -- the nose lifts by itself, so nobody runs off the runway
	MaxRotate = math.rad(9),

	-- Landing help
	GlideSlope = math.rad(5),
	GuideRange = 6500,
	LandingSpeed = 190,
	MaxLandingSpeed = 260,

	-- Aircraft carrier (lane axes: landing towards -z, see World.AircraftCarrier attributes)
	DeckHalfX = 170,           -- safe zone around the deck
	DeckHalfZ = 600,
	DeckTouchZ = 205,          -- the glide path ends here, between the wires
	WireZ = { 250, 214, 178, 142 },
	WireHalfX = 43,
	HookReach = 2.4,           -- the hook catches this high above the wheels
	HookBack = 15,             -- and this far behind the jet centre
	ArrestDistance = 165,      -- a wire stops the jet within this distance
	CatapultEndSpeed = 270,
	CatapultCountdown = 1.1,   -- seconds from full throttle to the launch

	-- Repair at the base (server)
	RepairPerSecond = 20,
	RepairMaxSpeed = 6,
}

return AirfieldConfig
