#!/usr/bin/env python3
"""Poset counts from moments of the ideal count, without the table of class sizes.

    python3 scripts/erne_stege.py

G(m,k) is the sum of d(Q)^k over the posets Q on m labeled points, where d(Q) is
the number of down-closed subsets of Q.  It is also the number of posets on m+k
points in which k given points are minimal.  Removing the posets in which further
points are minimal gives the number L(n,k) of posets on n points with exactly k
minimal points,

    L(n,1) = n P(n-1),     L(n,2) = C(n,2) P(n-1),
    L(n,k) = C(n,k) G(n-k,k) - sum over j > k of C(j,k) L(n,j)     (k >= 3),

and P(n) is the sum of the layers.  For m <= 15 the moments come from the
histograms of d(Q).  The larger ones are read from data/moments.csv.  The script
rebuilds P(4), ..., P(21) in this way and lists the moments that the same route
would need for P(22).
"""
import csv
import os
import re
import sys
from math import comb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_inputs():
    counts = [int(line.split()[1]) for line in open(os.path.join(ROOT, 'data', 'poset_counts.txt'))
              if not line.startswith('#')]
    hist = {0: [(1, 1)]}
    m = None
    for line in open(os.path.join(ROOT, 'data', 'd_histograms.txt')):
        a = re.fullmatch(r'd-histogram for n=(\d+):\s*', line)
        b = re.fullmatch(r'\s*d=(\d+): (\d+)\s*', line)
        if a:
            m = int(a.group(1))
            hist[m] = []
        elif b:
            hist[m].append((int(b.group(1)), int(b.group(2))))
    extra = {}
    with open(os.path.join(ROOT, 'data', 'moments.csv')) as f:
        for row in csv.DictReader(f):
            for name, value in row.items():
                if name != 'm' and value:
                    extra[int(row['m']), int(name.rsplit('_', 1)[1])] = int(value)
    return counts, hist, extra


def moment(m, k, hist, extra):
    if m in hist:
        return sum(v * d ** k for d, v in hist[m])
    return extra.get((m, k))


def count_from_moments(n, previous, hist, extra):
    """P(n) and its layers, or the list of moments that are missing."""
    missing = [(n - k, k) for k in range(3, n + 1) if moment(n - k, k, hist, extra) is None]
    if missing:
        return None, missing
    layers = {}
    for k in range(n, 2, -1):
        layers[k] = comb(n, k) * moment(n - k, k, hist, extra) - sum(comb(j, k) * layers[j] for j in range(k + 1, n + 1))
        if layers[k] <= 0 or layers[k] % comb(n, k):
            raise SystemExit('layer %d of P(%d) is not a positive multiple of C(%d,%d)' % (k, n, n, k))
    layers[1] = n * previous
    layers[2] = comb(n, 2) * previous
    return sum(layers.values()), layers


def main():
    counts, hist, extra = read_inputs()
    for (m, k), value in sorted(extra.items()):
        if m in hist and moment(m, k, hist, {}) != value:
            raise SystemExit('G(%d,%d) in data/moments.csv differs from the histogram' % (m, k))
    ok = True
    for n in range(4, 22):
        p, detail = count_from_moments(n, counts[n - 1], hist, extra)
        used = [(n - k, k) for k in range(3, n + 1) if n - k > 15]
        good = p == counts[n]
        ok &= good
        if used or not good:
            print('P(%d) = %d from %s: %s' % (n, p, ', '.join('G(%d,%d)' % t for t in used),
                                              'agrees' if good else 'DIFFERS'))
    print('P(4), ..., P(18) follow from the histograms alone')
    p, missing = count_from_moments(22, counts[21], hist, extra)
    if p is None:
        print('P(22) by this route needs ' + ', '.join('G(%d,%d)' % t for t in missing))
    else:
        print('P(22) =', p)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
