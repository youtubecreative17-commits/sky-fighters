# Harrier II, after the reference sheet of 26 Dec 2026 and the real jet

The same way as the Su-25 (`../su25`, `../fa18`, `../f16`; their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (side by side: about 4 minutes)
    python3 export.py OUT
    python3 shots.py OUT [small] [p1 ... p7]      (the pictures shown to the owner, with their cameras; small = quick)

- 29 pieces, 43600 triangles on the ground, 36000 in flight; Body 19908 (one piece must stay under 20000: nothing can be added there without taking something away).
- Measured on av8b_schem_01.jpg and photos of aerospaceweb.org/aircraft/attack/av8/. Middle of the jet 7.0 m from the nose, .183 m ABOVE the wing (`MID`, `LIFT`): the wheels stand 4.333 studs below it, no `DOWN` needed in Studio.
- Unlike the sheet, as on the real jet: no nozzle at the tail but four at the sides, twin wheels in the middle and a small one below each wing, wing hangs down, big bubble canopy, gun pods below, fin below the tail, row of small doors behind the intake.
- `VectorFR/FL` (front, cold air, grey) and `VectorBR/BL` (rear, hot, burnt metal): separate pieces, origin = bearing, turn about the axis across the jet (x): 0 = back, 90 = straight down. NOT called Nozzle*: JetParts would take them for afterburners.
- `GearSideR/L` fold back by 84 degrees and stay visible in flight; `GearMain` is ONE piece in the middle; `GearNose` folds forward.
- 4 rockets: `1/2` small outer, `3/4` thick inner; `Bomb1/2` on the inner pylons; no tanks. Number 108. `Stab` turns as a whole. No afterburner on the real jet.
- `crew()` of the F-16 has the instrument panel and its screens facing the nose; build.py turns them to the pilot here (the Su-25 still has them the wrong way round).
- Not adapted or run yet (still with the places of the Su-25): `patches.py`, `places.py`, `cards.py`. Not made: the Studio scripts, vertical take-off in FlightClient, the 6 shop skins.
