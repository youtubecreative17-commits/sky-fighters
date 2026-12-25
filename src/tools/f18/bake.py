"""The look of the F/A-18 is painted on the mesh "Skin" (src: SF_JetSkin.glb, one picture for the whole jet).
python3 bake.py <out dir> <SF_JetSkin.glb> <SF_FighterPlayer.glb> <size>   ->  maps_Paint.npz (as ../f16/bake.py) + model.blend"""
import bpy, sys, pathlib
import numpy as np
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'f16'))
from fill import fill
OUT, SKIN, JET, S = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
K, NOSE = 1.745, 13.2          # studs in a metre; y of the nose

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=JET)
for o in list(bpy.data.objects):
    if o.name in ('FlyClean__Body', 'FlyClean__Body2'): bpy.data.objects.remove(o)      # the skin lies there
    elif o.name.startswith('FlyGear') and o.type == 'MESH': o.location.x -= 100
have = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SKIN)
for o in set(bpy.data.objects) - have:
    if o.name != 'Skin': bpy.data.objects.remove(o)
ob = bpy.data.objects['Skin']; me = ob.data
co = np.array([(ob.matrix_world @ v.co)[:] for v in me.vertices])
f = np.array([p.vertices[:] for p in me.polygons]); P = co[f]
nn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', nn)
R = np.array(ob.matrix_world.to_3x3()); N = (nn.reshape(-1, 3) @ R.T).reshape(-1, 3, 3)
uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv)
uv = uv.reshape(-1, 3, 2) * S; uv[..., 1] = S - uv[..., 1]
# separate pieces of the airframe, by place
key = {}; vid = np.array([key.setdefault(tuple(np.round(c, 3)), len(key)) for c in co]); par = list(range(len(key)))
def root(a):
    while par[a] != a: a = par[a]
    return a
for t in f:
    a, b, c = (root(vid[i]) for i in t); par[b] = a; par[root(c)] = a
comp = np.array([root(vid[t[0]]) for t in f])
def kind(q):
    lo, hi = q.min(0), q.max(0); ax = max(-lo[0], hi[0])
    if lo[0] < 0 < hi[0]: return 'Body' if ax > 2 else 'Spine'
    if hi[2] > 6: return 'Rudder' if hi[1] > 13.5 else 'Fin'
    if ax > 11: return 'Flap' if ax < 11.4 else 'Wing'
    if ax > 6.5 and lo[1] > 9: return 'Stab'
    return 'Pylon' if hi[0] - lo[0] < .3 else 'Lerx' if hi[2] - lo[2] < .4 else 'Engine'
NAMES = ['Body', 'Spine', 'Rudder', 'Fin', 'Flap', 'Wing', 'Stab', 'Pylon', 'Lerx', 'Engine']
val = np.zeros(len(f), int)
for c in np.unique(comp): val[comp == c] = 100 * NAMES.index(kind(P[comp == c].reshape(-1, 3)))
pos, nor, idm = np.zeros((S, S, 3)), np.zeros((S, S, 3)), np.full((S, S), -1)
fill(uv, P, N, val, pos, nor, idm, S)
# worn edges: where two faces meet at an angle
fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1), 1e-9)[:, None]
E = defaultdict(list)
for i, t in enumerate(f):
    for k in range(3): E[tuple(sorted((vid[t[k]], vid[t[(k + 1) % 3]])))].append((i, k))
im = Image.new('L', (S, S)); d = ImageDraw.Draw(im)
for q in E.values():
    if len(q) == 2 and fn[q[0][0]] @ fn[q[1][0]] < .75:
        for i, k in q: d.line([tuple(uv[i, k]), tuple(uv[i, (k + 1) % 3])], fill=255, width=S // 700)
edge = np.asarray(im.filter(ImageFilter.GaussianBlur(S / 1400)), np.float32) / 255
# soft shadow
m = bpy.data.materials.new('Paint'); m.use_nodes = True; me.materials.clear(); me.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/model.blend')
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith('FlyGear') or 'White' in o.name or 'Glass' in o.name): o.hide_render = True
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False
w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 1.6
B = 1024; img = bpy.data.images.new('ao', B, B, float_buffer=True)
tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; m.node_tree.nodes.active = tn
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.object.bake(type='AO', margin=6)
ao = np.empty(B * B * 4, np.float32); img.pixels.foreach_get(ao); ao = ao.reshape(B, B, 4)[::-1, :, 0]
ao = Image.fromarray((np.clip(ao, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.8)).resize((S, S), Image.BICUBIC)
np.savez(f'{OUT}/maps_Paint.npz', x=(pos[..., 0] / K).astype(np.float32), s=((pos[..., 1] + NOSE) / K).astype(np.float32), z=(pos[..., 2] / K).astype(np.float32),
         n=nor.astype(np.float32), id=idm.astype(np.int16), names=np.array(NAMES), ao=np.asarray(ao, np.float32) / 255, edge=edge)
