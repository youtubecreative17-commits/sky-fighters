# Su-27 (one seat), after the reference sheet and the real jet (26 Dec 2026)

The same way as the Su-57 (`../su57`; tools of `../f16` and `../fa18` are used from here): `geo.py` shape in metres, `build.py` meshes,
`bake.py` places and soft shadows, `paint.py` paint, `render.py` / `shots.py` pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (these three can run side by side)
    python3 export.py OUT; python3 shots.py OUT [draft]

- The sheet looks like a MiG-29. Outlines were measured on the three-view drawing of aerospaceweb.org/aircraft/fighter/su27 and compared with its photos:
  21.94 x 14.70 x 5.93 m, long drooping nose, long tail between the engines, upright fins on side booms, ventral fins, one front wheel.
- Middle of the jet: 11.5 m from the nose (`MID`), 0.15 m below the wing root (`LIFT`), so it stands as high as the other jets.
- The airframe is two pieces, `Body` and `Wings` (one piece must stay under 20000 triangles).
- 8 rockets, no bombs: `Rocket1/2` R-73 on the wing tips, `3/4` R-73 and `5/6` R-27 under the wings, `7/8` R-27 under the engines (odd = right).
- Moving: `FlaperonL/R` (flap and aileron in one, slanted hinge), `StabL/R`, `RudderL/R`, gear, doors, nozzles. No separate ailerons.
- The bare metal around the engines is painted in `Jet.finish` (mask `hot`).
- `patches.py OUT` places for the emblem (upper part of the fins) and the stickers, `cards.py OUT` the shop card.
- In the game since place version 266: upload the two glb and the pictures, then run `build_in_studio.luau` and `install_scripts.luau` in Studio.
- Only the grey paint so far. Not made yet: shop skins.
