"""Challenge 9. Saksi tiga kasus metrik untuk persegi panjang 3 x 2.
Memerlukan NumPy dan SciPy.

Jalankan berkas ini langsung dengan Python 3.10 atau lebih baru.
"""

from collections import defaultdict, Counter, deque
from itertools import combinations, permutations, product
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
points = list(product(range(4), range(3)))

def point(x, y):
    return points.index((x, y))

def tri(a, b, c):
    return tuple(sorted((a, b, c)))

def orient(a, b, c):
    x, y = points[a]
    u, v = points[b]
    p, q = points[c]
    return (u - x) * (q - y) - (v - y) * (p - x)

def adjacent(triangles):
    sides = defaultdict(list)
    for t in triangles:
        for e in combinations(t, 2):
            sides[e].append(t)
    return sides

def search_flips():
    init = frozenset((t for x, y in product(range(3), range(2)) for t in (tri(point(x, y), point(x + 1, y), point(x, y + 1)), tri(point(x + 1, y), point(x, y + 1), point(x + 1, y + 1)))))
    seen = {init}
    pending = deque([init])
    while pending:
        current = pending.popleft()
        yield current
        for (a, b), pair in adjacent(current).items():
            if len(pair) != 2:
                continue
            c, d = [next((v for v in t if v not in (a, b))) for t in pair]
            if orient(c, d, a) * orient(c, d, b) >= 0:
                continue
            assert abs(orient(c, d, a)) == abs(orient(c, d, b)) == 1
            extra = current.difference(pair).union([tri(c, d, a), tri(c, d, b)])
            if extra not in seen:
                seen.add(extra)
                pending.append(extra)

def rows_and_lengths(delta):
    triangles = sorted(delta)
    graph = defaultdict(list)
    rows = []
    for (a, b), pair in adjacent(triangles).items():
        if len(pair) != 2:
            continue
        c, d = [next((v for v in t if v not in (a, b))) for t in pair]
        row = np.zeros(len(points), dtype=int)
        s = orient(a, b, c)
        row[a] = orient(d, b, c) * s
        row[b] = orient(a, d, c) * s
        row[c] = orient(a, b, d) * s
        row[d] = -1
        rows.append(row)
        idx = len(rows) - 1
        t, u = map(triangles.index, pair)
        graph[t].append(idx)
        graph[u].append(idx)
    A = np.array(rows)
    ends = {idx: [v for v, e in graph.items() if idx in e] for idx in range(len(A))}
    while True:
        leaf = next((v for v, e in graph.items() if len(e) == 1), None)
        if leaf is None:
            break
        idx = graph.pop(leaf)[0]
        other = next((v for v in ends[idx] if v != leaf))
        graph[other].remove(idx)
        del ends[idx]
    rows = A.tolist()
    while True:
        v = next((v for v, e in graph.items() if len(e) == 2), None)
        if v is None:
            break
        i, j = graph.pop(v)
        neighbors = [next((t for t in ends[k] if t != v)) for k in (i, j)]
        idx = len(rows)
        rows.append((np.array(rows[i]) + rows[j]).tolist())
        ends[idx] = neighbors
        for k, other in zip((i, j), neighbors):
            graph[other].remove(k)
            graph[other].append(idx)
            del ends[k]
    ids = list(ends)
    loops = [i for i in ids if ends[i][0] == ends[i][1]]
    bridge = [i for i in ids if i not in loops]
    assert len(ids) == 3 and len(graph) == 2
    return (A, np.array([rows[i] for i in (loops + bridge if loops else ids)]), bool(loops))
full = []
for triangles in search_flips():
    full.append((sorted(triangles), *rows_and_lengths(triangles)))
print('Triangulations', len(full), 'loops', sum((dumb for _, _, _, dumb in full)), flush=True)

def find_witness(name, targets, strict):
    count = len(targets)
    n = len(points)
    for triangles, A, L, dumb in full:
        if (name == 'dumbbell') != dumb:
            continue
        block = np.kron(np.eye(count, dtype=int), A)
        tight = np.hstack([A if i in strict else np.zeros_like(A) for i in range(count)])
        for perm in permutations(range(3)) if not dumb else [(0, 1, 2)]:
            M = np.kron(np.eye(count, dtype=int), L[list(perm)])
            inequalities = np.c_[-np.vstack([block, tight]), np.r_[np.zeros(len(block)), np.ones(len(tight))]]
            ans = linprog(np.r_[np.zeros(count * n), -1], A_ub=inequalities, b_ub=np.zeros(len(inequalities)), A_eq=np.c_[M, np.zeros(len(M))], b_eq=np.array(targets).flatten(), bounds=[(None, None)] * (count * n) + [(0, 1)], method='highs')
            if not ans.success or ans.x[-1] <= 1e-08:
                continue
            H = [[Fraction(float(x)).limit_denominator(1200) for x in vec] for vec in ans.x[:-1].reshape(count, n)]
            assert all((min(A @ h) >= 0 for h in H))
            assert min(sum((A @ H[i] for i in strict))) > 0
            assert [list(L[list(perm)] @ h) for h in H] == list(map(list, targets))
            print(name, 'triangles', triangles, 'order', perm, 'heights', [[str(v) for v in h] for h in H], flush=True)
            return
    raise AssertionError(f'No witness found for {name}.')
find_witness('theta A', [(1, 1, 1), (1, 1, 0), (1, 0, 0)], (0, 1))
find_witness('theta B', [(1, 1, 1), (1, 0, 0)], (0, 1))
find_witness('dumbbell', [(1, 0, 0), (0, 1, 0), (0, 0, 1)], (0, 1, 2))
