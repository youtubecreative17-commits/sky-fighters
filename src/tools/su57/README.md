# Su-57, after the reference sheet and the real jet (25 Dec 2026)

The same way as the F/A-18 (`../fa18`, its tools and those of `../f16` are used from here): `geo.py` shape in metres, `build.py` meshes,
`bake.py` places and soft shadows, `paint.py` paint, `render.py` pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail; python3 export.py OUT
    python3 render.py OUT picture.png '{"scene":"sky","gear":0,"bay":1}'      (bay = doors open, main / side = only some of them)

- Middle of the jet: 11.2 m from the nose (`MID`), 0.3 m below the wing root (`LIFT`), so it stands as high as the other jets.
- The airframe is two pieces, `Body` and `Wings` (one piece must stay under 20000 triangles).
- `RudderL/R` is the whole fin, `LevconL/R` the movable front of the lifting body above the intake.
- Weapon bays: `Bays` = the inside, `Bay1L/R` front bay, `Bay2L/R` rear bay, `BaySideL/R` the two small ones below the wing root.
  The origin of a door is its hinge, which runs along the jet. Open: big doors 92 degrees, small ones 105 degrees around that axis (see render.py).
- How a bay is made: the body has a column of points at the edge of the bay (`BX`, `COLS`) and a ring at its ends (`BAYS`), the faces between
  them are left out; the door is the same surface as a thin shell (`curved`), so the closed belly is smooth.
- Real load for this picture: 2 long rockets in front, 2 bombs behind, 1 short rocket in each side bay. The game counts 11 rockets and 2 bombs.
- The skins of the shop are not made yet, only `grey`.

For the game:

    python3 patches.py OUT; python3 cards.py OUT; python3 places.py OUT

- `patches.py`: `Emblem` (right fin) and `EmblemL` (left fin) turn with the fins: in Studio they get the attribute `On` = "RudderR" / "RudderL" and an `Offset` measured from that fin.
- `places.py` -> `places.json`: axes of the slanted hinges (flaperons, ailerons, levcons, fins). `build_in_studio.luau` makes the template, the jet of the hangar and the signs from the uploaded glb.
- `JetParts.client.luau`, `KINDS.SU57`: the doors open when the number of rockets or bombs goes down. Rocket n stands in place (n - 1) % 4 + 1.
  While the doors are closed, `Bays`, rockets and bombs are not drawn.
