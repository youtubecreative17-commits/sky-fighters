"""python3 render.py <out dir> <picture.png> <camera x,y,z> <look x,y,z> [lens]   (nose = -y, studs)"""
import bpy, sys, math
from mathutils import Vector
OUT, PIC, CAM, LOOK = sys.argv[1], sys.argv[2], *[[float(q) for q in a.split(',')] for a in sys.argv[3:5]]
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend'); sc = bpy.context.scene
m = bpy.data.objects['Skin'].data.materials[0]; m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
def pic(name, data=True):
    i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{OUT}/{name}.png')
    if data: i.image.colorspace_settings.name = 'Non-Color'
    return i.outputs[0]
t.links.new(pic('skin_usual', False), b.inputs['Base Color']); t.links.new(pic('paint_rough'), b.inputs['Roughness']); t.links.new(pic('paint_metal'), b.inputs['Metallic'])
n = t.nodes.new('ShaderNodeNormalMap'); t.links.new(pic('paint_normal'), n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal'])
LOOKS = {'Dark': ((.018, .020, .024), .5, 0), 'Gear': ((.5, .52, .54), .4, .6), 'White': ((.70, .70, .66), .4, 0), 'Glass': ((.010, .035, .045), .06, 0), 'Body': ((.107, .127, .156), .5, 0)}
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name == 'Skin': continue
    c, r, k = next(v for q, v in LOOKS.items() if q in o.name)
    q = bpy.data.materials.new(o.name); q.use_nodes = True; p = q.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = r; p.inputs['Metallic'].default_value = k
    o.data.materials.clear(); o.data.materials.append(q)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .62, .74, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.6; s.angle = .02; q = bpy.data.objects.new('s', s); sc.collection.objects.link(q); q.rotation_euler = [math.radians(a) for a in (42, 14, -30)]
g = bpy.data.meshes.new('g'); g.from_pydata([(-400, -400, -4.33), (400, -400, -4.33), (400, 400, -4.33), (-400, 400, -4.33)], [], [(0, 1, 2, 3)]); q = bpy.data.objects.new('g', g); sc.collection.objects.link(q)
q = bpy.data.materials.new('g'); q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.3, .3, .3, 1); g.materials.append(q)
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.location = CAM; c.data.lens = float(sys.argv[5]) if len(sys.argv) > 5 else 45
c.rotation_euler = (Vector(LOOK) - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1500, 850
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.35; sc.render.filepath = PIC; bpy.ops.render.render(write_still=True)
