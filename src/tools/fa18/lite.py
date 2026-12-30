"""model.blend -> SF_FA18_lite.glb: the jet that only stands (parked and deck jets), 3 pieces, few triangles.
The pictures are the same as of the full jet.   python3 lite.py <out dir>"""
import bpy, sys
OUT = sys.argv[1]
KEEP = {'Body': .30, 'Glass': .3, 'Cockpit': .22, 'NozzleL': .16, 'NozzleR': .16, 'GearNose': .4, 'GearMainL': .4, 'GearMainR': .4,
        'Bomb1': .3, 'Bomb2': .3, 'TankL': .4, 'TankR': .4, 'StabL': .7, 'StabR': .7}
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
groups = {}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
    r = KEEP.get(o.name, .5 if o.name.startswith('Rocket') else 1)
    if r < 1:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; m.use_symmetry = o.name == 'Body'; m.symmetry_axis = 'X'
        bpy.ops.object.modifier_apply(modifier='d')
    groups.setdefault(o.data.materials[0].name, []).append(o)
origin = bpy.data.objects['Body'].matrix_world.copy()
for key, obs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    main = next((o for o in obs if o.name in ('Body', 'Cockpit', 'Glass')))      # their origin is the middle of the jet
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = main
    if len(obs) > 1: bpy.ops.object.join()
    main.data.validate(); main.name = {'Paint': 'Body', 'Detail': 'Detail', 'Glass': 'Glass'}[key]
    print(main.name, sum(len(p.vertices) - 2 for p in main.data.polygons), main.location[:])
bpy.ops.export_scene.gltf(filepath=OUT + '/SF_FA18_lite.glb', export_format='GLB', export_materials='PLACEHOLDER', export_yup=True, use_selection=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/lite.blend')
