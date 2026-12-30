# MiG-31 (two seats), after the reference sheet of 26 Dec 2026

The same way as the F-15E (`../f15`; tools of `../f16` and `../fa18` are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail      (these two can run side by side)
    python3 export.py OUT; python3 shots.py OUT      (the pictures shown to the owner, with their cameras)
    python3 render.py OUT picture.png '{"scene":"sky","gear":0,"stick":{"flap":25,"roll":20,"yaw":20,"pitch":10}}'

- 29 pieces, about 51000 triangles on the ground, 41700 in flight; Body has about 17300 (one piece must stay under 20000).
- 21.4 m from nose tip to nozzle, 1.1 m air probe in front of it, span 13.47 m; places measured on the drawing of aerospaceweb.org. Middle of the jet: 11.3 m from the nose, 1.15 m below the wing root (`MID`, `LIFT`).
- 8 rockets, fired in pairs: `Rocket1/2` R-73 on the outer pylons, `3/4` R-77 on the inner ones, `5/6` and `7/8` R-33 half inside the belly (rear pair, front pair). No bombs, no tanks.
- Moving: `Flaperon` (inner flap), `Aileron`, `Rudder` (leans 8 degrees), `Stab`, `Nozzle`, `Gear*`, `Door*`. Origin of a piece = its hinge; the axes are in `render.py`. `DoorMain` = air brake and side door of the main leg, hidden with the gear.
- Unlike the sheet, as on the real jet: intake lips with a strong slope, wheels of the main legs one behind the other (rear one further out), metal rear canopy with windows, fins below the tail, fences on the wing, gun fairing on the right, flat spine.
- Legs are .3 m shorter than on the real jet, so that the wheels stand as deep as on the other planes.
- Only the grey paint.

Into the game (30 Dec: prepared, not run in Studio yet):

    python3 places.py OUT; python3 patches.py OUT; python3 cards.py OUT     (hinges, emblem and sticker meshes, shop card)

Upload `SF_MiG31.glb`, `SF_MiG31_patches.glb` (Model) and the pictures (Image), write the asset ids into `build_in_studio.luau` and `install_scripts.luau`, run them in this order in Studio Edit. Both stop with an error while an id is missing. Speed 2800, turn 0.7, health 130 and price 80000 are proposals, not confirmed by the owner.
