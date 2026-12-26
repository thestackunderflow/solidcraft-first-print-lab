"""The checker must pass good trays and fail bad ones (upside down, off Z = 0, wrong wall, open mesh)."""
import math, struct, sys, zipfile
import pytest
from lab import meshcheck as m


def quads(q):
    return [t for a, b, c, d in q for t in ((a, b, c), (a, c, d))]


def box(x0, y0, z0, x1, y1, z1, inward=False):
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    t = quads([[p[i] for i in r] for r in f])
    return [(a, c, b) for a, b, c in t] if inward else t


def tray(ins, wall=2, h=17, floor=2, z=0.0):
    o = ins / 2 + wall; i = ins / 2; top = z + h
    t = [x for x in box(-o, -o, z, o, o, top) if not all(p[2] == top for p in x)]
    t += [x for x in box(-i, -i, z + floor, i, i, top, True) if not all(p[2] == top for p in x)]
    O = [(-o, -o, top), (o, -o, top), (o, o, top), (-o, o, top)]; I = [(-i, -i, top), (i, -i, top), (i, i, top), (-i, i, top)]
    t += quads([(O[k], O[(k + 1) % 4], I[(k + 1) % 4], I[k]) for k in range(4)])
    return t


def write(path, tris):
    with open(path, 'wb') as f:
        f.write(b'\0' * 80 + struct.pack('<I', len(tris)))
        for t in tris: f.write(struct.pack('<12fH', 0, 0, 0, *[c for p in t for c in p], 0))
    return str(path)


@pytest.mark.parametrize('name,ins,vol', [('A', 74, 21288), ('B', 78, 23048), ('C', 104, 36048)])
def test_good(tmp_path, name, ins, vol):
    r = m.check(write(tmp_path / 't.stl', tray(ins)), name)
    assert r['ok'], r
    assert math.isclose(r['volume'], vol, abs_tol=1)


def test_block(tmp_path):
    assert m.check(write(tmp_path / 'b.stl', box(-38, -38, 17, 38, 38, 27)), 'block')['ok']


@pytest.mark.parametrize('bad', ['down', 'lifted', 'wrong', 'open', 'thick'])
def test_bad(tmp_path, bad):
    t = {'down': [tuple((x, -y, 17 - z) for x, y, z in f) for f in tray(74)], 'lifted': tray(74, z=1.0), 'wrong': tray(78),
         'open': tray(74)[:-1], 'thick': tray(74, floor=3)}[bad]
    assert not m.check(write(tmp_path / 't.stl', t), 'A')['ok']


def test_3mf(tmp_path):
    v, tr = [], []
    for f in tray(74):
        tr.append('<triangle v1="%d" v2="%d" v3="%d"/>' % (len(v), len(v) + 1, len(v) + 2)); v += f
    x = ('<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="1">'
         '<mesh><vertices>' + ''.join('<vertex x="%s" y="%s" z="%s"/>' % p for p in v) + '</vertices><triangles>' + ''.join(tr)
         + '</triangles></mesh></object></resources><build><item objectid="1"/></build></model>')
    p = tmp_path / 't.3mf'
    with zipfile.ZipFile(p, 'w') as z: z.writestr('3D/3dmodel.model', x)
    assert m.check(str(p), 'A')['ok']


def fan(t):   # the bottom face as SolidCraft writes it: with a point in the middle
    t = [f for f in t if not all(p[2] == 0 for p in f)]; o = 39
    c = [(o, -o, 0), (-o, -o, 0), (-o, o, 0), (o, o, 0)]
    return t + [((0, 0, 0), c[k], c[(k + 1) % 4]) for k in range(4)]


def test_point_inside_bottom_face(tmp_path):
    r = m.check(write(tmp_path / 't.stl', fan(tray(74))), 'A')
    assert r['ok'], r
