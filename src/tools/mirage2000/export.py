"""model.blend -> SF_MIRAGE2000.glb (all pieces, origin of a moving piece = its hinge) and glow strips.   python3 export.py <out dir>"""
import bpy, sys, json, glob
OUT = sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
for p in sorted(glob.glob(OUT + '/glow_*.json')):
    for i, (c, (v, f)) in enumerate(json.load(open(p)).items()):
        me = bpy.data.meshes.new('g'); me.from_pydata(v, [], f)
        bpy.context.collection.objects.link(bpy.data.objects.new('Glow_' + p.split('glow_')[1][:-5] + (str(i + 1) if i else ''), me))
bpy.ops.export_scene.gltf(filepath=OUT + '/SF_MIRAGE2000.glb', export_format='GLB', export_materials='PLACEHOLDER', export_yup=True, use_selection=False)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=OUT + '/SF_MIRAGE2000.glb')
n = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'}
base = {k: v for k, v in n.items() if not k.startswith('Glow')}
fly = sum(v for k, v in base.items() if not k.startswith(('Gear', 'Door')))
print('pieces', len(base), 'on the ground', sum(base.values()), 'in flight', fly, 'largest', max(base.items(), key=lambda q: q[1]))
print({k: v for k, v in n.items() if k.startswith('Glow')})
