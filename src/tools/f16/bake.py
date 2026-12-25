"""model.blend -> maps.npz: for every texel place, normal, piece, paint number; soft shadow (Cycles); worn edges.
python3 bake.py <out dir> <Paint|Detail> <size>"""
import bpy, sys, os
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFilter
OUT, KEY, S = sys.argv[1], sys.argv[2], int(sys.argv[3])
K, MID = 1.745, 7.2
bpy.ops.wm.open_mainfile(filepath=OUT + '/model.blend')
sc = bpy.context.scene
obs = sorted([o for o in bpy.data.objects if o.data.materials and o.data.materials[0].name == KEY], key=lambda o: o.name)


@njit(cache=True)
def fill(uv, P, N, val, pos, nor, idm, S):
    for t in range(len(uv)):
        a, b, c = uv[t]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9:
            continue
        x0, x1 = int(max(0, np.floor(min(a[0], b[0], c[0]) - 1.5))), int(min(S - 1, np.ceil(max(a[0], b[0], c[0]) + 1.5)))
        y0, y1 = int(max(0, np.floor(min(a[1], b[1], c[1]) - 1.5))), int(min(S - 1, np.ceil(max(a[1], b[1], c[1]) + 1.5)))
        e = 1.2 * max(np.hypot(b[0] - a[0], b[1] - a[1]), np.hypot(c[0] - a[0], c[1] - a[1]), np.hypot(c[0] - b[0], c[1] - b[1])) / abs(d)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5
                v = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d
                w = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d
                u = 1 - v - w
                m = min(u, v, w)
                inside = m >= -1e-6
                if inside or (m > -e and idm[y, x] < 0):
                    for k in range(3):
                        pos[y, x, k] = u * P[t, 0, k] + v * P[t, 1, k] + w * P[t, 2, k]
                        nor[y, x, k] = u * N[t, 0, k] + v * N[t, 1, k] + w * N[t, 2, k]
                    idm[y, x] = val[t] if inside else (val[t] if idm[y, x] < 0 else idm[y, x])


uv, P, N, val, lines = [], [], [], [], []
for i, o in enumerate(obs):
    me, M = o.data, np.array(o.matrix_world)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) + M[:3, 3]
    li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
    nn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', nn)
    u = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', u)
    pm = np.empty(len(me.polygons), int); me.attributes['paint'].data.foreach_get('value', pm)
    u = u.reshape(-1, 3, 2) * S; u[..., 1] = S - u[..., 1]
    uv.append(u); P.append(co[li].reshape(-1, 3, 3)); N.append(nn.reshape(-1, 3, 3)); val.append(pm + 100 * i)
    e_sharp = np.zeros(len(me.edges), bool)
    if 'sharp_edge' in me.attributes: me.attributes['sharp_edge'].data.foreach_get('value', e_sharp)
    le = np.empty(len(me.loops), int); me.loops.foreach_get('edge_index', le)
    for f, q in enumerate(le.reshape(-1, 3)):
        for k in range(3):
            if e_sharp[q[k]]: lines.append((tuple(u[f, k]), tuple(u[f, (k + 1) % 3])))
uv, P, N, val = np.concatenate(uv), np.concatenate(P), np.concatenate(N), np.concatenate(val)
a3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum() / 2
a2 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1])).sum() / 2
print(KEY, 'used', round(a2 / S / S, 3), 'px per stud', round((a2 / a3)**.5, 1))
pos, nor, idm = np.zeros((S, S, 3)), np.zeros((S, S, 3)), np.full((S, S), -1)
fill(uv, P, N, val, pos, nor, idm, S)
im = Image.new('L', (S, S)); d = ImageDraw.Draw(im)
for a, b in lines: d.line([a, b], fill=255, width=max(2, S // 700))
edge = np.asarray(im.filter(ImageFilter.GaussianBlur(S / 1400)), np.float32) / 255
# soft shadow
hide = {'Paint': ('Rocket', 'Gear', 'Glass', 'Door'), 'Detail': ('Glass', 'Door', 'GearWells')}[KEY]
for o in bpy.data.objects:
    if o.name.startswith(hide) and o not in obs: o.hide_render = True
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False
w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 1.6 if KEY == 'Paint' else .8
B = 1024; img = bpy.data.images.new('ao', B, B, float_buffer=True)
m = bpy.data.materials[KEY]; m.use_nodes = True
tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; m.node_tree.nodes.active = tn
bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.hide_render = False; o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.object.bake(type='AO', margin=6)
ao = np.empty(B * B * 4, np.float32); img.pixels.foreach_get(ao); ao = ao.reshape(B, B, 4)[::-1, :, 0]
ao = Image.fromarray((np.clip(ao, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.8)).resize((S, S), Image.BICUBIC)
np.savez(f'{OUT}/maps_{KEY}.npz', x=(pos[..., 0] / K).astype(np.float32), s=(MID - pos[..., 1] / K).astype(np.float32), z=(pos[..., 2] / K).astype(np.float32),
         n=nor.astype(np.float32), id=idm.astype(np.int16), names=np.array([o.name for o in obs]), ao=np.asarray(ao, np.float32) / 255, edge=edge)
