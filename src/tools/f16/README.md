# F-16

`geo.py` is the shape (metres), `build.py` makes the Blender meshes (1.745 studs in a metre, like the F/A-18), `bake.py` bakes places and soft shadows,
`paint.py` paints the skins, `glow.py` lays the glowing lines, `export.py` writes `SF_F16.glb`, `render.py` makes pictures.

    python3 build.py OUT; python3 bake.py OUT Paint 4096; python3 bake.py OUT Detail 2048
    python3 paint.py OUT surface detail grey desert digital blackout crimson arctic neon tiger storm shark
    python3 glow.py OUT; python3 patches.py OUT; python3 export.py OUT; python3 cards.py OUT

Needs `bpy`, `numba`, `pillow`. Finished files: `/mnt/project-files/f16/v2`.

- 23 pieces, 34584 triangles, 29124 in flight (landing gear, doors, wells hidden).
- `surface` writes `paint_normal`, `paint_rough`, `paint_metal`: relief, gloss and worn metal, the same for every skin. `detail` writes its own four pictures.
  In the game every skin is a SurfaceAppearance in `ReplicatedStorage.JetCosmetics.F16.Paint`, because scripts may not change its pictures.
- Skin picture (`skin_*.png`): Body, Flaperon*, Stab*, Rudder, Tank*, Door*. `detail.png`, the same for every skin: Cockpit, Nozzle, Rocket1-5, Gear*.
- The origin of a moving piece is its hinge. Flaperons and tails turn around the x axis, the rudder around its own slanted edge, the nozzle gets narrower by its size (0.86-1).
- `Glow_*` lies only on the fixed airframe; on the moving pieces the lines are painted.
- Doors have no closed position: hide them with the gear, the closed doors are painted on the belly.
- `patches.py` makes the places for emblems and stickers and the falcon on the fin (`SF_F16_patches.glb`). `cards.py` renders the small shop pictures.

In the game: `Shared.PlaneConfig` (list of planes), `JetParts` (gear, surfaces, nozzle, used rockets), `JetCosmetics` (skins), `Hangar` (buying and choosing).
Studio turns an imported glb by 180 degrees around y. Flaperons and tails use the Plastic material: SmoothPlastic flashes white in the sun on flat pieces.
