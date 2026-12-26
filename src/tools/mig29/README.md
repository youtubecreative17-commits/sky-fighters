# MiG-29, after the reference sheet of 25 Dec 2026 and the real jet

The same way as the F-14 (`../f14`; tools of `../f16` and `../fa18` are used from here). The shape follows the drawing and photos on aerospaceweb.org.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (these three can run side by side)
    python3 export.py OUT; python3 patches.py OUT; python3 cards.py OUT
    python3 shots.py OUT 1 p1 p2 p3 p4 p5      (the pictures shown to the owner; .6 instead of 1 = quick look)

- 28 pieces, 45900 triangles on the ground, 39100 in flight; `Body` has 18755 (one piece must stay under 20000). `Wings` = both wings with the pylons.
- Other than on the sheet, as on the real jet: long low fences in front of the fins, flat tail with the air brake between the engines, two different kinds of rockets,
  ball of the heat finder in front of the windscreen, long probe on the nose, mudguards on the nose wheels.
- 6 rockets, no bombs: `Rocket1..4` short ones (R-73) on the outer pylons, `Rocket5/6` long ones (R-27) on the inner pylons; odd = right side.
- Moving: `Flaperon*` (inner flap), `Aileron*`, `Stab*`, `Rudder*` (hinge slanted: `geo.RH`), `Nozzle*`, `Gear*`, `Door*`. The origin of a piece is its hinge.
- The dark skirt in front of the petals belongs to `Body` (painted, see `burn` in `paint.py`).
- Middle of the jet: 8.9 m from the tip of the radome, .13 m below the axis of the nose (`MID`, `LIFT`), so it stands as high as the F-16. Span 19.8 studs.
- Only the grey paint; the shop skins come later. `places.py` = hinges for the game, `build_in_studio.luau` = makes the jet, the hangar model and the signs from the uploaded files.
