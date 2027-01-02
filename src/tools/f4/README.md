# F-4E Phantom II (two seats), after the reference sheet of 26 Dec 2026

The same way as the MiG-31 (`../mig31`; tools of `../f16` and `../fa18` are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail      (these two can run side by side)
    python3 export.py OUT; python3 shots.py OUT      (the pictures shown to the owner, with their cameras)

- 32 pieces, 49594 triangles on the ground, 42506 in flight; Body 16292 (one piece must stay under 20000).
- Roblox draws only front faces. After the pieces are made, build.py turns every surface the right way: closed solids with recalc_face_normals, open ones (tub, panels, intake ducts, wells, hubs) towards the side with the longer free view. Render with backfaces coloured after changing the shape. Thin strips at the front hood and the tub ends still face away.
- 18.6 m without the air probe, span 11.7 m; measured on f4_schem_01.gif of aerospaceweb.org. Middle of the jet: 9.5 m from the nose (`MID`, `LIFT`).
- 8 rockets, fired in pairs: `Rocket1-4` Sidewinders on both sides of the inner pylons, `5/6` rear and `7/8` front Sparrows half inside the belly. `Bomb1/2` below the inner pylons, `TankR/L` for looks. Number 104.
- Moving: `Flaperon` (inner flap), `Aileron`, `Rudder` (one), `Stab` (hangs 23 degrees), `Nozzle`, `Gear*`, `Door*`. Origin of a piece = its hinge; the axes are in `render.py`.
- Unlike the sheet, as on the real jet: outer wings bent up 12 degrees with a tooth in front, tail plane hanging down, engines ending in front of the tail, gun below the nose, bare metal behind the engines.
- Only the grey paint, dark radar nose.
- In the game since place version 295 (2 Jan 2027). Id `F4`, 2200 km/h, turning 0.75, health 115, 40 000 coins.

## Into the game

    python3 check.py OUT; python3 patches.py OUT; python3 cards.py OUT      (check.py must say `bad 0`)

`places.py` holds the places of wheels, weapons, lights and flames. Upload the glb and the pictures, put the asset ids into the two Studio scripts, then run in Edit `build_in_studio.luau` and after it `install_scripts.luau` (changes PlaneConfig, ShopCatalog, JetParts, Hangar; keeps `ServerStorage.ScriptBackup.*_before_f4`). Way back: those copies or place version 293.

Tested in Studio: shop (PC and iPhone 14 emulator), runway start, catapult, 2180 km/h level, 8 rockets, 2 bombs, refill, control surfaces, automatic landing on the runway and the carrier. Not tested: real phone, second player, real saving.
