--!strict
-- Combat tuning shared by server and client.
local CombatConfig = {
	-- Guns
	FireRate = 12,             -- shots per second
	BulletSpeed = 1500,        -- studs/s, added to the shooter's velocity
	BulletLife = 1.6,          -- seconds
	PlayerSpreadDeg = 0.3,
	BotSpreadDeg = 2.6,
	BotFireRate = 8,           -- bots shoot slower than players
	PlayerBulletRadius = 8,    -- generous hit sphere for phone players
	BotBulletRadius = 3,
	PlayerDamage = 6,          -- per hit on a bot or a player
	BotDamage = 1.5,             -- per hit on a player
	MuzzleOffset = Vector3.new(0, -0.5, -18),

	-- Player against player
	RocketDamage = 100,        -- a rocket that reaches a jet
	RocketJetRadius = 8,       -- added to JetRadius
	JetRadius = 14,            -- hit sphere of a jet
	SafeAfterTakeoff = 10,     -- seconds of protection after the start, ends with the first shot
	ViewDelay = 0.05,          -- how late a client shows the other jets, besides its ping
	MaxRewind = 0.4,           -- the most a shot may look into the past, seconds
	RadarInterval = 0.33,      -- how often the server sends places of far players

	-- Health
	PlayerMaxHealth = 100,
	BotMaxHealth = 85,
	SmokeAt = 0.6,             -- health fraction
	FireAt = 0.3,
	MinControlWhenDamaged = 0.6, -- control/thrust multiplier at 0 health

	-- Bots (medium)
	BotCount = 3,
	BotRespawnDelay = 4,
	BotSpawnDistance = 3000,
	BotCruiseSpeed = 340,
	BotChaseSpeed = 380,
	BotEvadeSpeed = 400,
	BotTurnRate = 0.78,        -- rad/s
	BotFireAngleDeg = 6,
	BotFireRange = 1600,
	BotBurst = 1.0,            -- seconds firing
	BotBurstPause = 1.3,
	BotEvadeChance = 0.4,      -- per check (every second) when a player is on its tail
	BotEvadeTime = 2.5,
	BotMinAltitude = 200,      -- above the ground/sea below and ahead
	BotMaxAltitude = 3000,
	BotMapRadius = 8000,

	-- Score
	HitPoints = 5,
	KillPoints = 100,
	StreakBonus = 50,          -- per extra kill in a streak

	-- HUD
	RadarRange = 4000,
	MarkerRange = 6000,
	LeadRange = 2200,
}

return CombatConfig
