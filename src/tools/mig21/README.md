# MiG-21bis, after the reference sheet of 25 Dec 2026

The same way as the F-5 (`../f5`, `../fa18`, `../f16`; their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail      (these two can run side by side)
    python3 export.py OUT
    python3 shots.py OUT      (the pictures shown to the owner, with their cameras)

- 24 pieces, about 27700 triangles on the ground, 21800 in flight; Body has 10700 (one piece must stay under 20000).
- 14.7 m long without the probe, span 7.15 m; places measured on the drawing of aerospaceweb.org (mig21_schem_01.gif). `MID` and `LIFT` are in `geo.py`: the wheels stand as deep as on the F-16.
- 4 rockets, fired in pairs: `Rocket1/2` outer pylons (short), `3/4` inner pylons (long). No bombs. One `Tank` (not TankR/L), only for looks. Number 121.
- Moving: `Flaperon` (inner flap), `Aileron`, one `Rudder` (slanted hinge, `geo.RH`), `Stab` (whole tail plane, turns about the x axis), one `Nozzle`, `Gear*`, `Door*`. Origin of a piece = its hinge; the axes are in `render.py`.
- Unlike the sheet, as on the real jet: one tank under the belly instead of two under the wings, one wheel on the nose leg, main wheels inside of the legs, one big keel below the tail, gun with two barrels under the belly, housing of the brake parachute under the fin, probe to the right of the middle.
- The cone in the intake belongs to `Body`, paint number `CONE` (19): dark green in every skin unless `signs()` is changed.
- For the game: `patches.py` (emblem below the number on the fin, stickers on the nose), `cards.py` (shop card), `places.py` (hinges), then in Studio `build_in_studio.luau` and `install_scripts.luau` (asset ids inside). `DOWN` moves everything .93 lower, so that the wheels stand 4.333 studs below the middle like on every jet of the game.
- Only the grey paint. In the game since place version 282 (30 Dec 2026).
