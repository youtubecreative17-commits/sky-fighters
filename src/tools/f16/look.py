"""quick grey pictures.   python3 look.py model.blend out.png"""
import bpy, sys, math
from mathutils import Vector
from PIL import Image
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = 800, 500
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .7, 1)
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (.6, .4, .5); sc.collection.objects.link(sun)
g = bpy.data.materials['Glass']; g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .3; b.inputs['Base Color'].default_value = (.1, .1, .1, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
views = [((0, 0, 50), 28.5, 1), ((-50, 0, 1), 28.5, 1), ((0, 50, 0), 20, 1), ((0, 0, -50), 28.5, 1), ((-17, 24, 8), 50, 0), ((16, -24, 9), 50, 0), ((-12, 17, -7), 40, 0), ((-7, 13, 5), 45, 0)]
if len(sys.argv) > 3: views = [views[int(i)] for i in sys.argv[3].split(',')]
ims = []
for i, (p, f, o) in enumerate(views):
    cam.location = p
    t = Vector((0, 6.5, 1.0)) if f == 45 else Vector((0, 0, .5)) 
    if o: t = Vector((0, 0, p[2] * 0 + (.8 if p[2] < 2 and p[2] > -2 else 0)))
    cam.rotation_euler = (t - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    if o and abs(p[2]) > 40: cam.rotation_euler = (0 if p[2] > 0 else math.pi, 0, math.pi / 2)
    cam.data.type = 'ORTHO' if o else 'PERSP'; cam.data.ortho_scale = f if o else 1; cam.data.lens = f
    sc.render.filepath = f'/tmp/v{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/v{i}.png').convert('RGB'))
n = len(ims); W = Image.new('RGB', (1600 if n > 1 else 800, 500 * ((n + 1) // 2)))
for i, im in enumerate(ims): W.paste(im, (800 * (i % 2), 500 * (i // 2)))
W.save(sys.argv[2])
