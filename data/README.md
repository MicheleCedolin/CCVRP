# Benchmark data for the CCVRP and the MDCCVRP

Instance files are stored **unmodified**, with their original names and
formats (including CRLF line endings). `instances.csv` is the catalogue
(fleet sizes, best-known values); `solutions/` holds the published solutions of
Zou, Hao and Wu (2024). Everything was downloaded on 2026-12-02.

```
data/
  ccvrp/CMT, ccvrp/GWKC, ccvrp/L        medium and large single-depot sets
  ccvrp/small/{A,B,E,F,M,P}             small single-depot sets
  mdccvrp/lr, mdccvrp/p, mdccvrp/pr     multi-depot sets
  cvrp/X                                secondary set, no published CCVRP results
  solutions/zou2024/                    solution files of Zou et al. (2024)
  instances.csv                         catalogue (built by scripts/build_instances_csv.py)
  validation_report.csv                 output of scripts/validate_data.py
```

## Problem conventions used in the CCVRP literature

* **Objective**: sum of the arrival times at the customers. Every vehicle
  leaves its depot at time 0; the return leg to the depot is **not** counted
  (routes are effectively open).
* **Fleet**: the number of vehicles K is fixed per instance (column
  `vehicles_K`). It is an upper bound on the number of routes; in every
  published solution checked here all K vehicles are used.
* **Capacity**: each route carries at most Q.
* **Travel times**
  * CMT, GWKC, L, lr, p, pr: Euclidean distances as real numbers, **no
    rounding** (`distances = euclidean_real`). Published values have two
    decimals.
  * A, B, E, F, M, P: Euclidean distances **rounded to the nearest integer**
    (`euclidean_rounded`), the convention of Lysgaard & Wøhlk (2014). This was
    confirmed here: all 85 solution files reproduce the published integer
    values under rounding.
* **Ignored data**: route-duration limits (`DISTANCE` in the Golden/Li files,
  `D` in the Cordeau files) and service times are ignored. In the Cordeau
  files the per-depot fleet size `m` is also ignored; only the total K
  applies and depots have no capacity.

## Sets

| Set | Origin | Files | Customers | K | Format | Obtained from |
|---|---|---|---|---|---|---|
| CMT | Christofides, Mingozzi, Toth (1979) | 7 (CMT1-5, 11, 12: those without duration limit) | 50-199 | 5, 10, 8, 12, 17, 7, 10 | CVRPLIB `.vrp` | [1] |
| GWKC | Golden, Wasil, Kelly, Chao (1998) | 20 (`Golden_1..20` = GWKC1..20) | 200-483 | 5-38 | CVRPLIB `.vrp` | [2] |
| L | Li, Golden, Wasil (2005) | 12 (`Li_21..32` = L1..L12) | 560-1200 | 10-19 | CVRPLIB `.vrp` | [2] |
| A, B, P | Augerat et al. (1995) | 27, 23, 24 | 15-100 | `-k` in the name | CVRPLIB `.vrp` | [2] |
| E | Christofides & Eilon (1969) | 13 | 12-100 | `-k` in the name | CVRPLIB `.vrp` | [2] |
| F | Fisher (1994) | 3 | 44-134 | `-k` in the name | CVRPLIB `.vrp` | [2] |
| M | Christofides, Mingozzi, Toth (1979) | 5 | 100-199 | `-k` in the name | CVRPLIB `.vrp` | [2] |
| lr | Lalla-Ruiz & Voß (2020) | 18 (`lr01..lr18`) | 10-100, 4 or 6 depots | 5, 10, 20, 25 | plain text | [3] |
| p | Cordeau, Gendreau, Laporte (1997) collection: Christofides & Eilon, Gillett & Johnson, Chao et al. | 23 (`p01..p23`) | 50-360, 2-9 depots | "original" and 35 | Cordeau MDVRP | [4] |
| pr | Cordeau, Gendreau, Laporte (1997) | 10 (`pr01..pr10`) | 48-288, 4 or 6 depots | "original" and 35 | Cordeau MDVRP | [4] |
| X | Uchoa et al. (2017) | 100 | 100-1000 | `-k` in the name (CVRP minimum, indicative only) | CVRPLIB `.vrp` | [2] |

"Customers" is the number of customers read from the files. In CVRPLIB names
the `n` counts the depot too (`A-n32-k5` has 31 customers); papers often quote
that number as n.

**X is a secondary set**: it is a CVRP benchmark with no published CCVRP
results that we know of, so it has no BKS and no agreed fleet size.

### Sources and licences

None of the sources that host the instance files states a licence for the
data. These are classical academic benchmark files that have been
redistributed freely for decades, but strictly speaking redistribution here
rests on that academic custom, not on an explicit licence. Cite the origin
papers when using them.

| # | Source | Commit / date | Licence |
|---|---|---|---|
| [1] | <https://github.com/vidalt/HGS-CVRP> (`Instances/CVRP/CMT*.vrp`) | `1a92795`, 2025-03-26 | MIT (repository) |
| [2] | <https://github.com/vidalt/CVRPLIB>, a mirror of CVRPLIB kept by one of its maintainers | `34985dd`, 2024-05-30 | none stated |
| [3] | <https://github.com/elalla/MDCCVRP> | `20b72a1`, 2018-09-09 | none stated |
| [4] | <https://vrp.dorronsoro.es> (`data/instances/cordeau/C-mdvrp.zip`), the current address of the former `bernabe.dorronsoro.es/vrp` and `neo.lcc.uma.es/vrp` pages | downloaded 2026-12-02 | none stated |
| [5] | <https://github.com/YujiZou/CCVRP> (solutions only; the repository holds no instance files) | `ad44523`, 2024-02-22 | none stated |

CVRPLIB itself (`vrp.galgos.inf.puc-rio.br`, `vrp.atd-lab.inf.puc-rio.br`)
could not be reached from the download machine (connections reset), which is
why the GitHub mirrors [1] and [2] were used. The Golden files in [1] and [2]
are byte-identical; the `p`/`pr` files of [4] were spot-checked as identical to
those of <https://github.com/fboliveira/MDVRP-Instances>.

### File formats

* **CVRPLIB `.vrp`** (TSPLIB95): header (`DIMENSION`, `CAPACITY`, optional
  `DISTANCE` = duration limit), `NODE_COORD_SECTION`, `DEMAND_SECTION`,
  `DEPOT_SECTION`. Node 1 is the depot. `E-n13-k4` and `E-n31-k7` have an
  explicit lower-row distance matrix and no coordinates.
* **lr**: number of customers n; number of depots m; capacity Q; then n+m
  lines `x y` (customers first, depots last); then n+m demands (0 for depots).
* **Cordeau MDVRP**: first line `type m n t` (type 2 = MDVRP, m vehicles per
  depot, n customers, t depots); t lines `D Q` (duration limit, capacity); n
  customer lines `i x y d q f a list...` (d = service time, q = demand); t
  depot lines. Customers are numbered 1..n and depots n+1..n+t.

### Solution files (`solutions/zou2024/`)

One route per line: the depot id followed by the customers in visiting order.
Single-depot files use 0 for the depot and 1..n for the customers (CVRPLIB
node id minus 1); multi-depot files use the numbering of the instance files
(depots n+1..n+m). File names are the original ones; only the folders were
renamed:

| Folder here | Folder in [5] |
|---|---|
| `ccvrp_short_run` | `solutions/CCVRP/shorter runing time` (CMT, GWKC, L) |
| `ccvrp_long_run` | `solutions/CCVRP/longer running time` (GWKC, L; "TIEA EX") |
| `small` | `solutions/small-size_CCVRP` (its duplicate `small_size CCVRP` was dropped) |
| `lr` | `solutions/MDCCVRP/lr` (`lrNN - 25V.txt` = 25 vehicles) |
| `p_pr_original_fleet` | `solutions/MDCCVRP/p&pr` |
| `p_pr_35_vehicles` | `solutions/MDCCVRP/p&pr&35vehicles` |

## `instances.csv`

One row per instance and fleet variant (344 rows for 285 instance files).

| Column | Meaning |
|---|---|
| `set`, `instance`, `variant` | literature name; `variant` separates fleet settings (`original_fleet` / `K35` for p and pr, `K25` for lr10-12) and the two solution files of GWKC/L (blank = long run, `short_run`) |
| `file` | instance file, relative to the repository root |
| `n_customers`, `depots`, `capacity_Q` | read from the file |
| `vehicles_K` | fleet size from the literature (from the file name for A-P and X) |
| `distances` | `euclidean_real` or `euclidean_rounded` |
| `bks`, `bks_source` | best value published in the cited table; blank if none was traced |
| `optimal_proved` | 1 = proved optimal, 0 = explicitly open, blank = no information |
| `solution_file`, `solution_reported_value` | solution of Zou et al. and the value their paper reports for that run |
| `solution_value_recomputed` | objective of that file computed by `src/ccvrp/io.py` (blank if infeasible) |
| `notes` | corrections and warnings |

Where the BKS comes from:

* All values were transcribed by hand from the supplementary tables (A.I-A.XI)
  of Zou, Hao, Wu (2024), which update the values tabulated by
  Corona-Gutiérrez et al. (2022), plus Damião, Silva, Uchoa (2023) where
  stated. `bks` is the smallest value in the relevant table and `bks_source`
  names the column. **No value was computed by us.**
* `optimal_proved` comes from Damião et al. (2023): their BCP closed all A, B,
  E, M, P instances except M-n121-k7, all seven CMT instances, and all lr
  instances. For p/pr their paper marks proven optima in bold, which could not
  be read reliably from the PDF text, so the flag is left blank there. No
  GWKC/L instance is proved optimal.
* No BKS: F (not used in the CCVRP papers consulted), E-n13-k4, E-n31-k7,
  M-n200-k16, M-n200-k17, X, and CMT5 has a BKS but no solution file.

Corrections made to the printed tables (also in `notes`):

* GWKC2 and L6: Table A.IV prints 10560.16 and 8333388.51; read as 100560.16
  and 833388.51, consistent with Tables A.II/A.III.
* p02, original fleet: Table A.XI prints K = 4, which is infeasible (total
  demand 777 > 4 x 160). K = 5 as in Damião et al. (2023); the solution file
  uses 5 routes.
* E-n30-k3: Table A.VII prints BKS 1984; Damião et al. prove 1987 optimal and
  the solution file evaluates to 1987. Recorded as 1987.

## Validation (`python scripts/validate_data.py`)

All 285 instance files parse and agree with the catalogue. Of the 233
solution files, 232 are feasible. Recomputed objectives:

| Set | Files | Result |
|---|---|---|
| CMT | 6 | all equal to the published values |
| A, B, E, M, P | 85 | all equal to the BKS |
| lr | 21 | all equal to the published values |
| p, pr with K = 35 | 24 | all equal to the published values |
| p, pr original fleet | 33 | 26 equal; 7 differ from the paper (p09, p11, p21, p22, p23, pr06, pr10), of which 6 are *better* than the printed value by 0.02-0.22 % |
| GWKC | 40 | 21 match the paper to 0.01; 19 differ, mostly by less than 1 unit, at most 68.55 (GWKC7 short run); 3 files are below the recorded BKS (GWKC8, 16, 20) |
| L | 24 | 4 match; 19 differ by up to 29.81 (0.012 %); 6 files are below the recorded BKS (L5, L7, L9, L10 twice, L12; L10 short and long are the same solution) |
| L3 short run | 1 | **infeasible as distributed**: `Li_23_640.txt` omits 29 customers |

So for GWKC, L and the large p/pr instances the solution files in the
repository of Zou et al. are evidently not always the runs reported in the
paper. Where a feasible file is better than the published value, `bks` still
shows the published value; use `min(bks, solution_value_recomputed)` as the
target to beat. Small differences of 0.01-0.05 also arise from rounding in the
papers (some authors report integers). GWKC1 and GWKC10 have a published BKS
(Ke 2018) about 0.1 % below every solution available here; it could not be
verified.

## Assumptions

* lr01..lr18 are mapped to the files in the order 10x4, 25x4, 50x4, 50x6,
  100x4, 100x6 (three each). The mapping is confirmed by the 21 solution files
  reproducing the published values.
* GWKC *i* = `Golden_i`, L *i* = `Li_(20+i)`; confirmed the same way.
* K for p/pr "original fleet" is the value printed by Zou et al. (and Wang et
  al. 2020); it is not m x t of the instance file.
* The seven CMT files are the CVRPLIB versions (5 decimals in the file, integer
  coordinates); CMT6-10, 13, 14 (with duration limits) are not included because
  the CCVRP literature does not use them.

## References

* Christofides, Mingozzi, Toth (1979). The vehicle routing problem. In *Combinatorial Optimization*, Wiley.
* Christofides, Eilon (1969). An algorithm for the vehicle-dispatching problem. *Oper. Res. Q.* 20.
* Augerat et al. (1995). Computational results with a branch and cut code for the CVRP. Tech. rep. 949-M, Grenoble.
* Fisher (1994). Optimal solution of vehicle routing problems using minimum K-trees. *Oper. Res.* 42.
* Golden, Wasil, Kelly, Chao (1998). The impact of metaheuristics on solving the VRP. In *Fleet Management and Logistics*.
* Li, Golden, Wasil (2005). Very large-scale vehicle routing. *Comput. Oper. Res.* 32.
* Cordeau, Gendreau, Laporte (1997). A tabu search heuristic for periodic and multi-depot VRPs. *Networks* 30.
* Uchoa et al. (2017). New benchmark instances for the CVRP. *Eur. J. Oper. Res.* 257.
* Lysgaard, Wøhlk (2014). A branch-and-cut-and-price algorithm for the CCVRP. *Eur. J. Oper. Res.* 236.
* Lalla-Ruiz, Voß (2020). A POPMUSIC approach for the multi-depot CCVRP. *Optim. Lett.* 14.
* Wang, Choi, Li, Shao (2020). An effective local search algorithm for the multidepot CCVRP. *IEEE Trans. Syst. Man Cybern. Syst.* 50.
* Corona-Gutiérrez, Nucamendi-Guillén, Lalla-Ruiz (2022). Vehicle routing with cumulative objectives: a state of the art and analysis. *Comput. Ind. Eng.* 169.
* Damião, Silva, Uchoa (2023). A branch-cut-and-price algorithm for the CCVRP. *4OR* 21.
* Zou, Hao, Wu (2024). A two-individual evolutionary algorithm for cumulative capacitated vehicle routing with single and multiple depots (TIEA).
