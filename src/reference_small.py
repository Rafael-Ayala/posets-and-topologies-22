#!/usr/bin/env python3
"""Every identity used for the 22-point count, tested on posets with at most
six points, where all the objects can be listed one by one.

  1. Layers.  (k+1) L(n+1,k+1) = (n+1) A_k(n), with the bijection of the paper.
  2. The seven classes around an incomparable pair, and the totals A_2, A_3, A_4
     as weighted sums over the table of class sizes.
  3. The count of five mutually incomparable points of one poset as a sum over
     its points and its incomparable pairs, and the total A_5 from the same table.
  4. The whole assembly one size down: P(7) from tables on four points.

Run it with no arguments.  It needs only the Python standard library.
"""
from collections import Counter
from itertools import combinations
import random

from small_posets import (posets, above_masks, antichains, class_sizes, comparable,
                          ideals, minimal_points)
import wheel_sums as ws

P = [1, 1, 3, 19, 219, 4231, 130023, 6129859]


def check(condition, message):
    if not condition:
        raise SystemExit('FAILED: ' + message)


# ---------------------------------------------------------------- 1. layers

def layer_counts(n):
    """L(n,k): number of posets on n points with exactly k minimal points."""
    c = Counter(len(minimal_points(q)) for q in posets(n))
    return [c[k] for k in range(n + 1)]


def antichain_total(n, k):
    """A_k(n): k-element sets of pairwise incomparable points, over all posets on n points."""
    return sum(antichains(q, k) for q in posets(n))


def reverse_cut(q, lower):
    """Complement and reverse the comparisons across a cut.

    `lower` is a set of points such that no point outside it lies below a point
    of it.  In the result the same set lies above the cut: an outside point u is
    below a point i of the set exactly when i was not below u.  Comparisons on
    either side of the cut are kept."""
    n = len(q)
    new = [0] * n
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            same = (lower >> i & 1) == (lower >> j & 1)
            if same:
                if q[i] >> j & 1:
                    new[i] |= 1 << j
            elif lower >> i & 1 and not lower >> j & 1:
                # j outside, i inside: j below i in the new order unless i was below j
                if not q[j] >> i & 1:
                    new[i] |= 1 << j
    return tuple(new)


def minima_to_antichain(q, x):
    """From a poset and one of its minimal points x to a poset on the other points
    in which the other minimal points are merely pairwise incomparable."""
    n = len(q)
    others = [v for v in range(n) if v != x]
    index = {v: t for t, v in enumerate(others)}
    rest = tuple(sum(1 << index[j] for j in others if q[v] >> j & 1) for v in others)
    above_x = sum(1 << index[v] for v in others if q[v] >> x & 1)
    lower = (1 << (n - 1)) - 1 - above_x          # the points not above x: a down-closed set
    marked = tuple(sorted(index[v] for v in minimal_points(q) if v != x))
    return reverse_cut(rest, lower), marked


def test_layers():
    for n in range(1, 6):
        layers = layer_counts(n + 1)
        for k in range(0, n + 1):
            check((k + 1) * layers[k + 1] == (n + 1) * antichain_total(n, k),
                  'layer identity at n=%d, k=%d' % (n, k))
    # the bijection itself, for every poset on six points and each of its minimal points
    seen = set()
    count = 0
    for q in posets(6):
        for x in minimal_points(q):
            if x != 5:
                continue                           # keep the deleted point fixed
            image, marked = minima_to_antichain(q, x)
            check(image in set_of_posets(5), 'image is not a poset')
            check(all(not comparable(image, i, j) for i, j in combinations(marked, 2)),
                  'marked points are comparable')
            check((image, marked) not in seen, 'two posets with the same image')
            seen.add((image, marked))
            count += 1
    target = sum(antichains(q, k) for q in posets(5) for k in range(6))
    check(count == target == len(seen), 'the map is not onto')
    print('layers: (k+1) L(n+1,k+1) = (n+1) A_k(n) for n+1 <= 6; '
          'bijection checked on %d pairs (poset on six points, minimal point)' % count)


_SETS = {}


def set_of_posets(n):
    if n not in _SETS:
        _SETS[n] = set(posets(n))
    return _SETS[n]


# ------------------------------------------------- 2. the table of class sizes

def wheel_table(n):
    """W(c, z): number of posets on the other n-2 points compatible with fixed
    classes of sizes (c, z0..z5), read off from the list of all posets on n points.
    Returns one row for each family of rotations and reflections of the rim."""
    seen = Counter()
    for q in posets(n):
        for x in range(n):
            for y in range(n):
                if x != y and not comparable(q, x, y):
                    seen[class_sizes(q, x, y)] += 1
    full = {}
    for sizes, count in seen.items():
        ways = ws.labelings(n, sizes[0], sizes[1:])       # pair and class labels
        check(count % ways == 0, 'class sizes %r' % (sizes,))
        full[sizes] = count // ways
    # the count depends on the rim sizes only up to rotation and reflection
    table = {}
    for (c, *z), w in full.items():
        for t in ws.images(z):
            check(full.get((c, *t)) == w, 'rotation of %r' % ((c, *z),))
        table[ws.canonical(c, z)] = w
    check(set(table) == set(ws.all_rows(n - 2)), 'rows missing at n=%d' % n)
    return table


def test_table():
    for n in range(2, 7):
        table = wheel_table(n)
        a2, a3, a4 = ws.totals_234(n, table)
        check((a2, a3, a4) == tuple(antichain_total(n, k) for k in (2, 3, 4)), 'A_2, A_3, A_4 at n=%d' % n)
        print('table on %d free points: %3d rows; A_2, A_3, A_4 = %d, %d, %d' % (n - 2, len(table), a2, a3, a4))
    return table


# ----------------------------------------- 3. five mutually incomparable points

def antichains_by_formula(q, m):
    """Number of m-element antichains of one poset, m <= 5, without listing m-element sets."""
    n = len(q)
    up = above_masks(q)
    count = ws.binom(n, m)
    for x in range(n):
        count += ws.point_weight(n, m, bin(q[x]).count('1'), bin(up[x]).count('1'))
    for x, y in combinations(range(n), 2):
        if not comparable(q, x, y):
            count += ws.pair_weight(n, m, bin(q[x]).count('1'), bin(up[x]).count('1'),
                                    bin(q[y]).count('1'), bin(up[y]).count('1'),
                                    bin(q[x] & q[y]).count('1'), bin(up[x] & up[y]).count('1'))
    return count


def random_poset(n, density, rng):
    """Transitive closure of a random set of comparisons i < j with i before j."""
    below = [0] * n
    for j in range(n):
        for i in range(j):
            if rng.random() < density:
                below[j] |= 1 << i | below[i]
    return tuple(below)


def test_five(table6):
    for n in range(1, 7):
        for q in posets(n):
            for m in range(2, 6):
                check(antichains_by_formula(q, m) == antichains(q, m), 'pointwise count, n=%d m=%d' % (n, m))
    rng = random.Random(22)
    tested = 0
    for n in range(7, 13):
        for _ in range(300):
            q = random_poset(n, rng.choice((0.1, 0.2, 0.35, 0.5)), rng)
            for m in range(2, 6):
                check(antichains_by_formula(q, m) == antichains(q, m), 'pointwise count on a random poset')
            tested += 1
    for n in range(2, 7):
        table = table6 if n == 6 else wheel_table(n)
        for m in range(2, 6):
            check(ws.total(n, m, table, P) == antichain_total(n, m), 'A_%d(%d) from the table' % (m, n))
    print('five incomparable points: formula equals the direct count on every poset with at most six '
          'points and on %d random posets with 7 to 12 points' % tested)
    print('A_5(6) from the table on four free points =', ws.total(6, 5, table6, P))


# ------------------------------------------------ 4. the assembly, one size down

def moment(m, k):
    """G(m,k): sum of d(Q)^k over the posets on m points."""
    return sum(ideals(q) ** k for q in posets(m))


def assemble(N, table):
    """Layers of P(N) from P(N-1), the table for n = N-1 points, and moments on at most N-7 points."""
    totals = {m: ws.total(N - 1, m, table, P) for m in range(2, 6)}
    return ws.layers(N, P, totals, moment)


def test_assembly(table6):
    layers = assemble(7, table6)
    check(sum(layers.values()) == P[7], 'P(7)')
    direct = layer_counts(6)
    small = assemble(6, wheel_table(5))
    check([small[k] for k in range(1, 7)] == direct[1:], 'layers of P(6)')
    check(ws.topologies(P[:7]) == 209527, 'T(6)')
    print('assembly: layers of P(6) equal the direct count; layers of P(7) are',
          [layers[k] for k in range(1, 8)], 'with sum', sum(layers.values()))


if __name__ == '__main__':
    test_layers()
    table6 = test_table()
    test_five(table6)
    test_assembly(table6)
    print('all checks passed')
