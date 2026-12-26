"""python3 render.py <out dir> <picture.png> '<json>'
json: skin, cam [x,y,z] and look [x,y,z] in studs (nose = +y), lens, gear 0/1, roll/pitch/bank of the jet, stick (moves the control surfaces), rockets, flame, bay 0..1 = weapon bays open (side = only the two small ones, main = only the two big ones), scene ground|sky|studio, clear 1 = no background, gold 1 = golden canopy, emblem = picture for the fins, sticker = for the nose (only with emblem), size, samples"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
OUT, PIC, o = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
G = lambda k, d: o.get(k, d)
K, MID, LIFT = 1.745, 10.6, .15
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
        if G('back', 0):        # faces seen from behind are red: in Roblox they are holes
            e_ = m.node_tree; g_ = e_.nodes.new('ShaderNodeNewGeometry'); x_ = e_.nodes.new('ShaderNodeMixShader'); r_ = e_.nodes.new('ShaderNodeEmission'); r_.inputs[0].default_value = (1, 0, 0, 1)
            e_.links.new(g_.outputs['Backfacing'], x_.inputs[0]); e_.links.new(b.outputs[0], x_.inputs[1]); e_.links.new(r_.outputs[0], x_.inputs[2]); e_.links.new(x_.outputs[0], e_.nodes['Material Output'].inputs[0])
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
    if q.name.startswith(('Gear', 'Door')): q.hide_render = not gear
    if q.name.startswith('Bomb'): q.hide_render = int(q.name[4:]) > G('bombs', 2)
    if q.name.startswith('Rocket'): q.hide_render = int(q.name[6:]) > G('rockets', 8)
    q.parent = jet
    if q.name.startswith(('Rocket', 'Bomb')) and not (G('bay', 0) or G('side', 0) or G('main', 0)): q.hide_render = True
st = G('stick', {})
rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X')
def turn(n, a, axis=(1, 0, 0)):
    ob[n].rotation_mode = 'QUATERNION'; ob[n].rotation_quaternion = Matrix.Rotation(math.radians(a), 4, Vector(axis)).to_quaternion()
p, r, y, fl = st.get('pitch', 0), st.get('roll', 0), st.get('yaw', 0), st.get('flap', 0)
turn('StabL', -p - r * .5); turn('StabR', -p + r * .5); turn('FlaperonL', fl - r); turn('FlaperonR', fl + r)
turn('AileronL', fl * .5 - r); turn('AileronR', fl * .5 + r)
import geo
for e, k in (('R', 1), ('L', -1)):
    a_, b_ = geo.up_fin(geo.R0, geo.RH(geo.R0), 0), geo.up_fin(geo.R1, geo.RH(geo.R1), 0)
    turn('Rudder' + e, y, Vector(((b_[0] - a_[0]) * k, a_[1] - b_[1], b_[2] - a_[2])))
    main, side = G('main', G('bay', 0)), G('side', G('bay', 0))
    turn('Bay1' + e, -92 * main * k, (0, 1, 0)); turn('Bay2' + e, 92 * main * k, (0, 1, 0))
    p_, q_ = geo.side_at(geo.SIDE[0], geo.T0), geo.side_at(geo.SIDE[1], geo.T0)
    turn('BaySide' + e, -112 * side * k, (-(q_[0] - p_[0]) * k, geo.SIDE[1] - geo.SIDE[0], p_[2] - q_[2]))
    v = G('vector', -.7 * p)                                  # the flat nozzles turn up and down
    turn('NozUp' + e, v); turn('NozLow' + e, v)
for color, lines in ():
    pass
if G('flame', 0):
    import numpy as np
    F = G('flame', 0)
    for i, (r0, L, colr, e, side) in enumerate([q + (w,) for q in ((.80, 11, (1, .42, .10), 2.2), (.62, 8, (1, .62, .22), 5), (.40, 4.6, (.75, .85, 1), 12)) for w in (1, -1)]):
        v, f = [], []; n = 20; m = 24
        for a in range(m + 1):
            u = a / m; rr = r0 * (1 - u)**.75 * (1 + .10 * math.cos(u * 26) * (1 - u))
            v += [(side * geo.EX * K + 1.05 * rr * math.cos(2 * math.pi * k / n), (MID - geo.NS - 1.35) * K - u * L * F, (geo.EZ + LIFT) * K + (.40 + .35 * u) * rr * math.sin(2 * math.pi * k / n)) for k in range(n)]
        f = [(a * n + k, a * n + (k + 1) % n, (a + 1) * n + (k + 1) % n, (a + 1) * n + k) for a in range(m) for k in range(n)]
        me = bpy.data.meshes.new('fl'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); q = bpy.data.objects.new('fl', me); sc.collection.objects.link(q); q.parent = jet
        mt = bpy.data.materials.new('fl'); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); N = t.nodes.new
        u = N('ShaderNodeOutputMaterial'); ad = N('ShaderNodeMixShader'); em = N('ShaderNodeEmission'); tp = N('ShaderNodeBsdfTransparent'); lw = N('ShaderNodeLayerWeight'); tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); mr = N('ShaderNodeMapRange'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; iv = N('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1
        em.inputs[0].default_value = (*colr, 1); em.inputs[1].default_value = e; lw.inputs[0].default_value = .35
        t.links.new(tc.outputs['Object'], sp.inputs[0]); t.links.new(sp.outputs[1], mr.inputs[0]); mr.inputs[1].default_value = (MID - geo.NS - 1.35) * K - L * F; mr.inputs[2].default_value = (MID - geo.NS - 1.35) * K; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = .55
        t.links.new(lw.outputs['Facing'], iv.inputs[1]); t.links.new(iv.outputs[0], mu.inputs[0]); t.links.new(mr.outputs[0], mu.inputs[1]); t.links.new(mu.outputs[0], ad.inputs[0]); t.links.new(tp.outputs[0], ad.inputs[1]); t.links.new(em.outputs[0], ad.inputs[2]); t.links.new(ad.outputs[0], u.inputs[0])
        me.materials.append(mt)
    li = bpy.data.lights.new('fl', 'POINT'); li.energy = 900; li.color = (1, .55, .2); q = bpy.data.objects.new('fli', li); sc.collection.objects.link(q); q.parent = jet; q.location = (0, (MID - geo.NS - 1.6) * K, 0)
import os
gp = f"{OUT}/glow_{G('skin', 'grey')}.json"
if os.path.exists(gp):
    for color, (v, f) in json.load(open(gp)).items():
        me = bpy.data.meshes.new('gl'); me.from_pydata(v, [], f); q = bpy.data.objects.new('gl', me); sc.collection.objects.link(q); q.parent = jet
        mt = bpy.data.materials.new('gl'); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; c = [(int(color[i:i + 2], 16) / 255)**2.2 for i in (0, 2, 4)]
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 1.6; b.inputs['Base Color'].default_value = (*c, 1); me.materials.append(mt)
if G('emblem', ''):
    bpy.ops.import_scene.gltf(filepath=OUT + '/SF_F22_patches.glb')
    for q in list(bpy.context.selected_objects):
        pic = o['emblem'] if q.name.startswith('Emblem') else G('sticker', '')
        if not pic: bpy.data.objects.remove(q); continue
        q.parent = jet; m = bpy.data.materials.new('em'); m.use_nodes = True; t = m.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(pic); b = t.nodes['Principled BSDF']
        t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .6; q.data.materials.clear(); q.data.materials.append(m)
jet.rotation_euler = [math.radians(a) for a in G('jet', [0, 0, 0])]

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
    me = bpy.data.meshes.new('gr'); R = 400; z = -1.95 * K; me.from_pydata([(-R, -R, z), (R, -R, z), (R, R, z), (-R, R, z)], [], [(0, 1, 2, 3)]); q = bpy.data.objects.new('gr', me); sc.collection.objects.link(q)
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
if G('where', ''):      # places in the picture (0..1 from the upper left corner) of the ends of both nozzles
    from bpy_extras.object_utils import world_to_camera_view as see
    json.dump([(c.x, 1 - c.y) for c in (see(sc, cam, Vector((x, min((q.matrix_world @ v.co).y for q in parts if q.name.startswith('Nozzle') for v in q.data.vertices), -.1))) for x in (2.62, -2.62))], open(o['where'], 'w'))
