# F-14 (two seats, swing wings), after the reference sheet of 25 Dec 2026

The same way as the F-16 and F/A-18 (`../f16`, `../fa18`, their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (these three can run side by side)
    python3 export.py OUT
    python3 render.py OUT picture.png '{"scene":"ground","sweep":68}'
    python3 shots.py OUT      (the pictures shown to the owner, with their cameras)

- 29 pieces, 48600 triangles on the ground, 42100 in flight; Body has 18870 (one piece must stay under 20000).
- 8 rockets: `Rocket1/2` small and `Rocket3/4` middle ones under the glove, `Rocket5..8` Phoenix between the engines. No bombs.
- Drawn with the wings spread (20 degrees). `WingR/L` turn around their own origin (vertical axis) up to 48 degrees back = sweep 68.
  `FlaperonR/L` sits on the wing: first the turn of the wing, then its own hinge; flaps only when the wings are spread. No ailerons: the tail planes roll the jet.
- The middle of the jet is 10.0 m from the nose and 0.5 m below the wing (`MID`, `LIFT`), so it stands as high as the F-16.
- Span 19.5 m spread = 34 studs: on the carrier keep the wings back until the jet is clear of the parked ones.
- Places along the jet were measured on the drawing and photos of aerospaceweb.org. In `paint.py` `s0` is the real place, `s` the place in the first draft
  (tables FRONT and BACK): panel lines and signs keep their first numbers.
- The intake duct must not share points with the lip, or duct and skin get the same place in the picture (black patches on the engine boxes).
- `patches.py` = places for the emblem (fins) and stickers (nose), `cards.py` = shop pictures.
- Only the grey paint so far; the shop skins, their glow and the light copy are not made for this jet yet.

## In the game (place version 255)

- `ServerStorage.JetTemplate_F14` (made from the F/A-18 template, because it has the flames), `ReplicatedStorage.Hangar.F14`, `ReplicatedStorage.JetCosmetics.F14`; way back: `ScriptBackup.*_before_f14`.
- A piece from the glb stands in the game at `CFrame.Angles(0, pi, 0) * place - (0, 0.93, 0)`. Every hinge: `C0 = base:Inverse() * frame`, `C1 = piece:Inverse() * frame`; the base of `FlaperonL/R` is the wing, of all others the invisible root.
- `JetParts`: wings are spread below 240 studs/s and fully back from 440 (full power without afterburner = 381, with it = 489). Parked on the carrier they stay back.
- The invisible box `Wings` is 22 studs wide: about the folded span, so that the jet does not touch the parked ones.
