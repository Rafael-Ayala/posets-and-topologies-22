#!/usr/bin/env python3
"""Sums over the table of class sizes.

Fix an ordered pair (x, y) of incomparable points in a poset on n points.  Every
other point v falls into one of seven classes according to how it compares with
x and with y.  The center holds the points incomparable with both.  The six rim
classes are, in cyclic order,

    z0  below both          z3  above both
    z1  below x only        z4  above x only
    z2  above y only        z5  below y only

A table row gives W(c, z0, ..., z5), the number of partial orders on the other
n-2 points that are compatible with a fixed assignment of the points to classes
of these sizes.  The value does not change when the six rim sizes are rotated or
reflected, so the table stores one row for each such family.

The functions below turn a complete table into the totals A_m(n), the number of
ways to choose a poset on n labeled points together with m of its points that
are pairwise incomparable, for m = 2, ..., 5.  From these come the numbers of
posets on n+1 points with exactly 3, ..., 6 minimal points.
"""
from fractions import Fraction
from math import comb, factorial, prod


def binom(a, b):
    return comb(a, b) if 0 <= b <= a else 0


def images(z):
    """The rotations and reflections of the six rim sizes, without repetition."""
    z = tuple(z)
    return sorted({v[i:] + v[:i] for v in (z, z[::-1]) for i in range(6)})


def canonical(c, z):
    return (c, *images(z)[0])


def compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, parts - 1):
            yield (first, *rest)


def all_rows(free):
    """Canonical forms of all ways to split `free` points into the seven classes."""
    return sorted({canonical(c, z) for c, *z in compositions(free, 7)})


def labelings(n, c, z):
    """Ways to choose the ordered pair and to distribute the other labels over the classes."""
    return factorial(n) // (factorial(c) * prod(factorial(s) for s in z))


def exact(numerator, denominator):
    quotient, remainder = divmod(numerator, denominator)
    if remainder:
        raise ValueError('%d is not divisible by %d' % (numerator, denominator))
    return quotient


# ------------------------------------------------ pairs, triples and quadruples

def totals_234(n, table):
    """A_2, A_3 and A_4 with the weights 1, c and 2 C(a,2) - ac - 2ag + C(c,2).

    Here a = z0 points lie below both x and y, g = z3 lie above both, and c lie
    in the center.  The third weight must be evaluated on every rotation and
    reflection of a row, since it singles out one pair of opposite rim classes."""
    s2 = s3 = s4 = mass = 0
    for (c, *z), w in table.items():
        ways = labelings(n, c, z)
        for t in images(z):
            a, g = t[0], t[3]
            mass += ways
            s2 += ways * w
            s3 += ways * w * c
            s4 += ways * w * (a * (a - 1) - a * c - 2 * a * g + binom(c, 2))
    if mass != n * (n - 1) * 7 ** (n - 2):
        raise ValueError('the table does not cover every assignment of the points to classes')
    return exact(s2, 2), exact(s3, 6), exact(s4, 12)


# -------------------------------------------------- up to five incomparable points

def shore(n, m, r, u, strict):
    """Signed number of completions of r chosen points to a two-level pattern.

    The r points are all the lower points of the pattern (or all the upper ones).
    The other side has b points, chosen among the u candidates that are comparable
    in the right direction, and m - r - b further points fill up the m-set.
    With strict=True the other side must be strictly larger."""
    return sum((-1) ** b * binom(n - r - b, m - r - b) * binom(u, b)
               for b in range(r + strict, m - r + 1))


def point_weight(n, m, p, q):
    """H(p, q): the terms that depend on one point with p points below and q above."""
    return (shore(n, m, 1, q, False) + shore(n, m, 1, p, True)
            - p * shore(n, m, 2, q, False) - q * shore(n, m, 2, p, True))


def pair_weight(n, m, px, qx, py, qy, both_below, both_above):
    """J: the terms that depend on one unordered pair of incomparable points."""
    return (shore(n, m, 2, qx + qy - both_above, False) - shore(n, m, 2, qx, False) - shore(n, m, 2, qy, False)
            + shore(n, m, 2, px + py - both_below, True) - shore(n, m, 2, px, True) - shore(n, m, 2, py, True))


def total(n, m, table, counts):
    """A_m(n) for 2 <= m <= 5 from the table and the poset counts P(0), ..., P(n)."""
    if not 2 <= m <= 5:
        raise ValueError('the expansion is implemented for two to five points')
    result = Fraction(binom(n, m) * counts[n])
    # a point comparable with all others splits the poset into a part below and a part above
    for p in range(n):
        result += n * binom(n - 1, p) * counts[p] * counts[n - 1 - p] * point_weight(n, m, p, n - 1 - p)
    for (c, *z), w in table.items():
        ways = labelings(n, c, z)
        for t in images(z):
            px, qx = t[0] + t[1], t[3] + t[4]
            py, qy = t[0] + t[5], t[2] + t[3]
            partners = n - 1 - px - qx           # points incomparable with x, among them y
            result += ways * w * (Fraction(point_weight(n, m, px, qx), partners)
                                  + Fraction(pair_weight(n, m, px, qx, py, qy, t[0], t[3]), 2))
    if result.denominator != 1:
        raise ValueError('A_%d(%d) is not an integer' % (m, n))
    return int(result)


# ------------------------------------------------------------------ the layers

def layers(N, counts, totals, moment):
    """Numbers of posets on N points with exactly k minimal points, k = 1, ..., N.

    counts[j] = P(j) for j < N.  totals[m] = A_m(N-1) for m = 2, ..., 5.
    moment(m, k) = sum of d(Q)^k over the posets Q on m points, needed for m <= N-7."""
    n = N - 1
    result = {1: N * counts[n], 2: binom(N, 2) * counts[n]}
    for k in range(3, min(N, 6) + 1):
        result[k] = exact(N * totals[k - 1], k)
    for k in range(N, 6, -1):
        value = binom(N, k) * moment(N - k, k) - sum(binom(j, k) * result[j] for j in range(k + 1, N + 1))
        if value <= 0 or value % binom(N, k):
            raise ValueError('layer %d is not a positive multiple of C(%d,%d)' % (k, N, k))
        result[k] = value
    return result


def stirling_row(n):
    """S(n, 0), ..., S(n, n): partitions of n labels into k nonempty blocks."""
    row = [1]
    for i in range(1, n + 1):
        row = [0] + [row[k - 1] + k * (row[k] if k < i else 0) for k in range(1, i + 1)]
    return row


def topologies(counts):
    """T(n) for n = len(counts) - 1, from P(0), ..., P(n)."""
    n = len(counts) - 1
    return sum(s * p for s, p in zip(stirling_row(n), counts))
