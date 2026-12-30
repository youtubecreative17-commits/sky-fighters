"""The pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 ... p7; first name 'small' = quick)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-15, 19, 4.6], 'look': [-.6, 1.6, -1.0], 'lens': 35, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-13.5, -18, 6], 'look': [.2, -1.9, -.7], 'lens': 35, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-19, 16, 4], 'look': [-.6, 1.7, -.6], 'lens': 32, 'exp': .1, 'jet': [6, -26, 0], 'stick': {'roll': 10}},
    'p4': {**BIG, 'scene': 'ground', 'cam': [-18, 13, -1.4], 'look': [-.6, 1.9, 1.9], 'lens': 31, 'exp': .1, 'lift': 3.6, 'jet': [4, 0, 0], 'stick': {'hover': 86, 'flap': 45}, 'sunrot': [58, 0, -125]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-8.8, -5.6, -2.9], 'look': [-1.6, .9, -1.35], 'lens': 40, 'exp': .45, 'rockets': 0, 'bombs': 0, 'sunrot': [84, 0, -48]},
    'p6': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-12, 14, -14], 'look': [-.4, .9, -.5], 'lens': 33, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p7': {**BIG, 'scene': 'ground', 'cam': [-5.8, 16, .9], 'look': [-.8, 6.3, -.7], 'lens': 42, 'exp': .1, 'sunrot': [56, 0, -150]}}


NAMES = sys.argv[2:]
if NAMES[:1] == ['small']:
    NAMES = NAMES[1:]
    for q in SHOTS.values(): q.update(samples=8, size=[1000, 560])


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, NAMES or SHOTS): print(*r)
