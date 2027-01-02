# Tornado IDS (two seats, swing wings), after the reference sheet of 26 Dec 2026

The same way as the F-4 (`../f4`; tools of `../f16`, `../fa18` and `../f4` are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 check.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (side by side; about 3 minutes with the baking)
    python3 export.py OUT; python3 shots.py OUT [small] [p1 ... p8 c1 c2]      (the pictures shown to the owner; small = quick; c1 c2 = what the crew sees)

- 32 pieces, 51300 triangles on the ground, 44200 in flight; Body 15435 (one piece must stay under 20000).
- Measured on tornado_schem_01.gif and photos of aerospaceweb.org (that drawing has the length of the IDS, 16.7 m with the probe). Middle of the jet: 8.3 m from the nose, .51 m below the wing (`MID`, `LIFT`).
- Drawn with the wings spread (25 degrees, span 13.9 m = 24 studs). `WingR/L` turn around their own origin (vertical axis) up to 42 degrees back = sweep 67, span 8.7 m.
  `FlaperonR/L` sits on the wing (flaps only when the wings are spread). No ailerons: the tail planes roll the jet.
- `PylonR/L` (inner pylon with the tank and the rails of the Sidewinders) and `PodR/L` (outer pod) also sit on the wing and turn BACK by the same angle about their own origin: they always look forward, as on the real jet.
  `Rocket1/3` hang on PylonR, `Rocket2/4` on PylonL and move with them. See the sweep part of `render.py`.
- 4 Sidewinders, 4 bombs below the belly (do not move), tanks and pods for looks. Number 140.
- Unlike the sheet, as on the real jet: weapons and swivelling pylons, raked intake lips, narrow back, square mouth of the cooler in front of the fin, twin nose wheels, black soot of the thrust turners on the foot of the fin.
- `check.py`: closed bodies are not inside out, screens of the cockpit look at the crew (Roblox does not draw backs of faces). Must say `bad 0`.
- Only the grey paint.

## In the game since place version 293 (2 Jan 2027)

`places.py` (points for PlaneConfig), `patches.py` (emblem, stickers), `cards.py` (shop pictures), then in Studio (Edit) `build_in_studio.luau` and `install_scripts.luau`. Way back: `ServerStorage.ScriptBackup.*_before_tornado` or place version 291.

- 2090 km/h, turning .85, health 125, 50 000 coins.
- JetParts turns pylons and pods back against the wing. `Swept = 380`: fully back from 380 studs/s (the F-14 uses 440, which this slower jet never reaches).
- Tested in Studio: buying, runway and carrier start, sweep, gear, 4 rockets, 4 bombs, automatic landing on the carrier, emblem, stickers, gold glass, shop and flight on the iPhone emulator.
- Not seen by eye in the game: Studio drew a white 3D view. Not tested: runway landing, real phone, second player.
