# F-14 (two seats, swing wings), after the reference sheet of 25 Dec 2026

The same way as the F-16 and F/A-18 (`../f16`, `../fa18`, their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (these three can run side by side)
    python3 export.py OUT
    python3 render.py OUT picture.png '{"scene":"ground","sweep":68}'

- 29 pieces, 47700 triangles on the ground, 41200 in flight; Body has 17958 (one piece must stay under 20000).
- 8 rockets: `Rocket1/2` small and `Rocket3/4` middle ones under the glove, `Rocket5..8` Phoenix between the engines. No bombs.
- Drawn with the wings spread (20 degrees). `WingR/L` turn around their own origin (vertical axis) up to 48 degrees back = sweep 68.
  `FlaperonR/L` sits on the wing: first the turn of the wing, then its own hinge; flaps only when the wings are spread. No ailerons: the tail planes roll the jet.
- The middle of the jet is 10.3 m from the nose and 0.5 m below the wing (`MID`, `LIFT`), so it stands as high as the F-16.
- Span 19.5 m spread = 34 studs: on the carrier keep the wings back until the jet is clear of the parked ones.
- Only the grey paint so far; the shop skins, glow, patches, cards and the light copy are not made for this jet yet.
