#!/usr/bin/env python3
"""G(m,k), the sum of d(Q)^k over the posets Q on m labeled points, with the row program.

    python3 scripts/moment.py --solver build/row -m 8 -k 3

G(m,k) is the number of posets on m+k points in which k given points are
minimal.  The problem has a class of m points carrying an arbitrary order and k
further points, each of which may lie below any points of the class and is
comparable with nothing else.

To divide the work, the first t of the k points are treated first.  For each
point of the class, decide which of these t points lie below it.  This sorts the
class into 2^t parts.  A point of the part S can lie below a point of the part S'
only if S is contained in S'.  Each choice of part sizes is one problem for the
row program, weighted by the number of ways to distribute the labels.

In the input of the row program the points are numbered so that every
comparison that is optional in one direction only goes from a lower to a higher
number: first the k - t remaining points, then the parts by increasing size of S.
"""
import argparse
import subprocess
import sys
import threading
from math import factorial


def compositions(total, parts):
    if parts == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for rest in compositions(total - first, parts - 1):
            yield (first,) + rest


def instance(m, k, t, sizes):
    """Text of one problem.  sizes[S] is the size of the part S, a bit mask of the t points."""
    order = sorted(range(1 << t), key=lambda s: (bin(s).count('1'), s))
    remaining = k - t
    start = {}
    at = remaining
    for s in order:
        start[s] = at
        at += sizes[s]
    n = at
    mask = {s: ((1 << sizes[s]) - 1) << start[s] for s in order}
    whole = 0
    for s in order:
        whole |= mask[s]
    rows = [whole] * remaining
    for s in order:
        above = 0
        for s2 in order:
            if s2 != s and (s & s2) == s:
                above |= mask[s2]
        for i in range(sizes[s]):
            rows.append((mask[s] ^ (1 << (start[s] + i))) | above)
    return '%d\n%s\n' % (n, ' '.join(str(x) for x in rows))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--solver', required=True)
    ap.add_argument('-m', type=int, required=True)
    ap.add_argument('-k', type=int, required=True)
    ap.add_argument('-t', type=int, default=2, help='points treated first (default 2)')
    ap.add_argument('--procs', type=int, default=1)
    a = ap.parse_args()
    m, k, t = a.m, a.k, min(a.t, a.k)
    tasks = []
    for sizes in compositions(m, 1 << t):
        ways = factorial(m)
        for s in sizes:
            ways //= factorial(s)
        tasks.append((sizes, ways))
    tasks.sort(key=lambda x: -x[1])
    total = [0]
    done = [0]
    lock = threading.Lock()

    def work(j):
        p = subprocess.Popen([a.solver, '--residual'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             universal_newlines=True, bufsize=1)
        for sizes, ways in tasks[j::a.procs]:
            p.stdin.write(instance(m, k, t, sizes))
            p.stdin.flush()
            value = int(p.stdout.readline().split()[0])
            with lock:
                total[0] += ways * value
                done[0] += 1
        p.stdin.close()
        p.wait()

    threads = [threading.Thread(target=work, args=(j,)) for j in range(min(a.procs, len(tasks)))]
    for x in threads:
        x.start()
    for x in threads:
        x.join()
    if done[0] != len(tasks):
        raise SystemExit('some problems were not evaluated')
    print('G(%d,%d) = %d   (%d problems)' % (m, k, total[0], len(tasks)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
