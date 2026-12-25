# F/A-18 (two seats), after the reference sheet of 25 Dec 2026

The same way as the F-16 (`../f16`, its tools are used from here): `geo.py` shape in metres, `build.py` meshes, `bake.py` places and soft
shadows, `paint.py` paint, `render.py` pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey crimson arctic neon tiger storm shark; python3 paint.py OUT detail
    python3 glow.py OUT; python3 patches.py OUT; python3 export.py OUT; python3 lite.py OUT; python3 cards.py OUT; python3 sets.py OUT TEX   (TEX = emblems and trail pictures of the skins, /mnt/project-files/skins/tex)
    python3 render.py OUT picture.png '{"scene":"ground"}'

- 29 pieces, one piece must stay under 20000 triangles (Body is close to it). 4 rockets, 2 bombs (`Bomb1`, `Bomb2`), 2 tanks.
- Two of everything that moves at the back: `RudderL/R`, `NozzleL/R`; `Flaperon*` = inner flap, `Aileron*` = outer one.
- The middle of the jet is 9.2 m from the nose and 0.3 m below the wing root (`MID`, `LIFT`), so it stands as high as the F-16.
- After `ModuleNotFoundError: <dynamic>` delete `__pycache__` here and in `../f16` (old numba cache).

- `lite.py` makes the jet that only stands (17 at the airfield, 23 on the carrier): 3 pieces, 14400 triangles, the same pictures.

In Studio:
- The glass comes out with its faces inwards: set `DoubleSided` on every `Glass` (transparency 0.6 then looks like 0.45 before).
- A parked jet collides with the wings of a jet on the catapult: keep 28 studs free along every catapult of `JetService.CATAPULTS`.
