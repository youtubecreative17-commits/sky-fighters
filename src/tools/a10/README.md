# A-10 Thunderbolt II, after the reference sheet of 25 Dec 2026 and the real jet

The same way as the F-16 and the F/A-18 (`../f16`, `../fa18`, their tools are used from here).

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface grey; python3 paint.py OUT detail; python3 export.py OUT
    python3 patches.py OUT; python3 cards.py OUT
    python3 render.py OUT picture.png '{"scene":"ground"}'

- Only the usual grey so far; the six skins of the shop, their glow and the light copy are not made yet. The emblem sits on the engines, the fins are too narrow.
- Real sizes: 16.26 m long, 17.53 m span. Middle of the jet 8.1 m behind the muzzle (`MID`), wheels as deep as on the F-16.
- Moving pieces (origin = hinge): `FlapIn*`, `FlapOut*` (only go down), `Aileron*`, `Stab*` (only the elevators, not the whole tail plane), `Rudder*`,
  `GearNose`, `GearMain*`, `Gun` and `Fan*` (turn around the long axis). There is no `Nozzle*`: the real jet has no afterburner.
- `GearMain*` turns forward by `geo.FOLD` degrees and stays VISIBLE in flight: half of the wheel stands out of the pod, as on the real jet.
  JetParts hides everything with the attribute `Wheels`, so do not set it on these two.
- Hinges of the outer flaps and ailerons rise by 7 degrees with the wing (see `turn` in render.py).
- 6 rockets: 1..4 small ones in pairs near the tips, 5 and 6 big ones; 2 bombs between the wheels and the fuselage. The two pods are only for looks.
- After `ModuleNotFoundError: <dynamic>` delete `__pycache__` here, in `../fa18` and in `../f16`.

For the game:
- The middle of the jet in Roblox is 0.93 studs above the zero of the glb, so a place there = place here - (0, 0.93, 0). Attributes of the template: `Rail1..6`, `Pylon1..2`.
- The hinges of `FlapOut*` and `Aileron*` must be turned by 7 degrees around z, then JetParts turns them around their own x.
- `src/ReplicatedStorage/Shared/PlaneConfig.luau` holds the id of the uploaded cards.png. In the game since place version 251.
