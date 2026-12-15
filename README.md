# Labeled partial orders and topologies on 22 points

The number of partial orders on a fixed set of 22 labels is

```
P(22) = 71555924581522336649448907874459537213444374743303
T(22) = 74185407413107857526886872764874547923913665447071
```

The first number also counts labeled T₀ topologies. The second counts all labeled topologies. The corresponding sequences are [A001035](https://oeis.org/A001035) and [A000798](https://oeis.org/A000798). [Paper draft](paper/p22.pdf) · [LaTeX source](paper/p22.tex)

## Verify the numbers

From the repository root, run the following with Python 3.8 or newer.

```sh
python3 scripts/verify_table.py data/W22.tsv
```

This reads the 15,497 rows of the table described below, checks that they cover every case once, and rebuilds the four totals over the posets on 21 points, the 22 layers of P(22), and the two results above. It uses only the Python standard library. [Expected output](data/verification.txt)

Three further scripts check the result without the table, or check the method on small cases.

```sh
python3 scripts/verify_congruences.py   # residues of P(22) predicted from fewer points
python3 scripts/erne_stege.py           # P(4), ..., P(21) from sums of powers of ideal counts
python3 src/reference_small.py          # every identity, on all posets with at most six points
```

File digests are recorded in [SHA256SUMS](SHA256SUMS). Run `shasum -a 256 -c SHA256SUMS` (or `sha256sum -c SHA256SUMS` on Linux) from the repository root to verify the entire deposit.

## Method

A point of a partial order is *minimal* if nothing lies below it. We count the orders on 22 points separately for each number `k` of minimal points. On three points, for example, 9 orders have one minimal point, 9 have two, and one has three.

| Minimal points | Where the count comes from |
|---|---|
| 1 and 2 | `22·P(21)` and `231·P(21)` |
| 3, 4, 5 and 6 | sets of 2, 3, 4 and 5 pairwise incomparable points in the orders on 21 points |
| 7 to 22 | numbers of downward closed subsets of the orders on at most 15 points, from the [19-point deposit](https://github.com/Rafael-Ayala/posets-and-topologies-19) |

The middle line rests on a correspondence. The orders on `n+1` points with `k+1` prescribed minimal points, and no others, are as numerous as the orders on `n` points in which `k` prescribed points are pairwise incomparable. On four points this gives `4·21/3 = 28` orders with three minimal points, since the 19 orders on three points contain 21 incomparable pairs in all. Indeed `76 + 114 + 28 + 1 = 219 = P(4)`.

To count sets of incomparable points, fix two incomparable points `x` and `y`. Every other point is below, above or beside `x`, and likewise for `y`, and it cannot be below one and above the other. This sorts the other points into seven classes. A *row* of the table is the number of orders for one choice of the seven class sizes. The value `P(21)` and this way of organizing the count are due to L. Li, who computed the 21-point case with a table for 18 free points and weights for two, three and four incomparable points. The row program used here is also Li’s. [21-point repository](https://github.com/LimLi0930/posets-and-topologies-21)

At 22 points the layer with six minimal points is no longer covered by the 15-point data. The paper shows that the number of sets of five pairwise incomparable points of any order is a sum of terms attached to single points and to incomparable pairs. The table for 19 free points therefore gives this layer too, and no sum over the orders on 16 points is needed. The same expansion gives a second way to compute the totals for two, three and four points. The worked examples can be run directly.

```sh
python3 src/worked_examples.py
```

The table for 19 free points has 15,497 rows up to rotation and reflection of the classes, with 14,524 distinct values. Each row was solved whole. Rows with the same center size were solved in one run, several processes shared one store of solved problems, and the hardest rows were divided among processes. 14,256 values have at least one direct evaluation.

Let `G(m,k)` be the sum over the orders on `m` labels of the `k`-th power of the number of downward closed subsets. With the same row program we computed `G(16,5)`, `G(17,4)` and `G(18,3)`. They reproduce `P(21)` through the Erné–Stege formula, without any table of classes. [Values](data/moments.csv)

Counts of orders fixed by four 5-cycles, three 7-cycles, two 11-cycles and one 23-cycle, together with the signed Stirling congruence, predict `P(22)` modulo 1246721486250240000.

## Repository layout

| File | Contents |
|---|---|
| [data/W22.tsv](data/W22.tsv) | The complete table for 19 free points, with the origin of every value. |
| [scripts/verify_table.py](scripts/verify_table.py), [src/wheel_sums.py](src/wheel_sums.py) | Verifier and the formulas it uses: weights, the expansion for five points, layers, Stirling transform. |
| [scripts/verify_congruences.py](scripts/verify_congruences.py), [data/fixed_counts.json](data/fixed_counts.json) | Residues of `P(22)` from counts on fewer points. |
| [scripts/erne_stege.py](scripts/erne_stege.py), [data/moments.csv](data/moments.csv) | `P(n)` from the sums `G(m,k)`, including the three new ones. |
| [src/small_posets.py](src/small_posets.py), [src/reference_small.py](src/reference_small.py), [src/worked_examples.py](src/worked_examples.py) | Direct enumeration of the orders on at most six points and tests of every identity on them. |
| [src/pair_wheel.cpp](src/pair_wheel.cpp), [src/make_shm.py](src/make_shm.py), [scripts/build_solver.sh](scripts/build_solver.sh) | Wrapper around the published row program, the script that makes its store shareable, and the build. |
| [scripts/solve_rows.py](scripts/solve_rows.py), [scripts/branch_row.py](scripts/branch_row.py), [scripts/moment.py](scripts/moment.py) | Evaluate rows, divide one row among processes, and evaluate a sum `G(m,k)`. |
| [data/poset_counts.txt](data/poset_counts.txt), [data/d_histograms.txt](data/d_histograms.txt) | `P(0)` to `P(21)` and the histograms of the number of downward closed subsets through 15 points. |
| [data/expected_values.json](data/expected_values.json) | The results above and the four totals, written as decimal strings to preserve every digit. |
| [verification/README.md](verification/README.md) | What each check covers and what it does not. |

## The table

Each line of `data/W22.tsv` has eleven fields.

| Field | Meaning |
|---|---|
| `center` | Number of points incomparable with both `x` and `y`. |
| `z0` to `z5` | Sizes of the six other classes in cyclic order: below both, below `x` only, above `y` only, above both, above `x` only, below `y` only. |
| `count` | Number of orders on the 19 points compatible with a fixed assignment to classes of these sizes. |
| `class` | Rows with the same class number have equal counts by a symmetry beyond rotation and reflection. There are 14,524 classes. |
| `origin` | `solved`: computed in the main run. `identity`: first obtained from smaller tables. `relation`: first obtained from linear relations among rows. |
| `direct` | Number of different ways in which the value was evaluated directly by the row program. Zero for 268 classes. |

The count does not change when `z0` to `z5` are rotated or reflected, so one row stands for each such family, written with the lexicographically smallest arrangement. The verifier expands the families again. As a check on the coverage, the numbers of labelings of all rows add up to `21·20·7¹⁹`.

For two free points the table has six rows. Two points in the same class admit 3 orders. Two points in neighboring classes, or one in the center and one elsewhere, admit 2. All other pairs of classes admit 1. With the weights of the paper these six rows give the 522 incomparable pairs and the 60 incomparable triples in the 219 orders on four points.

## Reproduce the computation

The row program is not part of this repository. The build script downloads `scalar.cpp` from the 21-point repository at a fixed commit, checks its SHA-256, and compiles it behind the wrapper `src/pair_wheel.cpp`. It needs a C++17 compiler with 128-bit integers.

```sh
scripts/build_solver.sh
python3 scripts/solve_rows.py --solver build/row --rows examples/small_rows.txt
python3 scripts/moment.py --solver build/row -m 9 -k 3
```

The first example evaluates the row with one point in the center and one point in each of two neighboring classes, which the paper works out by hand, and a few others. The second prints `G(9,3) = 4759215340095638`, which can be compared with `data/moments.csv`.

To recompute rows of the 22-point table, pass them in groups with the same center size. All rows of one call go through one process, which keeps what it has solved.

```sh
python3 scripts/solve_rows.py --solver build/row --center 16 --check data/W22.tsv
```

Rows differ greatly in difficulty, and the hard ones need a large store. `build/row_shared` is the same program with a store that several processes can share. Set the environment variable `P22_SHM` to a file name before starting them. A single hard row can then be divided.

```sh
P22_SHM=/dev/shm/store python3 scripts/branch_row.py --solver build/row_shared --row "6 0 0 0 1 8 4" --procs 8
```

The difference between `build/row` and `build/row_shared` is the output of `src/make_shm.py`, fourteen replacements that touch only the store. Each stored entry carries a hash of its value, so that an entry caught half-written by another process is ignored.

## References and citation

- L. Li, *Labeled posets and topologies on 21 points*, code, proofs and tables, 2026. [Repository](https://github.com/LimLi0930/posets-and-topologies-21)
- R. Ayala, *The number of labeled partial orders and topologies on 20 points*, 2026. [Paper](https://arxiv.org/abs/2612.07927) · [Code and data](https://github.com/Rafael-Ayala/posets-and-topologies-20)
- R. Ayala, *The number of labeled partial orders and topologies on 19 points*, 2026. [Paper](https://arxiv.org/abs/2606.31526) · [Code and data](https://github.com/Rafael-Ayala/posets-and-topologies-19)
- M. Erné and K. Stege, *Counting finite posets and topologies*, Order **8** (1991), 247–265. [DOI](https://doi.org/10.1007/BF00383446)
- G. Tuffal, *Congruences modulo pᵉ des nombres P(i,j,n) et P′(i,j,n) et automorphismes des ordres sans jumeaux*, Zenodo, 2026, [doi:10.5281/zenodo.24496521](https://doi.org/10.5281/zenodo.24496521).

For the new values, cite Rafael Ayala’s accompanying 22-point manuscript and the OEIS entries for labeled posets and topologies. For the value of P(21) and for the row program, cite Li’s repository. For the histograms, cite the 19-point paper.

## License

The source code (`src/`) and scripts (`scripts/`) are released under the MIT License (see `LICENSE`).
The data files (`data/`) are released under CC-BY-4.0 (see `data/LICENSE.txt`). The row program of the 21-point repository is downloaded by the build script and is not distributed here. [Source and data notices](LICENSE)
