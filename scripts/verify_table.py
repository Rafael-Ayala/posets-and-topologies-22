#!/usr/bin/env python3
"""Rebuild P(22) and T(22) from the complete table of class sizes.

    python3 scripts/verify_table.py data/W22.tsv

The script reads the 15,497 rows of the table, checks that they cover every way
of distributing nineteen points over the seven classes, and forms the four totals
A_2(21), ..., A_5(21).  The first three are computed twice, with the weights of
the 21-point computation and with the expansion over two-level patterns that
also gives the fourth.  The totals give the numbers of posets on 22 points with
three to six minimal points.  The other layers come from P(21) and from the
ideal-count histograms on at most fifteen points.  Summing the 22 layers gives
P(22), and the Stirling transform gives T(22).

Only the Python standard library is used.  The run takes about a minute.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'src'))
import wheel_sums as ws  # noqa: E402

N = 22                    # points of the posets being counted
n = N - 1                 # points of the posets carrying the incomparable sets
FREE = n - 2              # points outside the incomparable pair


def read_counts(path):
    counts = {}
    for line in open(path):
        if line.startswith('#') or not line.strip():
            continue
        k, v = line.split()
        counts[int(k)] = int(v)
    if sorted(counts) != list(range(n + 1)):
        raise SystemExit('expected P(0), ..., P(%d) in %s' % (n, path))
    return [counts[k] for k in range(n + 1)]


def read_histograms(path):
    """hist[m] = list of (d, number of labeled posets on m points with d ideals)."""
    hist = {0: [(1, 1)]}
    m = None
    for line in open(path):
        a = re.fullmatch(r'd-histogram for n=(\d+):\s*', line)
        b = re.fullmatch(r'\s*d=(\d+): (\d+)\s*', line)
        if a:
            m = int(a.group(1))
            hist[m] = []
        elif b and m is not None:
            hist[m].append((int(b.group(1)), int(b.group(2))))
    return hist


def read_table(path):
    table = {}
    origin = {}
    for line in open(path):
        if line.startswith('#') or not line.strip():
            continue
        p = line.split()
        sizes = tuple(int(x) for x in p[:7])
        value = int(p[7])
        if sum(sizes) != FREE or min(sizes) < 0 or value <= 0:
            raise SystemExit('bad row: ' + line)
        if sizes != ws.canonical(sizes[0], sizes[1:]):
            raise SystemExit('row is not in canonical form: ' + line)
        if sizes in table:
            raise SystemExit('repeated row: ' + line)
        table[sizes] = value
        if len(p) >= 11:
            origin[sizes] = (int(p[8]), p[9], int(p[10]))
    return table, origin


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    counts = read_counts(os.path.join(ROOT, 'data', 'poset_counts.txt'))
    hist = read_histograms(os.path.join(ROOT, 'data', 'd_histograms.txt'))
    for m in range(16):
        if sum(v for _, v in hist[m]) != counts[m]:
            raise SystemExit('histogram for %d points does not add up to P(%d)' % (m, m))
    table, origin = read_table(sys.argv[1])
    wanted = ws.all_rows(FREE)
    if sorted(table) != wanted:
        raise SystemExit('the table must contain each of the %d rows once' % len(wanted))
    print('rows: %d, covering all %d assignments of %d points to seven classes'
          % (len(table), 7 ** FREE, FREE))
    if origin:
        classes = {}
        for sizes, (cls, how, direct) in origin.items():
            if classes.setdefault(cls, (table[sizes], how, direct)) != (table[sizes], how, direct):
                raise SystemExit('rows of class %d disagree' % cls)
        solved = sum(1 for v in classes.values() if v[1] == 'solved')
        direct = sum(1 for v in classes.values() if v[2] > 0)
        print('distinct values to compute: %d; solved in the main run: %d; '
              'with at least one direct evaluation: %d' % (len(classes), solved, direct))

    a2, a3, a4 = ws.totals_234(n, table)
    totals = {m: ws.total(n, m, table, counts) for m in (2, 3, 4, 5)}
    if (totals[2], totals[3], totals[4]) != (a2, a3, a4):
        raise SystemExit('the two ways of computing A_2, A_3, A_4 disagree')
    for m in (2, 3, 4, 5):
        print('A_%d(%d) = %d' % (m, n, totals[m]))
    print('A_2, A_3, A_4: both sets of weights agree')

    def moment(m, k):
        return sum(v * d ** k for d, v in hist[m])

    layers = ws.layers(N, counts, totals, moment)
    for k in range(1, N + 1):
        print('L(%d,%d) = %d' % (N, k, layers[k]))
    p = sum(layers.values())
    t = ws.topologies(counts + [p])
    print('P(%d) = %d' % (N, p))
    print('T(%d) = %d' % (N, t))

    expected = json.load(open(os.path.join(ROOT, 'data', 'expected_values.json')))
    checks = [('P(22)', p), ('T(22)', t)] + [('A_%d(21)' % m, totals[m]) for m in (2, 3, 4, 5)]
    ok = True
    for name, value in checks:
        if str(value) != expected[name]:
            ok = False
            print('DIFFERENT from data/expected_values.json:', name)
    for modulus, residue in expected['residues of P(22)'].items():
        good = p % int(modulus) == int(residue)
        ok &= good
        print('P(22) mod %s = %s: %s' % (modulus, residue, 'yes' if good else 'NO'))
    print('all values agree with data/expected_values.json' if ok else 'MISMATCH')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
