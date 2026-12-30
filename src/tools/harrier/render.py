"""python3 render.py <out dir> <picture.png> '<json>'
json: skin (clay = only the shape, with back 1 wrong sides are red), cam [x,y,z] and look [x,y,z] in studs (nose = +y), lens, gear 0/1, roll/pitch/bank of the jet, stick (moves the control surfaces), rockets, bombs, scene ground|sky|studio, clear 1 = no background, gold 1 = golden canopy, emblem and sticker = pictures, size, samples"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
OUT, PIC, o = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
G = lambda k, d: o.get(k, d)
K, MID, LIFT = 1.745, 7.0, -.183
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
sc = bpy.context.scene; ob = bpy.data.objects


def tex(m, path, rough, metal=0.0):
    """colour and, when they are there, relief, gloss and bare metal (as SurfaceAppearance shows them)"""
    m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; N = t.nodes.new
    def pic(q, data=True):
        i = N('ShaderNodeTexImage'); i.image = bpy.data.images.load(q); i.interpolation = 'Cubic'
        if data: i.image.colorspace_settings.name = 'Non-Color'
        return i.outputs[0]
    t.links.new(pic(path, False), b.inputs['Base Color'])
    k = path.rsplit('/', 1)[0] + '/' + ('paint' if m.name == 'Paint' else 'detail')
    if not os.path.exists(k + '_normal.png'): b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return
    t.links.new(pic(k + '_rough.png'), b.inputs['Roughness']); t.links.new(pic(k + '_metal.png'), b.inputs['Metallic'])
    n = N('ShaderNodeNormalMap'); t.links.new(pic(k + '_normal.png'), n.inputs['Color']); t.links.new(n.outputs[0], b.inputs['Normal'])


res = G('res', 2048)
from PIL import Image
def small(p):
    if res == 2048: return p
    q = f'/tmp/{res}_' + p.rsplit('/', 1)[1]; Image.open(p).resize((res, res), Image.LANCZOS).save(q); return q
if G('skin', '') == 'clay':      # only the shape
    for k in ('Paint', 'Detail'):
        m = bpy.data.materials[k]; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.4, .42, .45, 1) if k == 'Paint' else (.2, .2, .2, 1); b.inputs['Roughness'].default_value = .4
        if G('back', 0):
            t = m.node_tree; ge = t.nodes.new('ShaderNodeNewGeometry'); mi = t.nodes.new('ShaderNodeMixRGB'); mi.inputs[1].default_value = b.inputs['Base Color'].default_value; mi.inputs[2].default_value = (1, 0, 0, 1); t.links.new(ge.outputs['Backfacing'], mi.inputs[0]); t.links.new(mi.outputs[0], b.inputs['Base Color'])
else:
    tex(bpy.data.materials['Paint'], (f"{OUT}/skin_{G('skin', 'grey')}.png"), .46, .0)
    tex(bpy.data.materials['Detail'], f'{OUT}/detail.png', .42, .15)
g = bpy.data.materials['Glass']; g.use_nodes = True; t = g.node_tree; t.nodes.clear()
mo = t.nodes.new('ShaderNodeOutputMaterial'); mx = t.nodes.new('ShaderNodeMixShader'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); gl = t.nodes.new('ShaderNodeBsdfGlossy'); fr = t.nodes.new('ShaderNodeMapRange'); lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22
gold = G('gold', 0); tr.inputs[0].default_value = (.80, .42, .06, 1) if gold else (.80, .78, .72, 1); gl.inputs[0].default_value = (1, .62, .12, 1) if gold else (1, 1, 1, 1); gl.inputs['Roughness'].default_value = .03; fr.inputs[3].default_value = .45 if gold else .05; fr.inputs[4].default_value = .75; t.links.new(lw.outputs['Facing'], fr.inputs[0])
t.links.new(fr.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], mo.inputs[0])

jet = bpy.data.objects.new('Jet', None); sc.collection.objects.link(jet)
parts = [q for q in ob if q.type == 'MESH']
gear = G('gear', 1)
for q in parts:
    if q.name.startswith(('Gear', 'Door')): q.hide_render = not gear and not q.name.startswith('GearSide')
    if q.name.startswith('GearSide') and not gear: q.rotation_euler = (math.radians(-84), 0, 0)      # folds back and stays outside
    if q.name.startswith('Rocket'): q.hide_render = int(q.name[6:]) > G('rockets', 4)
    if q.name.startswith('Bomb'): q.hide_render = int(q.name[4:]) > G('bombs', 2)
    q.parent = jet
st = G('stick', {})
rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X')
def turn(n, a, axis=(1, 0, 0)):
    ob[n].rotation_mode = 'QUATERNION'; ob[n].rotation_quaternion = Matrix.Rotation(math.radians(a), 4, Vector(axis)).to_quaternion()
if G('noglass', 0): ob['Glass'].hide_render = True
p, r, y, fl = st.get('pitch', 0), st.get('roll', 0), st.get('yaw', 0), st.get('flap', 0)
import geo
turn('Rudder', y, Vector((0, -(geo.RH(1.5) - geo.RH(.5)), 1)).normalized())
for e, k in (('L', 1), ('R', -1)):      # every surface turns around its own slanted hinge
    h_ = lambda f, x0, x1, dz: Vector((x1 - x0, k * (f(x1) - f(x0)), -k * dz)).normalized()
    turn('Flaperon' + e, fl, h_(geo.HINGE, geo.F0, geo.F1, geo.WZ(geo.F1) - geo.WZ(geo.F0))); turn('Aileron' + e, fl * .4 - k * r, h_(geo.HINGE, geo.F2, geo.F3, geo.WZ(geo.F3) - geo.WZ(geo.F2)))
    turn('Stab' + e, -p, (1, 0, 0))
    for q in 'FB': turn('Vector' + q + e, st.get('hover', 0))      # 0 = back, 90 = down
import os
gp = f"{OUT}/glow_{G('skin', 'grey')}.json"
if os.path.exists(gp):
    for color, (v, f) in json.load(open(gp)).items():
        me = bpy.data.meshes.new('gl'); me.from_pydata(v, [], f); q = bpy.data.objects.new('gl', me); sc.collection.objects.link(q); q.parent = jet
        mt = bpy.data.materials.new('gl'); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; c = [(int(color[i:i + 2], 16) / 255)**2.2 for i in (0, 2, 4)]
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 1.6; b.inputs['Base Color'].default_value = (*c, 1); me.materials.append(mt)
if G('emblem', ''):
    bpy.ops.import_scene.gltf(filepath=OUT + '/SF_Harrier_patches.glb')
    for q in list(bpy.context.selected_objects):
        pic = o['emblem'] if q.name == 'Emblem' else G('sticker', '')
        if not pic: bpy.data.objects.remove(q); continue
        q.parent = jet; m = bpy.data.materials.new('em'); m.use_nodes = True; t = m.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(pic); b = t.nodes['Principled BSDF']
        t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .6; q.data.materials.clear(); q.data.materials.append(m)
jet.rotation_euler = [math.radians(a) for a in G('jet', [0, 0, 0])]
jet.location = (0, 0, G('lift', 0))      # hovers this many studs above the ground

kind = G('scene', 'studio'); W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; t = W.node_tree; bg = t.nodes['Background']
tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); ra = t.nodes.new('ShaderNodeValToRGB'); t.links.new(tc.outputs['Generated'], sp.inputs[0]); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1
t.links.new(sp.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], bg.inputs[0]); e = ra.color_ramp.elements
def ramp(rows):
    while len(e) < len(rows): e.new(.5)
    for q, (a, c) in zip(e, rows): q.position = a; q.color = (*c, 1)
if kind == 'studio': ramp([(0, (.10, .11, .13)), (.5, (.20, .22, .25)), (.75, (.55, .6, .66)), (1, (.95, .97, 1))])
else: ramp([(0, (.12, .20, .26)), (.44, (.22, .34, .42)), (.497, (.55, .68, .76)), (.53, (.50, .66, .82)), (.7, (.17, .36, .66)), (1, (.05, .15, .40))])
bg.inputs[1].default_value = .9
s = bpy.data.lights.new('s', 'SUN'); s.energy = G('sun', 3.6); s.angle = .02; s.color = (1, .95, .87); q = bpy.data.objects.new('s', s); sc.collection.objects.link(q); q.rotation_euler = [math.radians(a) for a in G('sunrot', [42, 14, -150])]
if kind in ('ground', 'studio') and not G('clear', 0):
    me = bpy.data.meshes.new('gr'); R = 400; z = (geo.G + LIFT) * K; me.from_pydata([(-R, -R, z), (R, -R, z), (R, R, z), (-R, R, z)], [], [(0, 1, 2, 3)]); q = bpy.data.objects.new('gr', me); sc.collection.objects.link(q)
    m = bpy.data.materials.new('gr'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .75 if kind == 'ground' else .5; me.materials.append(m)
    if kind == 'ground':
        tc = t.nodes.new('ShaderNodeTexCoord'); br = t.nodes.new('ShaderNodeTexBrick'); no = t.nodes.new('ShaderNodeTexNoise'); mx = t.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .55
        br.offset = 0; br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 14; br.inputs['Row Height'].default_value = 14; br.inputs['Mortar Size'].default_value = .07
        br.inputs['Color1'].default_value = (.33, .33, .32, 1); br.inputs['Color2'].default_value = (.29, .29, .285, 1); br.inputs['Mortar'].default_value = (.12, .12, .12, 1); no.inputs['Scale'].default_value = .22; no.inputs['Detail'].default_value = 8
        t.links.new(tc.outputs['Object'], br.inputs[0]); t.links.new(tc.outputs['Object'], no.inputs[0]); t.links.new(br.outputs[0], mx.inputs[1]); t.links.new(no.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (.10, .11, .125, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = G('lens', 50); cam.data.clip_end = 3000
cam.location = G('cam', [-22, 26, 7]); d = Vector(G('look', [0, 0, 0])) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
if 'ortho' in o: cam.data.type = 'ORTHO'; cam.data.ortho_scale = o['ortho']
if G('camroll', None) is not None: cam.rotation_euler.rotate_axis('Z', math.radians(o['camroll']))
sc.render.film_transparent = bool(G('clear', 0)); sc.render.engine = 'CYCLES'; sc.cycles.samples = G('samples', 24); sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 10
sc.render.resolution_x, sc.render.resolution_y = G('size', [1200, 700]); sc.view_settings.view_transform = 'Standard' if kind != 'x' else 'AgX'
sc.view_settings.exposure = G('exp', -.35); sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = PIC; bpy.ops.render.render(write_still=True)
