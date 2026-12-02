# CCVRP

Research repository on the **Cumulative Capacitated Vehicle Routing Problem**
(CCVRP) and its multi-depot variant (MDCCVRP): minimise the sum of the arrival
times at the customers with a fixed fleet of capacitated vehicles. The return
leg to the depot does not count.

## Contents

| Path | What |
|---|---|
| `data/` | Benchmark instances (CMT, GWKC, L, A/B/E/F/M/P, lr, p, pr, X), published solutions, and `instances.csv` with fleet sizes and best-known values. See [data/README.md](data/README.md). |
| `src/ccvrp/` | Python code. For now `io.py`: instance and solution readers, CCVRP objective, feasibility check. Heuristics will be added here. |
| `scripts/` | `build_instances_csv.py` (rebuilds the catalogue) and `validate_data.py` (parses every instance and re-evaluates every published solution). |

## Quick start

Python 3.9+ and no third-party packages.

```
python scripts/validate_data.py            # summary; add --verbose for one line per solution
```

```python
import sys; sys.path.insert(0, "src")
from ccvrp.io import read_instance, read_solution, ccvrp_objective, check_solution

inst = read_instance("data/ccvrp/CMT/CMT1.vrp")
routes = read_solution("data/solutions/zou2024/ccvrp_short_run/Christofides_1_50.txt")
print(check_solution(inst, routes, max_vehicles=5))   # [] when feasible
print(ccvrp_objective(inst, routes))                  # 2230.35
```

## Licence

The code and documentation written for this repository are under the MIT
licence ([LICENSE](LICENSE)). The benchmark instances and published solutions
under `data/` belong to their original authors and are not covered by it; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and
[data/README.md](data/README.md) for sources and licence status.

Copyrighted papers (`Literature/`, all PDFs) and the unpublished manuscript
and literature review are deliberately excluded from version control (`.gitignore`).
