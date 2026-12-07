"""Exercise 9. Enumerasi bitangen Gambar 13 dengan bilangan rasional.

Jalankan berkas ini langsung dengan Python 3.10 atau lebih baru.
"""

from fractions import Fraction as Q
from itertools import combinations, pairwise

def add(a, b):
    return tuple((x + y for x, y in zip(a, b)))

def sub(a, b):
    return tuple((x - y for x, y in zip(a, b)))

def mul(t, v):
    return tuple((t * x for x in v))

def det(a, b):
    return a[0] * b[1] - a[1] * b[0]

def inside(t, l):
    return t >= 0 and (l is None or t <= l)

def edge(a, b):
    if a == b:
        return (a, (1, 0), 0)
    return (a, sub(b, a), 1)
finite = [((1, 3), (0, 2)), ((0, 2), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (2, 0)), ((2, 0), (3, 1)), ((3, 1), (3, 2)), ((3, 2), (2, 3)), ((2, 3), (1, 3)), ((3, 2), (4, 2)), ((4, 2), (4, 1)), ((4, 1), (3, 1)), ((2, 3), (2, 4)), ((2, 4), (1, 4)), ((1, 4), (1, 3)), ((1, 4), (0, 5)), ((0, 5), (0, 6)), ((4, 1), (5, 0)), ((5, 0), (6, 0))]
directions = [(-1, 0), (0, -1), (1, 1)]
origins = [[(0, 6), (0, 5), (0, 2), (0, 1)], [(1, 0), (2, 0), (5, 0), (6, 0)], [(0, 6), (2, 4), (4, 2), (6, 0)]]
C = [edge(a, b) for a, b in finite] + [(a, d, None) for group, d in zip(origins, directions) for a in group]

def intersect(first, second):
    a, d, l = first
    b, e, m = second
    divisor = det(d, e)
    delta = sub(b, a)
    if divisor:
        t, u = (Q(det(delta, e), divisor), Q(det(delta, d), divisor))
        if inside(t, l) and inside(u, m):
            return (add(a, mul(t, d)), (1, 0), 0)
        return
    if det(delta, d):
        return
    j = 0 if d[0] else 1
    t = Q(delta[j], d[j])
    q = Q(e[j], d[j])
    if q > 0:
        low = max(0, t)
        up = t + q * m if m is not None else None
    else:
        up = t
        low = max(0, t + q * m) if m is not None else 0
    if l is not None:
        up = l if up is None else min(l, up)
    if up is not None and up < low:
        return
    return (add(a, mul(low, d)), d, None if up is None else up - low)

def classification(vertex, translation=(2, 5)):
    line = [(vertex, dir, None) for dir in directions]
    base = []
    stable = []
    for s in C:
        for t in line:
            v = intersect(s, t)
            if v is not None:
                base.append(v)
            a, d, l = s
            b, e, _ = t
            divisor = det(d, e)
            if not divisor:
                continue
            diff = sub(b, a)
            z = Q(det(diff, e), divisor)
            w = Q(det(diff, d), divisor)
            zp = Q(det(translation, e), divisor)
            wp = Q(det(translation, d), divisor)
            if (z, zp) > (0, 0) and (l is None or (z, zp) < (l, 0)) and ((w, wp) > (0, 0)):
                stable.append((add(a, mul(z, d)), abs(divisor)))
    assert sum((m for _, m in stable)) == 4, (vertex, stable)
    buckets = [{i} for i in range(len(base))]
    for i, j in combinations(range(len(base)), 2):
        if intersect(base[i], base[j]) is not None:
            union = buckets[i] | buckets[j]
            for k in union:
                buckets[k] = union
    groups = {frozenset(b) for b in buckets}
    counts = []
    for group in groups:
        counts.append(sum((m for p, m in stable if any((intersect((p, (1, 0), 0), base[i]) is not None for i in group)))))
    assert sum(counts) == 4
    return tuple(sorted((c for c in counts if c), reverse=True))
vertices = {a for e in finite for a in e}
xs = sorted({a for a, b in vertices})
ys = sorted({b for a, b in vertices})
ds = sorted({b - a for a, b in vertices})
all_lines = {(0, c): sorted(set(ys) | {c + k for k in ds}) for c in xs}
all_lines.update({(1, c): sorted(set(xs) | {c - k for k in ds}) for c in ys})
all_lines.update({(2, c): sorted(set(xs) | {k - c for k in ys}) for c in ds})

def coord(kind, c, t):
    return (c, t) if kind == 0 else (t, c) if kind == 1 else (t, t + c)
selected = set()
selected_points = set()
for (kind, c), cuts in all_lines.items():
    for a, b in pairwise([None, *cuts, None]):
        sample = b - 1 if a is None else a + 1 if b is None else Q(a + b, 2)
        pt = coord(kind, c, sample)
        result = classification(pt)
        assert result == classification(pt, (-7, 3))
        if result in [(4,), (2, 2)]:
            print('open', kind, c, a, b, result)
            selected.add((kind, c, a, b))
    for t in cuts:
        pt = coord(kind, c, t)
        result = classification(pt)
        assert result == classification(pt, (-7, 3))
        if result in [(4,), (2, 2)]:
            selected_points.add((pt, result))
print('Critical coordinates', xs, ys, ds)
print('Vertices', sorted(selected_points))
print('Illustrated vertex', classification((0, 3)))
assert len(selected) == 16 and len(selected_points) == 17
