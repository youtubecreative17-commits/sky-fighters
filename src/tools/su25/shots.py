"""The six pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 ... p6)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-16.5, 20.5, 5.6], 'look': [-.6, 1.7, -.3], 'lens': 34, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-13.5, -19.5, 7.5], 'look': [-.4, -2, -.3], 'lens': 37, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'flame': 1, 'cam': [-23, 17, 3.2], 'look': [0, 1.6, -.6], 'lens': 32, 'exp': .1, 'jet': [6, -24, 0]},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-15, 17, -17], 'look': [0, .4, 0], 'lens': 35, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-6.6, 11.8, 3.8], 'look': [-.35, 4.9, .25], 'lens': 40, 'exp': .1},
    'p6': {**BIG, 'scene': 'ground', 'cam': [-5.2, -17.5, 2.6], 'look': [-.3, -9.4, -.1], 'lens': 40, 'exp': .1}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
