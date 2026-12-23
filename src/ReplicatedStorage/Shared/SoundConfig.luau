--!strict
-- All sounds of the game: which recording, how loud, which part of it.
-- Id = asset in the Creator Store. "PSE" = Pro Sound Effects, the library licensed by Roblox.
export type Clip = {
	Id: number,
	Volume: number,
	From: number?, -- seconds; the part of the recording that is used
	To: number?,
	Fade: number?, -- loops only: two copies cross over this long, so the seam is not heard
	Pitch: number?,
	Hush: { number }?, -- { level, seconds }: own engine steps back to this level while the clip is heard
	Grain: number?, -- loops with Fade only: every turn plays this many seconds from a random place, so nothing repeats
}
export type Layer = { Clip: Clip, Mix: { number }, Turn: { number } }

local SoundConfig = {
	Master = 1,
	-- Sound is slower than light: a far explosion is seen first. The real 343 m/s would give
	-- 10 seconds on our map, so it is faster here.
	SpeedOfSound = 700, -- studs/s

	-- own jet, heard from outside; the sets can be compared with the key V in Studio.
	-- A set is several recordings at once. Mix = loudness at idle, half and full throttle;
	-- Turn = playback speed at idle and at full throttle (a real jet gets louder, its tone hardly rises).
	EngineSet = 1,
	EngineSets = {
		{ -- pieces of real F-16 recordings over a deep rumble
			Name = "Записи F-16",
			Layers = {
				{ Clip = { Id = 77475675886513, Volume = 1, From = 0, To = 8, Fade = 1, Grain = 4 }, Mix = { 0.35, 0.6, 0.8 }, Turn = { 0.88, 1 } },
				{ Clip = { Id = 83759823232857, Volume = 1, From = 0, To = 8, Fade = 1, Grain = 4 }, Mix = { 0.12, 0.25, 0.3 }, Turn = { 0.88, 1.02 } },
				{ Clip = { Id = 112759449225252, Volume = 1, From = 0, To = 8, Fade = 1, Grain = 4 }, Mix = { 0.4, 0.22, 0.12 }, Turn = { 0.75, 1.08 } },
				{ Clip = { Id = 101718808775033, Volume = 1, From = 0.3, To = 4.8, Fade = 0.7, Grain = 2.4 }, Mix = { 0.14, 0.2, 0.05 }, Turn = { 0.95, 1.02 } },
				{ Clip = { Id = 93574748731319, Volume = 1, From = 0.9, To = 3.4, Fade = 0.6, Grain = 1.8 }, Mix = { 0, 0.17, 0.2 }, Turn = { 0.95, 1.02 } },
				{ Clip = { Id = 129640291835738, Volume = 1, From = 0.4, To = 5, Fade = 0.7, Grain = 2.4 }, Mix = { 0, 0.03, 0.28 }, Turn = { 0.95, 1.02 } },
			},
		},
		{ -- core, exhaust and intake of one jet, recorded apart
			Name = "Турбина, сопло и воздух",
			Layers = {
				{ Clip = { Id = 77475675886513, Volume = 1, From = 0, To = 8, Fade = 1, Grain = 4 }, Mix = { 0.4, 0.75, 0.95 }, Turn = { 0.88, 1 } },
				{ Clip = { Id = 83759823232857, Volume = 1, From = 0, To = 8, Fade = 1, Grain = 4 }, Mix = { 0.22, 0.6, 0.9 }, Turn = { 0.88, 1.02 } },
				{ Clip = { Id = 112759449225252, Volume = 1, From = 0, To = 8, Fade = 1, Grain = 4 }, Mix = { 0.55, 0.4, 0.3 }, Turn = { 0.75, 1.08 } },
			},
		},
		{ -- the first version (22 December)
			Name = "Прежний рёв турбины",
			Layers = {
				{ Clip = { Id = 82496091617037, Volume = 0.5 }, Mix = { 0.1, 0.45, 0.85 }, Turn = { 0.7, 1.02 } },
				{ Clip = { Id = 77862630063982, Volume = 0.8 }, Mix = { 0.15, 0.45, 0.75 }, Turn = { 0.75, 1.05 } },
				{ Clip = { Id = 81641850793387, Volume = 1.7, From = 0.2, To = 6.3, Fade = 0.6 }, Mix = { 1, 0.62, 0.25 }, Turn = { 0.8, 1.5 } },
			},
		},
	} :: { { Name: string, Layers: { Layer } } },
	EngineBurn = 0.08, -- the engine gets this much louder with the afterburner
	EngineQuiet = 0.35, -- how loud the engine is at zero throttle, compared with the Mix numbers
	-- at zero throttle for Wait seconds the engine stops: Down = seconds until silence, Up = seconds to start again
	EngineOff = { Wait = 0.8, Down = 3, Up = 1.5 },
	-- air along the body: grows with the speed and in sharp turns
	Wind = { Id = 112759449225252, Volume = 1.1, From = 0, To = 8, Fade = 1, Grain = 3.5, Pitch = 0.5 } :: Clip,
	Afterburner = { Id = 9114554564, Volume = 0.42, From = 0.8, To = 6.4, Fade = 1 } :: Clip, -- PSE, burning gas
	Duck = 0.6, -- own engine steps back while the gun fires or a rocket comes
	Ignite = { Id = 9125577266, Volume = 1.8, Hush = { 0.6, 0.6 } } :: Clip, -- PSE, thump when the afterburner lights up

	-- other jets
	OtherJets = 6, -- the closest ones are heard
	OtherJetsPhone = 3,
	JetNear = 130, -- full volume up to here
	JetFar = 5000,
	JetVolume = 1.1,
	JetRoar = { Id = 83759823232857, Volume = 0.9, From = 0, To = 8, Fade = 1, Grain = 3.5 } :: Clip,
	JetLow = { Id = 77475675886513, Volume = 0.8, From = 0, To = 8, Fade = 1, Grain = 4 } :: Clip,
	FlyBy = { -- At = second of the recording when the jet is the closest
		{ Id = 99181880134494, Volume = 1, At = 1.1 },
		{ Id = 106006741903011, Volume = 1, At = 0.85 },
		{ Id = 70747442020509, Volume = 1.1, At = 0.75 },
	},
	FlyByDistance = 380,

	-- gun: 12 shots a second in the recording and in the game; the loop is exactly 20 shots
	Gun = { Id = 9116345747, Volume = 0.55, From = 0.088, To = 1.7547 } :: Clip, -- PSE
	GunTail = { Id = 9116345747, Volume = 0.55, From = 1.918, To = 4 } :: Clip,
	GunFar = 3500,

	-- rockets
	Launch = { { Id = 9125445726, Volume = 1.1 }, { Id = 9114428740, Volume = 1.3 } } :: { Clip }, -- PSE, fiery whoosh
	RocketMotor = { Id = 9114554564, Volume = 0.7, From = 0.8, To = 6.4, Fade = 1, Pitch = 1.6 } :: Clip,
	Flare = { { Id = 9117984812, Volume = 0.6 }, { Id = 9117984678, Volume = 0.6 } } :: { Clip }, -- PSE, pyro bursts

	-- explosions; beyond FarBlast the recording of a distant one is used
	Blast = {
		{ Id = 9114362135, Volume = 1.3 },
		{ Id = 9114224800, Volume = 1.2 },
		{ Id = 9117876720, Volume = 1.2 },
	} :: { Clip }, -- PSE
	BlastFar = {
		{ Id = 9125402735, Volume = 1.8 },
		{ Id = 9119382815, Volume = 1.6 },
	} :: { Clip }, -- PSE
	FarBlast = 1500,
	BlastNear = 260,
	BlastRange = 7000,

	-- hits
	HitMe = { { Id = 9116702734, Volume = 1.1 }, { Id = 9116702821, Volume = 1.1 }, { Id = 9116703981, Volume = 1.5 } } :: { Clip }, -- PSE, blows on a real fuselage
	HitEnemy = { { Id = 9113633916, Volume = 0.28 }, { Id = 9113634061, Volume = 0.28 }, { Id = 9113634194, Volume = 0.28 } } :: { Clip }, -- PSE

	-- a rocket follows me
	Beep = { Id = 9113083397, Volume = 1.4, From = 0.4, To = 0.49 } :: Clip, -- PSE
	BeepSlow = 0.8, -- seconds between beeps at BeepFarAt metres and more
	BeepFast = 0.11, -- right before the hit
	BeepFarAt = 2000,
	Voice = { Text = "Missile! Missile!", VoiceId = "5", Volume = 5, Every = 3.2, Hush = { 0.3, 1.8 } }, -- Roblox text to speech

	-- the voice in the cockpit, same as above; one warning at a time, the rocket goes first
	PullUp = { Text = "Pull up! Pull up!", Every = 2.6, Seconds = 2.8, Hush = { 0.3, 1.8 } }, -- Seconds = time left until the ground
	Stall = { Text = "Stall! Stall!", Every = 6, Hush = { 0.3, 1.8 } },
	-- the ground is close: two tones in turn, until the nose is up again
	GroundAlarm = { Id = 9113083397, Volume = 1.2, From = 0.4, To = 0.49, Hush = { 0.4, 0.5 } } :: Clip, -- PSE
	GroundTones = { 0.5, 0.36 },
	GroundEvery = 0.24,
	-- no speed: the air tears off the wings and the whole body shakes (FlightClient shakes the picture)
	Buffet = { Id = 9125689476, Volume = 7, From = 0, To = 2.2, Fade = 0.3, Grain = 1.3, Pitch = 0.8 } :: Clip, -- PSE, shaken aircraft aileron
	BuffetLow = { Id = 77475675886513, Volume = 1.6, From = 0, To = 8, Fade = 1, Grain = 3, Pitch = 0.5 } :: Clip,
	-- the radio, when an objective or an enemy is destroyed
	Radio = { Text = "Target destroyed.", VoiceId = "3", Volume = 9, Every = 3, Hush = { 0.3, 2.4 }, World = { 0.25, 2.6 } }, -- World = the same for blasts,
	RadioClick = { Id = 9118021986, Volume = 3, From = 0.4, To = 1.1 } :: Clip, -- PSE, squelch

	-- the seeker of the rocket: growls while the enemy is in the circle, a steady high tone when locked
	SeekerHush = 0.45, -- own engine while the seeker is heard
	Seeker = { Id = 18910379256, Volume = 8, From = 0.2, To = 6.4, Fade = 0.4 } :: Clip, -- AIM-9 tone

	-- wheels, deck, body
	Gear = { Id = 9118971641, Volume = 2.8, From = 0.2, To = 3, Hush = { 0.45, 2.8 } } :: Clip, -- PSE, servo motor of a real B-17
	GearLock = { Id = 9116545827, Volume = 3.5, From = 2, To = 2.7, Hush = { 0.45, 0.6 } } :: Clip, -- PSE, heavy latch
	Touch = { { Id = 9126103903, Volume = 1.5, From = 0.7, To = 1.15 }, { Id = 9126103903, Volume = 1.5, From = 1.5, To = 2.1 } } :: { Clip }, -- PSE, tyre chirp
	Rolling = { Id = 77475675886513, Volume = 0.8, From = 0, To = 8, Fade = 1, Grain = 3, Pitch = 1.5 } :: Clip,
	Catapult = { Id = 9114437277, Volume = 2.4, Hush = { 0.5, 1.6 } } :: Clip, -- PSE, burst of gas under pressure
	Wire = { Id = 9125362720, Volume = 1, From = 0.15, To = 9.6, Hush = { 0.5, 3 } } :: Clip, -- PSE, arresting gear of a real carrier
	Airbrake = { Id = 9116495977, Volume = 4.5, From = 0, To = 1.5, Hush = { 0.5, 1.2 } } :: Clip, -- PSE, air release
	Burning = { Id = 9114428560, Volume = 1, From = 1.6, To = 3.7, Fade = 0.6, Grain = 1.5 } :: Clip, -- PSE, my jet burns
	BurnAt = 0.3, -- share of health, the same as the flames (CombatConfig.FireAt)

	-- faster than sound: once when a jet breaks the barrier, and from others when they pass
	Boom = { { Id = 9125484743, Volume = 1.3 } } :: { Clip }, -- PSE, one deep hit with a long tail
	-- the same hit for small speakers, which cannot play the deep one; only once, two in a row sound like a drill
	BoomCrack = { Id = 86194680718209, Volume = 0.65, Pitch = 0.7, Hush = { 0.25, 2 } } :: Clip,
	BoomSpeed = 400, -- studs/s = 1200 km/h on the display
	BoomOwn = true,
	BoomPause = 15, -- seconds between two own booms
	BoomOthers = true,
	BoomRange = 1500,

	Click = { Id = 9119717523, Volume = 8 } :: Clip, -- PSE, switch, menu buttons

	-- only in the menu
	Music = { Id = 1842961067, Volume = 0.4 } :: Clip, -- "Hall Of Champions" (Inside Tracks)
}

return SoundConfig
