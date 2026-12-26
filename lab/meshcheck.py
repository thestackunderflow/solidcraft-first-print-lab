"""Reads a binary/ASCII STL or a 3MF and compares it with the design sizes (0.01 mm): python3 -m lab.meshcheck FILE A|B|C|block
Size, volume, closed (every edge shared by exactly two triangles), tray on Z = 0, floor 2 mm, opening up, inside width."""
import json, re, struct, sys, zipfile
from collections import Counter
import xml.etree.ElementTree as ET

SPEC = {'A': (74, 78), 'B': (78, 82), 'C': (104, 108)}   # inside, outside; 17 tall, wall 2, floor 2
TOL = 0.01


def stl(data):
    n = struct.unpack('<I', data[80:84])[0] if len(data) >= 84 else -1
    if len(data) == 84 + 50 * n:
        return [tuple(tuple(struct.unpack_from('<3f', data, 84 + 50 * i + 12 + 12 * k)) for k in range(3)) for i in range(n)]
    v = [tuple(map(float, g)) for g in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)', data.decode('ascii', 'replace'))]
    return [tuple(v[i:i + 3]) for i in range(0, len(v), 3)]


def mf(path):
    z = zipfile.ZipFile(path); out = []
    for name in [n for n in z.namelist() if n.lower().endswith('.model')]:
        root = ET.fromstring(z.read(name)); ns = re.match(r'\{.*\}', root.tag); ns = ns.group(0) if ns else ''
        if root.get('unit', 'millimeter') != 'millimeter': raise ValueError('unit ' + root.get('unit'))
        objs = {}
        for o in root.iter(ns + 'object'):
            v = [tuple(float(p.get(c)) for c in 'xyz') for p in o.iter(ns + 'vertex')]
            objs[o.get('id')] = [tuple(v[int(t.get(k))] for k in ('v1', 'v2', 'v3')) for t in o.iter(ns + 'triangle')]
        for i in root.iter(ns + 'item'):
            m = [float(x) for x in i.get('transform', '1 0 0 0 1 0 0 0 1 0 0 0').split()]
            out += [tuple(tuple(sum(p[r] * m[3 * r + c] for r in range(3)) + m[9 + c] for c in range(3)) for p in t)
                    for t in objs[i.get('objectid')]]
    return out


def check(path, name):
    t = mf(path) if str(path).lower().endswith('.3mf') else stl(open(path, 'rb').read())
    t = [tuple(tuple(round(c, 4) + 0.0 for c in p) for p in f) for f in t]
    lo = [min(p[a] for f in t for p in f) for a in range(3)]; hi = [max(p[a] for f in t for p in f) for a in range(3)]
    size = [round(hi[a] - lo[a], 3) for a in range(3)]
    vol = sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
              for a, b, c in t) / 6
    edges = Counter((f[i], f[(i + 1) % 3]) for f in t for i in range(3))
    closed = bool(t) and all(n == 1 and edges[(b, a)] == 1 for (a, b), n in edges.items())
    r = {'file': str(path), 'as': name, 'size': size, 'volume': round(vol, 2), 'closed': closed, 'z': [lo[2], hi[2]]}
    near = lambda a, b: abs(a - b) <= TOL
    if name == 'block':
        r['ok'] = closed and all(map(near, size, (76, 76, 10))) and abs(vol - 57760) < 6
        return r
    ins, out = SPEC[name]
    # inner corners: vertices that are not on the outside in x or y
    inner = [p for f in t for p in f if lo[0] + TOL < p[0] < hi[0] - TOL and lo[1] + TOL < p[1] < hi[1] - TOL
             and p[2] > lo[2] + TOL]   # points inside the bottom face are not the floor
    if inner:
        r['inside'] = [round(max(p[a] for p in inner) - min(p[a] for p in inner), 3) for a in (0, 1)]
        r['floor'] = round(min(p[2] for p in inner) - lo[2], 3); r['opening_up'] = near(max(p[2] for p in inner), hi[2])
    r['ok'] = bool(inner) and closed and near(lo[2], 0) and all(map(near, size, (out, out, 17))) and r['opening_up'] \
        and all(near(x, ins) for x in r['inside']) and near(r['floor'], 2) and abs(vol - (out ** 2 * 17 - ins ** 2 * 15)) < 3
    return r


if __name__ == '__main__':
    r = check(sys.argv[1], sys.argv[2]); print(json.dumps(r)); sys.exit(0 if r['ok'] else 1)
