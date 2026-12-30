# Su-25, after the reference sheet of 26 Dec 2026 and the real jet

The same way as the F-5 (`../f5`, `../fa18`, `../f16`; their tools are used from here). The shape follows the real jet where the sheet is wrong.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface; python3 paint.py OUT grey; python3 paint.py OUT detail      (side by side: about 3 minutes)
    python3 export.py OUT
    python3 shots.py OUT      (the six pictures shown to the owner, with their cameras)
    python3 render.py OUT picture.png '{"skin":"clay","back":1}'      (only the shape, faces seen from behind are red)

- 30 pieces, 40700 triangles on the ground, 34800 in flight; Body 19397 (one piece must stay under 20000).
- Places measured on su25_schem_01.gif and photos of aerospaceweb.org. Middle of the jet 7.3 m from the nose, .25 m BELOW the wing (`MID`, `LIFT`); the wheels stand 3.408 studs below it, the game wants 4.333: `DOWN` in build_in_studio.luau moves everything .925 lower.
- Unlike the sheet, as on the real jet: one fin, oval intakes, nozzles far in front of the tail, one wheel on every leg, two probes, glass window of the laser in the nose, gun below left, step in the front edge of the wing, ten pylons.
- 6 rockets, fired in pairs: `Rocket1/2` small ones on the outer pylons, `3/4` and `5/6` big ones. `Bomb1/2` on the second pylons. `TankR/L` only for looks. Number 125.
- Moving (origin = hinge, axes in `render.py`): `Flaperon` (flap), `Aileron`, one `Rudder`, `Stab` (only the elevators), `Gear*`, `Door*`.
- No afterburner on the real jet: `ExhaustR/L` are fixed, there is no `Nozzle*` and no flame (like the A-10).
- `ASIS` in build.py: open surfaces that Blender must not turn; ducts, belts and the hole of the gun are turned by hand there.
- `patches.py` (emblem on both sides of the fin under the number, stickers on the nose), `cards.py` (shop card), `places.py` (hinges for Studio).
- `build_in_studio.luau`, then `install_scripts.luau` put the plane into the game (asset ids are in them; the template is made from the A-10). Id `SU25`, 1080 km/h, turning 0.9, health 155, price 22000, x1.5 against the ground: chosen by Claude close to the A-10.
- In the game since version 286. Also changed that day by hand in FlightClient, for all planes: a nose once lifted on the runway stays up down to .88 of `AutoRotateSpeed`; before, it could bob at that speed along the whole runway.
- Only the grey paint so far, 6 shop skins later.
