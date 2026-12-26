"""The six pictures for the owner. python3 shots.py <out dir> [name ...]   (names: p1 ... p6)"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
BIG = {'samples': 24, 'size': [1800, 1000]}
SHOTS = {
    'p1': {**BIG, 'scene': 'ground', 'cam': [-18.5, 22, 6], 'look': [-.5, .9, -.4], 'lens': 36, 'exp': .1},
    'p2': {**BIG, 'scene': 'ground', 'cam': [-16, -21, 7.5], 'look': [-.4, -1.2, -.3], 'lens': 37, 'exp': .1},
    'p3': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-23, 19, 4], 'look': [0, .6, -.6], 'lens': 33, 'exp': .1, 'jet': [6, -26, 0], 'stick': {'roll': 10}},
    'p4': {**BIG, 'scene': 'sky', 'gear': 0, 'cam': [-15, 17, -17], 'look': [0, .4, 0], 'lens': 35, 'exp': .1, 'sunrot': [120, -30, -150]},
    'p5': {**BIG, 'scene': 'ground', 'cam': [-6.5, 18.5, -.2], 'look': [-.5, 9, -1.2], 'lens': 40, 'exp': .1, 'sunrot': [62, 0, -150]},
    'p6': {**BIG, 'scene': 'ground', 'cam': [-10.5, 7.5, .4], 'look': [-3.6, 1.2, -1.3], 'lens': 32, 'exp': .1, 'sunrot': [58, 0, -120]}}


def shot(n):
    r = subprocess.run([sys.executable, HERE + '/render.py', OUT, f'{OUT}/{n}.png', json.dumps(SHOTS[n])], capture_output=True, text=True)
    return n, r.returncode, r.stderr[-400:] if r.returncode else ''


with ThreadPoolExecutor(2) as pool:
    for r in pool.map(shot, sys.argv[2:] or SHOTS): print(*r)
