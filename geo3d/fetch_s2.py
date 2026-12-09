"""fetch_s2.py <name> <z> lon0 lat0 lon1 lat1 -> assets/s2/<name>/<z>_<x>_<y>.jpg (EOX Sentinel-2 cloudless 2016, CC BY 4.0)"""
import math, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
name, z = sys.argv[1], int(sys.argv[2]); lo0, la0, lo1, la1 = map(float, sys.argv[3:7])
def tx(lo): return int((lo + 180) / 360 * 2 ** z)
def ty(la): r = math.radians(la); return int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z)
d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 's2', name); os.makedirs(d, exist_ok=True)
jobs = [(x, y) for x in range(tx(lo0), tx(lo1) + 1) for y in range(ty(la1), ty(la0) + 1)]
def get(j):
    x, y = j; f = os.path.join(d, f'{z}_{x}_{y}.jpg')
    if os.path.exists(f): return
    for k in range(4):
        try: urllib.request.urlretrieve(f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg', f); return
        except Exception as e: err = e
    print('fail', j, err)
list(ThreadPoolExecutor(8).map(get, jobs)); print(name, len(jobs), 'tiles')
