"""Exercise 13 dan Challenge 4/8. Poligon maksimal, pencacahan graf dan strip.
Memerlukan NetworkX.

Jalankan berkas ini langsung dengan Python 3.10 atau lebih baru.
"""

from fractions import Fraction as Q
from itertools import combinations, permutations, product
from collections import defaultdict
from math import gcd, comb
import networkx as nx

def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def hull(points):

    def half(points):
        h = []
        for p in points:
            while len(h) >= 2 and orient(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    pts = sorted(set(points))
    return half(pts) + half(reversed(pts))

def sides(poly):
    return list(zip(poly, poly[1:] + poly[:1]))

def lattice(poly, strict=False):
    xmin, ymin = map(min, zip(*poly))
    xmax, ymax = map(max, zip(*poly))
    return {p for p in product(range(xmin, xmax + 1), range(ymin, ymax + 1)) if all((orient(a, b, p) > 0 if strict else orient(a, b, p) >= 0 for a, b in sides(poly)))}

def push(poly):
    halfplanes = []
    for (x, y), (u, v) in sides(poly):
        d = gcd(u - x, v - y)
        a, b = ((v - y) // d, (x - u) // d)
        halfplanes.append((a, b, a * x + b * y + 1))
    candidates = []
    for (a, b, c), (d, e, f) in combinations(halfplanes, 2):
        det = a * e - b * d
        if not det:
            continue
        v = (Q(c * e - b * f, det), Q(a * f - c * d, det))
        if all((a * v[0] + b * v[1] <= c for a, b, c in halfplanes)):
            candidates.append(v)
    if any((value.denominator != 1 for p in candidates for value in p)):
        return
    return hull([tuple(map(int, p)) for p in candidates])

def canonical(poly):
    pts = lattice(poly)
    images = []
    for a, b, c in permutations(pts, 3):
        det = orient(a, b, c)
        if abs(det) == 1:
            images.append(tuple(sorted(((orient(a, p, c) // det, orient(a, b, p) // det) for p in poly))))
    assert images
    return min(images)
bases = [(0, 0), (1, 0), (0, 1)]
for count in [4, 5]:
    cap = 2 * count - 5
    pool = [(x, y) for x, y in product(range(-cap, cap + 1), repeat=2) if abs(x + y - 1) <= cap and (x, y) not in bases]
    classes = {}
    admitted = {}
    for extra in combinations(pool, count - 3):
        poly = hull(bases + list(extra))
        pts = lattice(poly)
        if len(pts) != count:
            continue
        key = canonical(poly)
        if key in classes:
            continue
        classes[key] = poly
        Qp = push(poly)
        if Qp and lattice(Qp, strict=True) == pts:
            admitted[key] = Qp
    assert (len(classes), len(admitted)) == {4: (3, 3), 5: (6, 4)}[count]
    print('Interior lattice total', count, 'classes', len(classes), 'maximal', len(admitted))
    for key, poly in classes.items():
        print(poly, '=>', admitted.get(key))
Q4 = [[(0, 0), (3, 0), (3, 3), (0, 3)], [(0, 0), (6, 0), (0, 3)], [(0, 2), (4, 0), (2, 4)]]
Q5 = [[(0, 0), (4, 2), (0, 4)], [(2, 0), (5, 0), (0, 5), (0, 2)], [(2, 0), (4, 2), (2, 4), (0, 2)], [(0, 0), (2, 0), (4, 4), (0, 2)]]
for count, items in [(4, Q4), (5, Q5)]:
    for P in items:
        I = hull(lattice(P, strict=True))
        assert len(lattice(I)) == count and hull(P) == push(I)
    assert len({canonical(hull(lattice(P, strict=True))) for P in items}) == len(items)
for k in range(6):
    assert lattice(hull([(0, 0), (5 + k, 0), (5 - k, 2), (0, 2)]), True) == {(i, 1) for i in range(1, 5)}

def labeled_cubic(n):

    def recurse(i, remaining, edges):
        if i == n:
            yield edges
            return
        for loops in range(remaining[i] // 2 + 1):
            need = remaining[i] - 2 * loops
            for mult in product(*(range(min(need, remaining[j]) + 1) for j in range(i + 1, n))):
                if sum(mult) != need:
                    continue
                residual = [0] * (i + 1) + [remaining[j] - x for j, x in enumerate(mult, i + 1)]
                added = [(i, i)] * loops + [(i, j) for j, x in enumerate(mult, i + 1) for _ in range(x)]
                yield from recurse(i + 1, residual, edges + added)
    yield from recurse(0, [3] * n, [])
classes = defaultdict(list)
for edges in labeled_cubic(6):
    graph = nx.MultiGraph(edges)
    if not nx.is_connected(graph):
        continue
    key = (nx.number_of_selfloops(graph), sum((graph.number_of_edges(u, v) == 2 for u, v in set((tuple(sorted(e)) for e in graph.edges())))), len(list(nx.bridges(graph))))
    if not any((nx.is_isomorphic(graph, g) for g in classes[key])):
        classes[key].append(graph)
assert sum(map(len, classes.values())) == 17
for key, graphs in sorted(classes.items()):
    for G in graphs:
        sprawling = False
        for v in list(G):
            cut = G.copy()
            cut.remove_node(v)
            sprawling |= nx.number_connected_components(cut) == 3
        print(''.join(map(str, key)), 'bipartite' if nx.is_bipartite(G) else '', 'sprawling' if sprawling else '', list(G.edges()))
for n in range(1, 6):
    procedures = list(combinations(range(2 * n), n))
    assert len(procedures) == comb(2 * n, n)
print('Strip triangulations:', [comb(2 * n, n) for n in range(1, 6)])
