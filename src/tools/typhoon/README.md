# Eurofighter Typhoon (one seat), after the real jet (no reference sheet)

The same way as the F-4 (branch of its thread) and the Harrier (`../harrier`); tools of `../f16` and `../fa18` are used from here.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048      (the two bakes side by side)
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (side by side)
    python3 export.py OUT; python3 shots.py OUT [p1 ... p8]      (the pictures shown to the owner)

- 30 pieces, 46900 triangles on the ground; Body 16600 (one piece must stay under 20000).
- Measured on typhoon_schem_01.jpg and photos of aerospaceweb.org/aircraft/fighter/typhoon/. 15.96 m with the fin, span 10.95 m. Middle of the jet 7.9 m from the nose, .633 m above the wing (`MID`, `LIFT`): the wheels stand 4.333 studs below it, no `DOWN` needed in Studio.
- `StabR/L` are the FOREPLANES in front of the wing: to pull the nose up they must turn the other way round than a tail plane. Check the sign in JetParts.
- 8 rockets, fired in pairs: `1/2` short ones outside, `3/4` Meteor under the wings, `5/6` rear and `7/8` front Meteor at the belly. `Bomb1/2` on the inner pylons. No tanks. Number 120. One `Rudder`, `Flaperon` (inner) and `Aileron` (outer), `NozzleR/L`, `GearMain` fold sideways inwards, `GearNose` backwards.
- Cockpit: panel, screens, pilot and seat have the right side outside; `render.py` with `"cull": 1` hides the backs of faces as Roblox does, use it to check.
- Only the grey paint. Not in the game. Still to make: places.py, patches.py, cards.py, the Studio scripts, speed/health/price.
