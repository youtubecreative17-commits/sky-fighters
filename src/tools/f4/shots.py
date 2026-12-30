"""The six pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 ... p6)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-21, 27, 6.5], 'look': [-.8, .8, .5], 'lens': 32, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-19, -28, 10], 'look': [-.6, -1.6, .6], 'lens': 33, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-25, 17, 19], 'look': [0, .3, .4], 'lens': 30, 'exp': .1, 'jet': [4, 0, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-19, 20, -24], 'look': [0, .6, 0], 'lens': 31, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-9.5, 16.5, 5.6], 'look': [-.9, 7.0, 1.5], 'lens': 36, 'exp': .1},
    'p6': {**BIG, 'scene': 'ground', 'cam': [-13, 10, -1.2], 'look': [-3.0, -.8, -.9], 'lens': 40, 'exp': .3}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
