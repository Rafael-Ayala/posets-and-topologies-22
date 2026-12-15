#!/usr/bin/env python3
"""Evaluate rows of the table of classes with the row program.

    python3 scripts/solve_rows.py --solver build/row --center 12 --check data/W22.tsv
    python3 scripts/solve_rows.py --solver build/row --rows my_rows.txt --out mine.tsv

A row is given by its seven class sizes, the center first.  All rows of one call
go through a single process of the row program, which keeps its store of solved
problems from one row to the next.  Rows with the same center therefore help
each other, and it pays to pass them together.  With build/row_shared and the
environment variable P22_SHM set to a file name, several calls running at the
same time share one store.

With --check, every value is compared with the table.  Otherwise the rows are
written as "c z0 z1 z2 z3 z4 z5 value".  Rows already present in the output
file are skipped, so an interrupted call can be repeated.
"""
import argparse
import os
import subprocess
import sys


def read_table(path):
    table = {}
    for line in open(path):
        if line.startswith('#') or not line.strip():
            continue
        p = line.split()
        table[tuple(int(x) for x in p[:7])] = int(p[7])
    return table


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--solver', required=True, help='build/row or build/row_shared')
    ap.add_argument('--rows', help='file with one row per line (seven sizes)')
    ap.add_argument('--center', type=int, help='take the rows with this center size from the table')
    ap.add_argument('--table', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'W22.tsv'))
    ap.add_argument('--check', help='table to compare with')
    ap.add_argument('--out', help='output file')
    ap.add_argument('--limit', type=int, help='stop after this many rows')
    a = ap.parse_args()
    if a.rows:
        rows = [tuple(int(x) for x in line.split()[:7]) for line in open(a.rows) if line.strip() and not line.startswith('#')]
    elif a.center is not None:
        rows = sorted(k for k in read_table(a.table) if k[0] == a.center)
    else:
        ap.error('give --rows or --center')
    known = read_table(a.check) if a.check else None
    done = read_table(a.out) if a.out and os.path.exists(a.out) else {}
    out = open(a.out, 'a') if a.out else None
    proc = subprocess.Popen([a.solver], stdin=subprocess.PIPE, stdout=subprocess.PIPE, universal_newlines=True, bufsize=1)

    def ask(text):
        proc.stdin.write(text + '\n')
        proc.stdin.flush()
        return proc.stdout.readline().split()

    bad = count = 0
    for sizes in rows:
        if sizes in done:
            continue
        if a.limit is not None and count >= a.limit:
            break
        name = ' '.join(str(x) for x in sizes)
        total = int(ask('0 %s 0 0' % name)[0])            # decisions at the first deleted point
        reply = ask('0 %s 0 %d' % (name, total))
        if len(reply) != 12 or tuple(int(x) for x in reply[1:8]) != sizes or int(reply[10]) != total:
            raise SystemExit('unexpected reply for row %s: %r' % (name, reply))
        value = int(reply[11])
        count += 1
        if known is not None:
            if known.get(sizes) != value:
                bad += 1
                print('DIFFERENT', name, value, known.get(sizes))
        if out:
            out.write('%s %d\n' % (name, value))
            out.flush()
        elif known is None:
            print(name, value)
    proc.stdin.close()
    proc.wait()
    if known is not None:
        print('%d rows evaluated, %d different from the table' % (count, bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
