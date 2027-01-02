# Mirage 2000 (single seat), after the reference sheet of 26 Dec 2026

The same way as the MiG-21 (`../mig21`, `../fa18`, `../f16`; their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 check_cockpit.py OUT
    python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048                                   (side by side)
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail              (side by side)
    python3 export.py OUT
    python3 shots.py OUT      (the pictures shown to the owner, with their cameras)

- 24 pieces, 31900 triangles on the ground, 25300 in flight; Body has 14600 (one piece must stay under 20000).
- 14 m long without the probe, span 9.13 m. Places measured on side photos of aerospaceweb.org. The drawing there (mirage2000_schem_01.gif) shows a Mirage III: do not use it.
- 6 rockets, fired in pairs: `Rocket1/2` outer wing (short), `3/4` front and `5/6` back pylons at the wing root (long). No bombs. One `Tank` under the belly, only for looks. Number 120.
- NO tail planes (no `Stab*`): `Flaperon` and `Aileron` are the inner and outer elevons, both go up and down together for pitch and against each other for rolling (signs in `render.py`). One `Rudder` (slanted hinge, `geo.RH`), one `Nozzle`, `Gear*`, `Door*`. Origin of a piece = its hinge.
- Unlike the sheet, as on the real jet: half cones in the intakes and round intakes, probe for refuelling in front of the glass, long pod at the foot of the fin, two wheels on the nose leg, two guns below the intakes.
- Cockpit: `build.py` turns every face to its right side (Roblox does not draw backs), `check_cockpit.py` proves it: no hits on backs from the eye except a few rays on edges, all screens look at the pilot, helmet outward.
- For the game: still to make `patches.py`, `places.py`, `cards.py` and the Studio scripts (copy from `../mig21`). The wheels stand (-1.66 - .35) * 1.745 = 3.51 studs below the middle; the game wants 4.333, so DOWN = -.825.

## Into the game (scripts ready 2 Jan 2027, not run yet)

`places.py` (points), `patches.py` (emblem on the fin, stickers on the nose), `cards.py` (shop pictures), then in Studio (Edit) `build_in_studio.luau` and `install_scripts.luau` after putting in the asset ids. Way back: `ServerStorage.ScriptBackup.*_before_mirage2000`.

- 2230 km/h, turning 1.2, health 90, 55 000 coins, 6 rockets, no bombs.
- No tail planes: JetParts gets `Elevons = true` (the four flaps of the wing do pitch and roll) and must not wait for `StabR`. The changes are written against the repo copy of JetParts: compare with the script in Studio first.
