#!/usr/bin/env python3
"""The small examples of the paper, recomputed from lists of posets.

Run it with no arguments.  It needs only the Python standard library.
"""
from itertools import combinations
from math import comb

from small_posets import posets, antichains, class_sizes, comparable, minimal_points
import wheel_sums as ws
from reference_small import (antichains_by_formula, layer_counts, antichain_total,
                             minima_to_antichain, wheel_table)


def poset_from_pairs(n, pairs):
    """Transitive closure of the comparisons i < j given as pairs (i, j)."""
    below = [0] * n
    for i, j in pairs:
        below[j] |= 1 << i
    changed = True
    while changed:
        changed = False
        for j in range(n):
            new = below[j]
            for i in range(n):
                if below[j] >> i & 1:
                    new |= below[i]
            if new != below[j]:
                below[j] = new
                changed = True
    return tuple(below)


def main():
    print('Posets on three points by number of minimal points:', layer_counts(3)[1:])
    print('Posets on four points by number of minimal points: ', layer_counts(4)[1:])
    print('A_1(3), A_2(3), A_3(3) =', [antichain_total(3, k) for k in (1, 2, 3)],
          ' so L(4,3) = 4 * %d / 3 = %d' % (antichain_total(3, 2), 4 * antichain_total(3, 2) // 3))

    # the correspondence between minimal points and incomparable points
    names = 'abcdx'
    a, b, c, d, x = range(5)
    r = poset_from_pairs(5, [(a, c), (x, c), (b, d)])
    image, marked = minima_to_antichain(r, x)
    print('Example of the correspondence: minimal points of R:', [names[i] for i in minimal_points(r)])
    print('   comparisons after removing x and reversing the cut:',
          [names[i] + '<' + names[j] for j in range(4) for i in range(4) if image[j] >> i & 1],
          ' marked:', [names[i] for i in marked])

    # the table on two free points and the totals on four points
    table = wheel_table(4)
    print('Table on two free points (center; rim sizes) -> count:')
    for key in sorted(table):
        print('   (%d; %s) -> %d   labelings %d, images %d' %
              (key[0], ' '.join(map(str, key[1:])), table[key], ws.labelings(4, key[0], key[1:]), len(ws.images(key[1:]))))
    print('   A_2(4), A_3(4), A_4(4) =', ws.totals_234(4, table), ' direct:', [antichain_total(4, k) for k in (2, 3, 4)])

    # expansion over two-level patterns on two posets with seven points
    one = poset_from_pairs(7, [(0, 1)])
    chain = poset_from_pairs(7, [(0, 1), (1, 2)])
    for name, q in (('one comparison and five further points', one), ('a chain of three and four further points', chain)):
        print('Five incomparable points in %s: direct %d, by the expansion %d'
              % (name, antichains(q, 5), antichains_by_formula(q, 5)))
    print('   21 - C(5,3) =', 21 - comb(5, 3), '   21 - 3 C(5,3) + 2 C(4,2) =', 21 - 3 * comb(5, 3) + 2 * comb(4, 2))
    for p, q in ((0, 1), (1, 0), (0, 2), (1, 1), (2, 0), (0, 0)):
        print('   H(%d,%d) at n=7, m=5: %d' % (p, q, ws.point_weight(7, 5, p, q)))

    # the totals through six points
    for n in range(2, 7):
        t = wheel_table(n)
        print('n=%d: A_2..A_5 from the table: %s' % (n, [ws.total(n, m, t, [1, 1, 3, 19, 219, 4231, 130023]) for m in (2, 3, 4, 5)]))


if __name__ == '__main__':
    main()
