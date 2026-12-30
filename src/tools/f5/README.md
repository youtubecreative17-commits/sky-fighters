# F-5E, after the reference sheet of 25 Dec 2026

The same way as the F-15 (`../f15`, `../fa18`, `../f16`; their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail      (these two can run side by side)
    python3 export.py OUT
    python3 shots.py OUT      (the pictures shown to the owner, with their cameras)

- 26 pieces, about 33200 triangles on the ground; Body has 13400 (one piece must stay under 20000).
- 14.4 m long with the probe, places measured on the drawing of aerospaceweb.org (f5_schem_01.jpg). Middle of the jet: 7.4 m from the nose, .55 m ABOVE the wing (`MID`, `LIFT`), the wheels stand 3.403 studs below it. The game wants 4.333: `DOWN` in `build_in_studio.luau` moves everything .93 lower.
- 4 rockets, fired in pairs: `Rocket1/2` on the wing tips, `3/4` on the outer pylons. No bombs. `TankR/L` only for looks. Number 105.
- Moving: `Flaperon` (inner flap), `Aileron`, one `Rudder`, `Stab` (whole tail plane), `NozzleR/L`, `Gear*`, `Door*`. Origin of a piece = its hinge; the axes are in `render.py`.
- Unlike the sheet, as on the real jet: two engines with small nozzles, one wheel on the nose leg, plate in front of the wing root, slots for air on both sides of the tail, two guns on the nose.
- `patches.py` (one fin: emblem on both sides; stickers on the nose), `cards.py` (shop card), `places.py` (hinges for Studio).
- `build_in_studio.luau`, then `install_scripts.luau` put the plane into the game (asset ids are in them). Speed, turning, health were already in PlaneConfig under the Id `F5`.
- Only the grey paint.
