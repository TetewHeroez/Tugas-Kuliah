"""Exercise 15/19 dan Challenge 11/12. Enumerasi sel dual dan kerangka.
Memerlukan NumPy, SciPy, SymPy, dan NetworkX.

Jalankan berkas ini langsung dengan Python 3.10 atau lebih baru.
"""

from fractions import Fraction
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from math import gcd
from pathlib import Path
import os
import networkx as nx
import numpy as np
import sympy as sp
from scipy.spatial import ConvexHull
F = {(2, 0, 0): -3, (1, 1, 0): -4, (1, 0, 1): 0, (0, 2, 0): -7, (0, 1, 1): -2, (0, 0, 2): -1, (1, 0, 0): 0, (0, 1, 0): 0, (0, 0, 1): -2, (0, 0, 0): -7}
G = {(3, 0, 0): -23, (2, 1, 0): -15, (2, 0, 1): -7, (1, 2, 0): -15, (1, 1, 1): 0, (1, 0, 2): -3, (0, 3, 0): -25, (0, 2, 1): -6, (0, 1, 2): -10, (0, 0, 3): -20, (2, 0, 0): -2, (1, 1, 0): -6, (1, 0, 1): -1, (0, 2, 0): -14, (0, 1, 1): 0, (0, 0, 2): -9, (1, 0, 0): -11, (0, 1, 0): -4, (0, 0, 1): -9, (0, 0, 0): -21}

def upper_simplexes(heights):
    pts = list(heights)
    d = len(pts[0])
    lifted = np.array([p + (heights[p],) for p in pts])
    hull = ConvexHull(lifted)
    facets = []
    for idx, normal in zip(hull.simplices, hull.equations):
        if normal[-2] <= 1e-09:
            continue
        simplex = tuple((pts[i] for i in idx))
        equations = sp.Matrix([list(p) + [1] for p in simplex])
        assert equations.det() != 0
        plane = equations.inv() * sp.Matrix([heights[p] for p in simplex])
        assert {v for v in pts if (sp.Matrix(1, d + 1, [*v, 1]) * plane)[0] == heights[v]} == set(simplex)
        assert all(((sp.Matrix(1, d + 1, [*v, 1]) * plane)[0] >= heights[v] for v in pts))
        facets.append((tuple(sorted(simplex)), tuple(plane)))
    return sorted(facets)

def faces(facets, size):
    return Counter((tuple(sorted(edge)) for simplex, _ in facets for edge in combinations(simplex, size)))

def surface(heights, name):
    facets = upper_simplexes(heights)
    volumes = Counter((abs(sp.Matrix([list(p) + [1] for p in s]).det()) for s, _ in facets))
    triangles = faces(facets, 3)
    edges = faces(facets, 2)
    boundary = {e for t, n in triangles.items() if n == 1 for e in combinations(t, 2)}
    counts = (len(facets), sum((n == 2 for n in triangles.values())), sum((n == 1 for n in triangles.values())), len(set(edges) - boundary), len(boundary))
    expected = {'F': (8, 8, 16, 1, 24), 'G': (27, 36, 36, 10, 54)}
    assert counts == expected[name] and volumes == {1: counts[0]}
    print(name, 'volumes', volumes, 'cells', counts)

def cayley(F, G, name):
    heights = {p + (0,): h for p, h in F.items()} | {p + (1,): h for p, h in G.items()}
    facets = upper_simplexes(heights)
    types = Counter((sum((p[-1] for p in simplex)) for simplex, _ in facets))
    print(name, 'type counts', types, 'det', Counter((abs(sp.Matrix([list(p) + [1] for p in s]).det()) for s, _ in facets)))
    id_facets = [(simplex, plane) for simplex, plane in facets if sum((p[-1] for p in simplex)) in (2, 3)]
    coords = [tuple((-v for v in plane[:3])) for _, plane in id_facets]
    neighbors = defaultdict(list)
    for i, (simplex, _) in enumerate(id_facets):
        for face in combinations(simplex, 4):
            if sum((p[-1] for p in face)) == 2:
                neighbors[face].append(i)
    assert all((len(ids) in (1, 2) for ids in neighbors.values()))
    graph = nx.MultiGraph()
    graph.add_nodes_from(range(len(coords)))
    rays = []
    for face, ids in neighbors.items():
        if len(ids) == 2:
            graph.add_edge(*ids)
        else:
            vectors = []
            for color in (0, 1):
                a, b = [p[:3] for p in face if p[-1] == color]
                vectors.append(np.array(b, dtype=int) - a)
            normal = np.cross(*vectors)
            normal = normal // gcd(*map(int, map(abs, normal)))
            ref = {c: next((p for p in face if p[-1] == c)) for c in (0, 1)}
            dot = lambda p: int(np.array(p[:3], dtype=int) @ normal)
            if any((dot(p) > dot(ref[0]) for p in heights if p[-1] == 0)) or any((dot(p) > dot(ref[1]) for p in heights if p[-1] == 1)):
                normal = -normal
            assert all((dot(p) <= dot(ref[p[-1]]) for p in heights))
            rays.append((coords[ids[0]], tuple(map(int, normal))))
    print(name, 'curve V E R', len(coords), graph.number_of_edges(), len(rays))
    if len(coords) == 2:
        print('vertices', coords, 'rays', sorted(rays))
    while True:
        leaves = [v for v, d in graph.degree() if d < 2]
        if not leaves:
            break
        graph.remove_nodes_from(leaves)
    while True:
        v = next((v for v, d in graph.degree() if d == 2), None)
        if v is None:
            break
        n = list(graph.edges(v))
        a, b = [j for _, j in n]
        graph.remove_node(v)
        graph.add_edge(a, b)
    print(name, 'skeleton', list(graph.edges()))
    print('K33', nx.is_isomorphic(graph, nx.complete_bipartite_graph(3, 3)))
    if len(graph):
        print('Skeleton nodes', {i: coords[i] for i in graph})
surface(F, 'F')
surface(G, 'G')
cayley(F, G, 'F/G')
line1 = {(0, 0, 0): 1, (1, 0, 0): -1, (0, 1, 0): -1, (0, 0, 1): 0}
line2 = {(0, 0, 0): -1, (1, 0, 0): -2, (0, 1, 0): 1, (0, 0, 1): 1}
cayley(line1, line2, 'Exercise 15')
conic = {(2, 0): -3, (1, 1): 0, (1, 0): 0, (0, 1): 0, (0, 0): -1}
cells = upper_simplexes(conic)
vertices = [tuple((-value for value in plane[:2])) for _, plane in cells]
assert set(vertices) == {(-1, -1), (0, 0), (3, 0)}
face_duals = defaultdict(list)
for i, (cell, _) in enumerate(cells):
    assert abs(sp.Matrix([list(v) + [1] for v in cell]).det()) == 1
    for edge in combinations(cell, 2):
        face_duals[edge].append(vertices[i])
finite = set()
rays = set()
for (a, b), choices in face_duals.items():
    if len(choices) == 2:
        finite.add(tuple(sorted(choices)))
    else:
        nx_, ny_ = (b[1] - a[1], a[0] - b[0])
        scale = gcd(abs(nx_), abs(ny_))
        dx, dy = (nx_ // scale, ny_ // scale)
        if any(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy > 0 for p in conic)):
            dx, dy = (-dx, -dy)
        assert all(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy <= 0 for p in conic))
        rays.add((choices[0], (dx, dy)))
assert finite == {((-1, -1), (0, 0)), ((0, 0), (3, 0))}
assert rays == {((-1, -1), (-1, 0)), ((-1, -1), (0, -1)), ((0, 0), (0, 1)), ((3, 0), (0, -1)), ((3, 0), (1, 1))}
print('Exercise 19:', sorted(vertices), sorted(finite), sorted(rays))
