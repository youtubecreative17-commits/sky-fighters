# Cockpits seen from the wrong side (30 Dec 2026)

Roblox does not draw the back of a face. `build.py` of the planes leaves the piece `Cockpit` out of `normals_make_consistent`, so:

- Su-25, F-22: the pilot is right, but the instrument panel and its screens look to the nose, away from the pilot.
- F-5, F-35, MiG-21, MiG-31, MiG-29, Su-27, Su-57, F-15, F-14, A-10, F/A-18, F-16 (and the F-4 model, not in the game): the screens are right, but pilot, seat and all other closed bodies are inside out (hollow helmet).
- Harrier: right.

`fix.py` takes the finished glb files and writes one glb with repaired cockpits (bodies turned, open sheets get a second side; UV and size stay, 68-136 triangles more). `install.luau` swaps the meshes in Studio; run 2 Jan 2027, place version 291 (old ones: ServerStorage.ScriptBackup.Cockpit_<ID>_before_fix).
New planes: do this in build.py before the UV step, see `../harrier/build.py`.
The pictures (detail.png) of the twelve planes were baked with the bodies inside out, so their pilots stay a little darker than on the Su-25.
