"""The pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 ... p8)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-19, 23, 5.6], 'look': [-.6, .9, .1], 'lens': 34, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-17, -24, 8.5], 'look': [-.5, -1.4, .4], 'lens': 34, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-22, 15, 16.5], 'look': [0, -1.4, .2], 'lens': 32, 'exp': .1, 'jet': [4, 0, 0], 'stick': {'pitch': 8}},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-17, 17, -21], 'look': [0, .2, 0], 'lens': 33, 'exp': .15, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-7.5, 14.2, 4.3], 'look': [-.4, 6.3, .9], 'lens': 36, 'exp': .1},
    'p6': {**BIG, 'scene': 'ground', 'cam': [6.8, 19.5, -1.3], 'look': [.3, 4.5, -.3], 'lens': 40, 'exp': .3},
    'p7': {**BIG, 'scene': 'ground', 'cam': [-7, -20.5, 3.2], 'look': [0, -10, .5], 'lens': 42, 'exp': .15},
    'p8': {**BIG, 'scene': 'sky', 'cam': [0, 6.5, 1.95], 'look': [0, 7.8, .85], 'lens': 21, 'exp': 1.1, 'sunrot': [25, 0, 0]}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
