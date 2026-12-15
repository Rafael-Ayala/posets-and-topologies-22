#!/usr/bin/env python3
"""Evaluate one hard row with several processes that share a store.

    P22_SHM=/dev/shm/store python3 scripts/branch_row.py --solver build/row_shared \
        --row "6 0 0 0 1 8 4" --procs 8

The row program first deletes one point and decides which of its optional
comparisons are selected.  Process j takes the decisions number j, j + procs,
j + 2 procs, ... and the row is the sum of all parts.  Without a shared store the
processes would each solve most of the same smaller problems again.
"""
import argparse
import subprocess
import sys
import threading


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--solver', required=True)
    ap.add_argument('--row', required=True, help='seven class sizes, the center first')
    ap.add_argument('--procs', type=int, default=2)
    a = ap.parse_args()
    sizes = a.row.split()
    if len(sizes) != 7:
        ap.error('a row has seven sizes')
    name = '0 ' + ' '.join(sizes)
    first = subprocess.run([a.solver], input=name + ' 0 0\n', stdout=subprocess.PIPE, universal_newlines=True)
    total = int(first.stdout.split()[0])
    parts = {}
    lock = threading.Lock()

    def work(j):
        p = subprocess.Popen([a.solver], stdin=subprocess.PIPE, stdout=subprocess.PIPE, universal_newlines=True, bufsize=1)
        for lo in range(j, total, a.procs):
            p.stdin.write('%s %d %d\n' % (name, lo, lo + 1))
            p.stdin.flush()
            r = p.stdout.readline().split()
            if len(r) != 12 or int(r[8]) != lo or int(r[10]) != total:
                raise SystemExit('unexpected reply: %r' % (r,))
            with lock:
                parts[lo] = int(r[11])
        p.stdin.close()
        p.wait()

    threads = [threading.Thread(target=work, args=(j,)) for j in range(min(a.procs, total))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    if sorted(parts) != list(range(total)):
        raise SystemExit('some parts are missing')
    print(' '.join(sizes), sum(parts.values()), '(%d parts)' % total)
    return 0


if __name__ == '__main__':
    sys.exit(main())
