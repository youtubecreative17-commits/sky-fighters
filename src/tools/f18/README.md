# The usual grey on the first F/A-18

The grey of the F-16 (`../f16/paint.py`, skin `grey`) on the old simple F/A-18, on its mesh `Skin` (`/mnt/project-files/skins/SF_JetSkin.glb`).

    python3 bake.py OUT SF_JetSkin.glb SF_FighterPlayer.glb 4096; python3 grey.py OUT; python3 render.py OUT picture.png -20,-24,9 0,0,.5

Finished pictures: `/mnt/project-files/f18-grey`. A new F/A-18 with its own shape is made separately.
