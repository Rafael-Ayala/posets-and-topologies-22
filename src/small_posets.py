#!/usr/bin/env python3
"""Labeled partial orders on a few points, enumerated directly.

A poset on the points 0, ..., n-1 is stored as a tuple `below`, where bit j of
below[i] is set when j < i in the order.  The relation is kept transitively
closed.  Everything else in this directory that concerns small cases is
checked against the lists produced here.
"""
from functools import lru_cache
from itertools import combinations


@lru_cache(None)
def posets(n):
    """All partial orders on n labeled points."""
    if n == 0:
        return ((),)
    out = []
    x = n - 1
    for q in posets(n - 1):
        above = [0] * (n - 1)
        for i in range(n - 1):
            for j in range(n - 1):
                if q[i] >> j & 1:
                    above[j] |= 1 << i
        # the points below x form a down-closed set D, those above x an up-closed
        # set U, and every point of D must already lie below every point of U
        downs = [s for s in range(1 << (n - 1))
                 if all(q[i] & ~s == 0 for i in range(n - 1) if s >> i & 1)]
        ups = [s for s in range(1 << (n - 1))
               if all(above[i] & ~s == 0 for i in range(n - 1) if s >> i & 1)]
        for d in downs:
            for u in ups:
                if d & u:
                    continue
                if any(above[i] & u != u for i in range(n - 1) if d >> i & 1):
                    continue
                new = [q[i] | ((d | 1 << x) if u >> i & 1 else 0) for i in range(n - 1)]
                new.append(d)
                out.append(tuple(new))
    return tuple(out)


def above_masks(q):
    n = len(q)
    up = [0] * n
    for i in range(n):
        for j in range(n):
            if q[i] >> j & 1:
                up[j] |= 1 << i
    return up


def comparable(q, i, j):
    return bool((q[i] >> j | q[j] >> i) & 1)


def minimal_points(q):
    return [i for i in range(len(q)) if q[i] == 0]


def is_antichain(q, pts):
    return all(not comparable(q, i, j) for i, j in combinations(pts, 2))


def antichains(q, k):
    """Number of k-element sets of pairwise incomparable points."""
    return sum(1 for pts in combinations(range(len(q)), k) if is_antichain(q, pts))


def ideals(q):
    """Number of down-closed subsets."""
    n = len(q)
    return sum(1 for s in range(1 << n) if all(q[i] & ~s == 0 for i in range(n) if s >> i & 1))


# the seven classes of a point v with respect to an ordered incomparable pair (x, y);
# the center comes first, then the six rim classes in cyclic order
CLASSES = ((0, 0), (-1, -1), (-1, 0), (0, 1), (1, 1), (1, 0), (0, -1))


def sign(q, x, v):
    """+1 if x < v, -1 if v < x, 0 if they are incomparable."""
    if q[v] >> x & 1:
        return 1
    if q[x] >> v & 1:
        return -1
    return 0


def class_sizes(q, x, y):
    """Sizes (c, z0, ..., z5) of the seven classes of the other points."""
    sizes = [0] * 7
    for v in range(len(q)):
        if v != x and v != y:
            sizes[CLASSES.index((sign(q, x, v), sign(q, y, v)))] += 1
    return tuple(sizes)


if __name__ == '__main__':
    for n in range(7):
        print(n, len(posets(n)))
