# Skins and the shop catalogue

- `SF_JetSkin.glb`: one painted shell of the jet and the glowing lines (Glow_*). `SF_JetPatches.glb`: emblem and sticker patches.
- In the place they are `ReplicatedStorage.JetCosmetics`; attribute `Offset` = place relative to the middle of the jet.
- `src/paint.py` paints the textures from `bake_masks.png` (baked in Blender: shade, edges, panels). `thumb.html`, `ribbon.py`: shop pictures.
- Pictures with clear places on a MeshPart: `TextureID` with `Transparency = 0.02`. Decals do not show, `Transparency = 0` is opaque.
- The jet of the start menu is the one in `World.Airport.ParkedJets` with the attribute `MenuJet`.
- Combat (its copy here is older than the place) needs: `shotDown` sends `attacker.UserId`, `Killed` fires `(model, attacker, position)`.
