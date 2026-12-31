# F-117, after the reference sheet and the real jet (30 Dec 2026)

The same way as the F-22 (tools of `../fa18` and `../f16` are used from here): `geo.py` shape in metres, `build.py` meshes,
`bake.py` places and soft shadows, `paint.py` paint, `render.py` pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT black; python3 paint.py OUT surface; python3 paint.py OUT detail; python3 export.py OUT
    python3 render.py OUT picture.png '{"scene":"sky","gear":0,"bay":1}'      ("skin":"clay","back":1 = only the shape, faces seen from behind are red)

- Measured on `f117_schem_01.gif` (aerospaceweb.org/aircraft/bomber/f117): 20.09 x 13.2 m. Middle 10.4 m from the nose (`MID`), `LIFT` 0.
- The body is made of flat facets: `facet()` fills a flat outline with holes (windows, intakes, bays) and says itself which side is outside.
  Edges are hard from 1.2 degrees on (build.py). A corner that is moved must stay in the plane of its facet: use `solve()`. `python3 geo.py` prints the angles.
- The only jet that is NOT grey (his decision): skin `black`. Own signs, number 117.
- `BayL/R` = one door for each bay, hinge beside the middle line, 95 degrees. Each bay: 1 bomb (`Bomb1` right, `Bomb2` left) and 2 short rockets (`Rocket1,2` right, `Rocket3,4` left).
- `RudderL/R` = the whole upper part of the fins, axle `up_fin(R0, RH(R0))` to `up_fin(R1, RH(R1))`; also works as elevator. No tail planes. Flaps `Flaperon`, `Aileron`.
- `DuctL/R` = slot of the engines, does not move; there is no round nozzle and no afterburner on the real jet. Only ONE nose gear door: `DoorNoseL`.
- Not made yet: `patches.py`, `places.py`, `cards.py` are still those of the F-22; Studio scripts; the shop skins. They come after his "yes".
- Cockpit (31 Dec): build.py turns panel, screens and belts to the pilot; geo.py builds the inner cabin walls from three planes that meet exactly. After a change run `python3 holes.py OUT`: every line with `back` has to say 0.
