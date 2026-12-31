"""The pictures for the owner. python3 shots.py <out dir> [small] [name ...]   (names: p1 ... p8, cockpit c1 c2)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-19, 25, 6.5], 'look': [-.8, .4, .6], 'lens': 32, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'sweep': 67, 'cam': [-17, -24, 10], 'look': [-.4, -1.8, .7], 'lens': 33, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'sweep': 67, 'flame': 1, 'cam': [-22, 15, 17], 'look': [0, -.4, .6], 'lens': 31, 'exp': .1, 'jet': [4, 0, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'sweep': 45, 'cam': [-17, 18, -21], 'look': [0, .4, 0], 'lens': 31, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-8.6, 13.5, 5.4], 'look': [-.6, 5.4, .8], 'lens': 36, 'exp': .1},
    'p6': {'samples': 24, 'size': [900, 1000], 'scene': 'sky', 'gear': 0, 'sweep': 25, 'cam': [0, .2, 60], 'look': [0, 0, 0], 'ortho': 32, 'exp': .1},
    'p7': {'samples': 24, 'size': [900, 1000], 'scene': 'sky', 'gear': 0, 'sweep': 67, 'cam': [0, .2, 60], 'look': [0, 0, 0], 'ortho': 32, 'exp': .1},
    'p8': {**BIG, 'scene': 'ground', 'cam': [-10, 7, -1.4], 'look': [-2.6, -1.2, -1.1], 'lens': 40, 'exp': .3},
    # the front pilot's own view of the screens
    'c1': {'samples': 16, 'size': [900, 700], 'scene': 'sky', 'cam': [0, 8.02, 1.62], 'look': [0, 9.1, .85], 'lens': 20, 'exp': 1.2},
    'c2': {'samples': 16, 'size': [900, 700], 'scene': 'sky', 'cam': [0, 5.46, 1.72], 'look': [0, 6.6, .95], 'lens': 20, 'exp': 1.2}}
SMALL = 'small' in sys.argv


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps({**SHOTS[n], **({'samples': 8, 'size': [q * 7 // 10 for q in SHOTS[n]['size']]} if SMALL else {})})], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(3) as pool:
    for r in pool.map(shot, [a for a in sys.argv[2:] if a != 'small'] or SHOTS): print(*r)
