# F-15E (two seats), after the reference sheet of 25 Dec 2026

The same way as the F-14 and F/A-18 (`../f14`, `../fa18`, `../f16`; their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail      (these two can run side by side)
    python3 export.py OUT; python3 patches.py OUT
    python3 shots.py OUT      (the pictures shown to the owner, with their cameras)
    python3 render.py OUT picture.png '{"scene":"sky","gear":0,"stick":{"flap":25,"roll":20,"yaw":20,"pitch":10}}'

- 35 pieces, about 49400 triangles on the ground, 43700 in flight; Body has about 18500 (one piece must stay under 20000).
- 19.4 m long, span 13.05 m (22.8 studs), places measured on the drawing of aerospaceweb.org. Middle of the jet: 10.3 m from the nose, .55 m below the wing (`MID`, `LIFT`).
- 10 rockets, fired in pairs: `Rocket1/2` outer pylons, `3/4` and `5/6` on the pylon of the tank, `7/8` and `9/10` on the conformal tanks beside the intakes. `Bomb1/2` below the conformal tanks. `TankR/L` only for looks.
- Moving: `Flaperon` (inner flap), `Aileron`, `Rudder`, `Stab` (whole tail plane), `Nozzle`, `Gear*`, `Door*`. Origin of a piece = its hinge; the axes are in `render.py`.
- Unlike the sheet, as on the real jet: one wheel on every leg, conformal tanks, step in the front edge of the tail plane, pods below the intakes.
- `patches.py` = places for the emblem (fins) and stickers (nose), `cards.py` = shop pictures.
- `build_in_studio.luau`, then `install_scripts.luau` put the plane into the game (asset ids are in them). `places.py` = the hinges for them.
- Only the grey paint. In the game since place version 270 (26 Dec 2026).
