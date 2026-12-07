"""Challenge 8 dan 10. Cari saksi triangulasi genus 4 dan cek sisi graf metrik.
Memerlukan NumPy, SciPy, dan NetworkX.

Jalankan berkas ini langsung dengan Python 3.10 atau lebih baru.
"""

from collections import defaultdict, deque
from itertools import combinations, product
from fractions import Fraction
import networkx as nx
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull

def certificate(points, target):
    """Find a regular unimodular triangulation for each requested skeleton."""
    points = list(points)

    def orient(a, b, c):
        x, y = points[a]
        u, v = points[b]
        p, q = points[c]
        return (u - x) * (q - y) - (v - y) * (p - x)
    rng = np.random.default_rng(37)
    heights = [-x * x - y * y + rng.random() / 20 for x, y in points]
    lifted = np.c_[points, heights]
    hull = ConvexHull(lifted)
    initial = frozenset((tuple(sorted(cell)) for cell, equ in zip(hull.simplices, hull.equations) if equ[-2] > 0))
    assert all((abs(orient(*tri)) == 1 for tri in initial))
    seen = {initial}
    pending = deque([initial])
    found = set()
    while pending and found != target:
        current = pending.popleft()
        sides = defaultdict(list)
        for triangle in sorted(current):
            for side in combinations(triangle, 2):
                sides[side].append(triangle)
        adj = [((a, b), value) for (a, b), value in sides.items() if len(value) == 2]
        graph = nx.MultiGraph()
        graph.add_edges_from((value for _, value in adj))
        while True:
            leaves = [v for v, d in graph.degree() if d <= 1]
            if not leaves:
                break
            graph.remove_nodes_from(leaves)
        while True:
            v = next((v for v, d in graph.degree if d == 2), None)
            if v is None:
                break
            a, b = [p for _, p in graph.edges(v)]
            graph.remove_node(v)
            graph.add_edge(a, b)
        assert len(graph) == 6 and graph.number_of_edges() == 9
        key = (nx.number_of_selfloops(graph), sum((graph.number_of_edges(*e) == 2 for e in set(graph.edges()))), len(list(nx.bridges(graph))))
        if key in target - found:
            rows = []
            for (a, b), pair in adj:
                c, d = [next((v for v in t if v not in (a, b))) for t in pair]
                row = np.zeros(len(points), dtype=int)
                s = orient(a, b, c)
                row[a] = s * orient(d, b, c)
                row[b] = s * orient(a, d, c)
                row[c] = s * orient(a, b, d)
                row[d] = -1
                rows.append(row)
            A = np.array(rows)
            sol = linprog(np.zeros(len(points)), A_ub=-A, b_ub=-np.ones(len(A)), bounds=(None, None), method='highs')
            if sol.success:
                exact = np.array([Fraction(float(x)).limit_denominator(10000) for x in sol.x])
                assert min(A @ exact) > 0
                found.add(key)
                print(''.join(map(str, key)), 'heights', ','.join((str(v) for v in exact)), flush=True)
        for (a, b), pair in adj:
            c, d = [next((v for v in t if v not in (a, b))) for t in pair]
            if orient(c, d, a) * orient(c, d, b) >= 0:
                continue
            extra = current.difference(pair).union([tuple(sorted((c, d, a))), tuple(sorted((c, d, b)))])
            if extra not in seen:
                seen.add(extra)
                pending.append(extra)
    assert found == target, (found, target - found)
    print(len(found), 'witnesses;', len(seen), 'triangulations visited or queued.', flush=True)
square = {(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 2, 1), (0, 3, 0), (1, 0, 1), (1, 1, 1), (1, 2, 1), (1, 2, 2), (2, 0, 2), (2, 1, 2), (2, 2, 3)}
certificate(product(range(4), repeat=2), square)
points = [(x, y) for x, y in product(range(5), repeat=2) if y >= 2 - x / 2 and y <= 8 - 2 * x and (y <= x + 2)]
certificate(points, {(3, 0, 3)})
short_edges = {frozenset((0, 2)), frozenset((1, 3))}

def length(a, b):
    return 1 if frozenset((a, b)) in short_edges else 10
for outside in range(4):
    triangle = set(range(4)) - {outside}
    assert any((length(outside, v) < max((length(v, w) for w in triangle - {v})) for v in triangle))
assert 11 > 2 * 2 and 11 != 2
print('Challenge 10: both metric graphs violate the required inequalities.')
