"""The pictures for the owner. python3 shots.py <out dir> [share of the full size, 1 = final] [name ...]   (names: p1..p5 top side)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
BIG = {'samples': 24, 'size': [1800, 1000], 'exp': .1}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-20, 26, 6.5], 'look': [-.6, 1.6, 0], 'lens': 37},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-16, -25, 10], 'look': [-.4, -2.6, -.2], 'lens': 38},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-29, 17, 3], 'look': [0, 0, .3], 'lens': 35, 'jet': [5, -24, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-19, 21, -24], 'look': [0, 1.4, 0], 'lens': 37, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-9.5, 15.5, 5.2], 'look': [-.4, 7.2, .9], 'lens': 48},
    'top': {**BIG, 'exp': 0, 'size': [1000, 1200], 'scene': 'sky', 'gear': 0, 'cam': [0, -.6, 90], 'look': [0, -.599, 0], 'ortho': 32, 'sunrot': [25, 20, 0]},
    'side': {**BIG, 'size': [1800, 660], 'scene': 'sky', 'cam': [-90, -.3, 1], 'look': [0, -.3, 1], 'ortho': 32, 'sunrot': [60, 0, -90]}}


def shot(n):
    o = dict(SHOTS[n]); o['size'] = [round(a * Q) for a in o['size']]
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(o)], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[3:] or SHOTS): print(*r)
