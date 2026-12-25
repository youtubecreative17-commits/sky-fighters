"""The five pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 p2 p3 p4 w20 w44 w68)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
TOP = {'samples': 16, 'size': [800, 800], 'scene': 'sky', 'gear': 0, 'cam': [0, .8, 90], 'look': [0, .801, 0], 'ortho': 37, 'exp': 0, 'sunrot': [25, 20, 0]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-24, 30, 8], 'look': [-1, 2.5, -.5], 'lens': 33, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'sweep': 68, 'cam': [-19, -28, 12], 'look': [-1, -4, -.8], 'lens': 35, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'sweep': 44, 'flame': 1, 'cam': [-32, 19, 14], 'look': [0, 0, 0], 'lens': 32, 'exp': .1, 'jet': [4, 0, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-22, 24, -27], 'look': [0, 1.2, 0], 'lens': 35, 'exp': .1, 'sunrot': [120, -30, -150]},
    **{f'w{a}': {**TOP, 'sweep': a} for a in (20, 44, 68)}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
