"""fetch_terrain.py <name> <z> lon0 lat0 lon1 lat1 -> data/<name>/<z>_<x>_<y>.png (AWS terrarium)"""
import math, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
name, z = sys.argv[1], int(sys.argv[2]); lo0, la0, lo1, la1 = map(float, sys.argv[3:7])
def tx(lo): return int((lo + 180) / 360 * 2 ** z)
def ty(la): r = math.radians(la); return int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', name); os.makedirs(d, exist_ok=True)
jobs = [(x, y) for x in range(tx(lo0), tx(lo1) + 1) for y in range(ty(la1), ty(la0) + 1)]
def get(j):
    x, y = j; f = os.path.join(d, f'{z}_{x}_{y}.png')
    if os.path.exists(f): return
    for k in range(4):
        try: urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', f); return
        except Exception as e: err = e
    print('fail', j, err)
list(ThreadPoolExecutor(16).map(get, jobs)); print(name, len(jobs), 'tiles')
