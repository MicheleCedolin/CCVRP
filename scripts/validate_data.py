"""Validate the benchmark data.

1. Parses every instance listed in data/instances.csv and checks n, number of
   depots and capacity against the catalogue; also checks that every instance
   file on disk is listed.
2. For every row with a solution file: checks feasibility (each customer once,
   capacity, fleet size K), recomputes the CCVRP objective and compares it
   with the value reported in the source paper and with the recorded BKS.

Exit code 0 when no parsing/feasibility error is found; value mismatches are
reported but are not fatal (they are documented in data/README.md).

Usage:  python scripts/validate_data.py [--verbose] [--report FILE.csv]
"""

from __future__ import annotations

import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from ccvrp.io import (ccvrp_objective, check_solution, read_instance,  # noqa: E402
                      read_solution)

TOL = 0.011  # published values carry two decimals


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--verbose", action="store_true", help="print one line per solution")
    ap.add_argument("--report", help="write the per-solution results to this CSV file")
    args = ap.parse_args()

    with open(os.path.join(ROOT, "data", "instances.csv"), newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    errors, cache, listed = [], {}, set()
    for r in rows:
        listed.add(r["file"])
        if r["file"] in cache:
            continue
        try:
            inst = read_instance(os.path.join(ROOT, r["file"]))
        except Exception as exc:  # report and continue
            errors.append(f"PARSE  {r['file']}: {exc}")
            continue
        cache[r["file"]] = inst
        got = (str(inst.n_customers), str(len(inst.depots)), f"{inst.capacity:g}")
        if got != (r["n_customers"], r["depots"], r["capacity_Q"]):
            errors.append(f"META   {r['file']}: file gives n/depots/Q = {got}")
        total = sum(inst.demand[c] for c in inst.customers)
        if r["vehicles_K"] and total > int(r["vehicles_K"]) * inst.capacity + 1e-9:
            errors.append(f"FLEET  {r['set']} {r['instance']} {r['variant']}: total demand "
                          f"{total:g} > K*Q = {int(r['vehicles_K'])}*{inst.capacity:g}")

    on_disk = set()
    for sub in ("ccvrp", "mdccvrp", "cvrp"):
        for d, _, files in os.walk(os.path.join(ROOT, "data", sub)):
            for fn in files:
                on_disk.add(os.path.relpath(os.path.join(d, fn), ROOT).replace("\\", "/"))
    for f in sorted(on_disk - listed):
        errors.append(f"UNLISTED instance file {f}")
    for f in sorted(listed - on_disk):
        errors.append(f"MISSING instance file {f}")

    print(f"instances: {len(cache)} files parsed, {len(rows)} catalogue rows")

    results, stats = [], {}
    for r in rows:
        if not r["solution_file"]:
            continue
        key = r["set"] + (f" ({r['variant']})" if r["variant"] and r["set"] in ("p", "pr") else "")
        st = stats.setdefault(key, dict(n=0, infeasible=0, rep_ok=0, rep_bad=0, rep_none=0,
                                        eq=0, worse=0, better=0))
        st["n"] += 1
        inst = cache[r["file"]]
        path = os.path.join(ROOT, r["solution_file"])
        if not os.path.exists(path):
            errors.append(f"MISSING solution file {r['solution_file']}")
            continue
        routes = read_solution(path)
        viol = check_solution(inst, routes, int(r["vehicles_K"]))
        obj = ccvrp_objective(inst, routes, rounded=r["distances"] == "euclidean_rounded")
        used = sum(1 for rt in routes if len(rt) > 1)
        if viol:
            st["infeasible"] += 1
            errors.append(f"INFEAS {r['solution_file']}: " + "; ".join(viol))

        rep = float(r["solution_reported_value"]) if r["solution_reported_value"] else None
        if rep is None:
            st["rep_none"] += 1
            rep_status = ""
        elif abs(obj - rep) <= TOL:
            st["rep_ok"] += 1
            rep_status = "match"
        else:
            st["rep_bad"] += 1
            rep_status = f"differs ({obj - rep:+.2f})"

        bks = float(r["bks"])
        if abs(obj - bks) <= TOL:
            st["eq"] += 1
            bks_status = "equal"
        elif obj > bks:
            st["worse"] += 1
            bks_status = f"above BKS (+{100 * (obj - bks) / bks:.3f}%)"
        else:
            st["better"] += 1
            bks_status = f"below BKS ({100 * (obj - bks) / bks:.3f}%)"

        results.append(dict(set=r["set"], instance=r["instance"], variant=r["variant"],
                            solution_file=r["solution_file"], routes_used=used,
                            vehicles_K=r["vehicles_K"], feasible=int(not viol),
                            objective=f"{obj:.4f}", reported=r["solution_reported_value"],
                            vs_reported=rep_status, bks=r["bks"], vs_bks=bks_status))
        if args.verbose or viol or rep_status.startswith("differs") or bks_status != "equal":
            print(f"  {r['set']:5s} {r['instance']:11s} {r['variant']:14s} K={used}/{r['vehicles_K']:3s}"
                  f" obj={obj:14.4f} reported={r['solution_reported_value'] or '-':>11s} {rep_status:18s}"
                  f" bks={r['bks']:>11s} {bks_status}{'  INFEASIBLE' if viol else ''}")

    print("\nsolutions summary (objective recomputed from the solution files)")
    print(f"{'set':22s} {'files':>5s} {'infeas':>6s} | vs paper: {'match':>5s} {'differ':>6s} {'n/a':>4s}"
          f" | vs BKS: {'equal':>5s} {'above':>5s} {'below':>5s}")
    for key, st in stats.items():
        print(f"{key:22s} {st['n']:5d} {st['infeasible']:6d} |           {st['rep_ok']:5d} "
              f"{st['rep_bad']:6d} {st['rep_none']:4d} |         {st['eq']:5d} {st['worse']:5d} {st['better']:5d}")

    if args.report:
        with open(args.report, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(results[0]))
            w.writeheader()
            w.writerows(results)
        print(f"\nreport written to {args.report}")

    print(f"\n{len(errors)} error(s)")
    for e in errors:
        print("  " + e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
