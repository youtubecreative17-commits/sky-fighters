"""The five pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 p2 p3 p4 p5)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-24, 29, 8], 'look': [-.8, 1.2, -.2], 'lens': 34, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-20, -28, 12], 'look': [-.5, -2.5, -.3], 'lens': 35, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-31, 20, 13], 'look': [0, 1.6, .4], 'lens': 32, 'exp': .1, 'jet': [4, 0, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-22, 23, -26], 'look': [0, 0, 0], 'lens': 35, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-9.5, 17, 5.2], 'look': [-.6, 7.2, .9], 'lens': 38, 'exp': .1}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
