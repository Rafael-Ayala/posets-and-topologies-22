# Checks on the computation

The result depends on three inputs: the table for 19 free points, the value of P(21), and the histograms of ideal counts through 15 points. The commands below run from the repository root with Python 3.8 or newer. The first four need no compiler.

## The table gives the stated numbers

```sh
python3 scripts/verify_table.py data/W22.tsv
```

The verifier checks that the 15,497 rows are in canonical form and cover all 7¹⁹ assignments of 19 points to seven classes. It then forms the totals A₂(21), A₃(21) and A₄(21) twice, with the weights of the 21-point computation and with the expansion over two-level patterns from the paper, and A₅(21) with the latter. Every division must be exact. The 22 layers are summed to P(22), and the Stirling transform gives T(22). The code was written for this deposit and shares nothing with the programs used during the run. [Recorded output](../data/verification.txt)

## Every identity on small cases

```sh
python3 src/reference_small.py
python3 src/worked_examples.py
```

The first script lists all partial orders on at most six points and tests, on these lists, the correspondence between minimal points and incomparable points (as an explicit bijection on 46,922 cases), the invariance of the table under rotation and reflection, both sets of weights, the count of five incomparable points in a single order (also on 1,800 random orders with 7 to 12 points), and the whole assembly one size down, which returns P(7). The second prints the examples of the paper.

## The result against counts on fewer points

```sh
python3 scripts/verify_congruences.py
```

| Source | Modulus | Residue of P(22) |
|---|---:|---:|
| Signed Stirling transform | 22!/11! = 28158588057600 | 6657949296903 |
| Four disjoint 5-cycles | 625 | 178 |
| Three disjoint 7-cycles | 343 | 212 |
| Two disjoint 11-cycles | 121 | 47 |
| One 23-cycle on 22+1 labels | 23 | 11 |
| Combined | 1246721486250240000 | 48974442581463303 |

The script first applies the same method to P(6), P(9), P(10), P(12), P(14), P(15), P(20) and P(21), where the answer is known. The fixed counts for three and four cycles are recomputed by listing the orders on at most six points. One number is taken from [data/fixed_counts.json](../data/fixed_counts.json) without recomputation, the count for three 5-cycles on 22 points, which is a sum over the orders on ten points. The script also checks the two inequalities P(n−1)²/P(n−2) ≤ P(n) ≤ P(n−1)^(n/(n−2)).

## P(21) without any table

```sh
python3 scripts/erne_stege.py
```

P(21) enters the result through the layers with one and two minimal points. Its value is the one published by Li. The script rebuilds it from the sums G(18,3), G(17,4) and G(16,5) in [data/moments.csv](../data/moments.csv), which were computed for this work with the row program in a different mode (`scripts/moment.py`). In that mode the program also reproduces the published G(15,3), G(15,4), G(16,3), G(16,4) and G(17,3). G(18,3) was computed with two different divisions of the work.

## The rows

Of the 14,524 distinct values in the table, 4,362 were computed in the main run and 10,162 were first obtained from smaller tables and from linear relations among rows.

| | Values |
|---|---:|
| Computed in the main run | 4,362 |
| of these, by at least two different organizations of the work | 3,279 |
| First obtained from smaller tables or relations | 10,162 |
| of these, recomputed directly afterwards, all in agreement | 9,894 |
| With at least one direct evaluation | 14,256 |
| Without | 268 |

The main run recorded 399,550 evaluations of rows, and no two evaluations of the same row disagree. The column `direct` of [data/W22.tsv](../data/W22.tsv) gives the number of ways for each row. The modified row program with a shared store was compared with the original on 150 rows evaluated by six processes in different orders, 900 values in all.

The rows can be recomputed with `scripts/solve_rows.py` after `scripts/build_solver.sh`. On small rows the row program agrees with the lists of orders: the tables for two, three and four free points (48 rows) are reproduced exactly.

## The final arithmetic

[P22Certificate.lean](P22Certificate.lean) replays in Lean 4 the arithmetic of the assembly that was used during the run: the weighted sum of the 4,362 values of the main run, the exact division, the residues and bounds, and the Stirling sum for T(22). It does not check the rows themselves or the identities behind the weights. The coefficients in that file belong to a form of the sum in which the other rows had already been inserted, so they differ from the weights in `src/wheel_sums.py`.

## What has not been checked

- The 268 values without a direct evaluation rest on the identities that produced them.
- The implied value G(16,6) = 1555362238304203069167143692475970279252567058 has not been computed directly. Doing so, together with G(17,5), G(18,4) and G(19,3), would give P(22) through the Erné–Stege formula, independently of the table and of all weights.
- The row program itself is the same in every evaluation. Its agreement with direct enumeration is tested on small rows and on the known sums G(m,k) only.
