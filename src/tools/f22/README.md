# F-22, after the reference sheet and the real jet (26 Dec 2026)

The same way as the Su-57 (`../su57`; tools of `../fa18` and `../f16` are used from here): `geo.py` shape in metres, `build.py` meshes,
`bake.py` places and soft shadows, `paint.py` paint, `render.py` pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT grey; python3 paint.py OUT surface; python3 paint.py OUT detail; python3 export.py OUT
    python3 render.py OUT picture.png '{"scene":"sky","gear":0,"bay":1}'      ("skin":"clay","back":1 = only the shape, faces seen from behind are red)

- Measured on `f22_schem_01.jpg` (aerospaceweb.org): 18.92 x 13.56 x 5.08 m. Middle of the jet 10.6 m from the nose (`MID`), 0.15 m below the wing root (`LIFT`).
- 41 pieces, 32400 triangles on the ground, 26700 in flight.
- `Body` = back (one loft with a sharp edge), belly, intakes, tail booms; `Wings` = wings, fixed part of the fins, frame of the canopy.
  Open surfaces (`ASIS` in build.py) are not turned by Blender: geo.py itself says which side is outside.
- Flat nozzles: `NozUpL/R`, `NozLowL/R` swing about their front edge (render.py turns them with the stick), `NozzleL/R` = side walls and hot duct, fixed.
  The scripts of the game scale a round nozzle (`NozzleL/R`): for this jet they must turn the flaps instead.
- Weapon bays: `Bays` = the inside; `Bay1L/R` outer and `Bay2L/R` inner doors of the two main bays (92 degrees about an axis along the jet, opposite ways);
  `BaySideL/R` side doors, hinge = upper edge, slightly slanted (`side_at(SIDE[0], T0)` to `side_at(SIDE[1], T0)`), 112 degrees.
- `Rocket1..6` long ones in the main bays (1-3 right, 4-6 left), `Rocket7` right and `Rocket8` left side bay. The game is to count 12: refill behind closed doors, as on the Su-57.
- Into the game: `patches.py` (emblem on the fins, stickers on the nose), `cards.py` (shop pictures), `places.py` (hinges); then in Studio
  `build_in_studio.luau` and `install_scripts.luau` (asset ids are in them). In the game `Bay2*` is called `BayMid*`, `Nozzle*` is `Duct*`, rockets have other numbers (`NAMES`).
- Not made yet: the 6 shop skins.
