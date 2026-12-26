"""The pictures for the owner. python3 shots.py <out dir> [draft] [name ...]   (draft = small and quick)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000], 'exp': .1}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-24, 30, 8], 'look': [-1, 3, .3], 'lens': 33},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-20, -30, 12], 'look': [-.5, -4, .4], 'lens': 35},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-35, 17, 17], 'look': [0, -.2, .5], 'lens': 31, 'jet': [4, 0, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-23, 25, -27], 'look': [0, 0, 0], 'lens': 33, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-9.5, 20.5, 5.2], 'look': [0, 10, 2.0], 'lens': 40},
}


def shot(n):
    o = SHOTS[n] | ({'size': [1100, 611], 'samples': 10} if 'draft' in sys.argv else {})
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(o)], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, [q for q in sys.argv[2:] if q != 'draft'] or SHOTS): print(*r)
