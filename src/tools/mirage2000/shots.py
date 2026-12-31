"""The six pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 ... p6)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-15.0, 18.5, 5.0], 'look': [-.2, 1.5, .3], 'lens': 33, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-14.5, -18.5, 7.0], 'look': [-1.6, -2.0, -.3], 'lens': 30, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-21, 14, 8], 'look': [0, .2, .2], 'lens': 33, 'exp': .1, 'jet': [6, -24, 0], 'stick': {'roll': 9, 'pitch': 5, 'yaw': 5}},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-15, 14, -17], 'look': [0, .3, .2], 'lens': 35, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-6.6, 12.2, 3.0], 'look': [-.5, 4.4, .75], 'lens': 40, 'exp': .1},
    'p6': {**BIG, 'scene': 'sky', 'gear': 0, 'cull': 1, 'near': .01, 'cam': [0, 4.35, 1.40], 'look': [0, 6.0, .45], 'lens': 20, 'exp': 1.0}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
