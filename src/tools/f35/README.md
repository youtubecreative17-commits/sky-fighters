# F-35A, after the reference sheet and the real jet (26 Dec 2026)

The same way as the Su-57 (tools of `../f16` and `../fa18` are used from here): `geo.py` shape in metres, `build.py` meshes,
`bake.py` places and soft shadows, `paint.py` paint, `render.py` pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail; python3 export.py OUT
    python3 render.py OUT picture.png '{"scene":"sky","gear":0,"bay":1}'      (bay = doors open)

- Shape measured on the three-view drawing and photos of aerospaceweb.org/aircraft/fighter/f35/ (f35_schem_01.jpg): 15.7 x 10.7 m.
  Other than on the sheet: weapons inside, no pylons and tanks, no glass sight in front of the pilot, sawtooth nozzle.
- Middle of the jet: 8.9 m from the nose (`MID`), 0.1 m below the wing plane (`LIFT`): the wheels stand as deep as on the other jets.
- `Body` = nose, cockpit frame, back, engine; `Wings` = side bodies with the intakes and bays, wings, fixed fins.
- Side body (`SIDE`, `side_ring`) is an open line lofted along s; `raked` slants the lip of the intake, the slant ends at `CUT`, in front of the bay.
- Weapon bays, one on each side: `Bays` = inside, `BayInR/L` narrow inner doors, `BayOutR/L` wide outer doors.
  Origin of a door = its hinge along the jet. Open: right inner 88, right outer -96 degrees about the axis to the nose, left ones mirrored (see render.py).
- `Rocket1` and `Rocket2` HANG ON THE INNER DOORS and must turn with them; `Rocket3`, `Rocket4` and both bombs stay in the bay.
  The game counts 10 rockets and 2 bombs.
- `RudderR/L` turn about a slanted hinge (`up_fin(R0, FHI(R0))` to `up_fin(R1, FHI(R1))`), the tail planes about x at s = 13.95.
- 36355 triangles on the ground, 30631 in flight, 30 pieces, largest 7836.
- Not made yet: patches for emblem and stickers, shop card, places.json, scripts of the game (they come after his "yes"), the 6 skins.

Into the game: `patches.py` (emblem on the fins, stickers on the nose), `cards.py` (shop pictures), `places.py` (hinges); then in Studio `build_in_studio.luau` and `install_scripts.luau` (asset ids are in them).
