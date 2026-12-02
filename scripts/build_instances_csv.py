"""Build data/instances.csv from the instance files and the literature values.

n, number of depots and capacity are read from the instance files. Fleet
sizes (K) and best-known values (BKS) are transcribed by hand from the
supplementary tables of

    Zou, Hao, Wu (2024), "A two-individual evolutionary algorithm for
    cumulative capacitated vehicle routing with single and multiple depots"
    (TIEA), Tables A.I-A.XI.

Nothing here is computed by a solver; an empty BKS means that no published
CCVRP value was traced for that instance.

Usage:  python scripts/build_instances_csv.py
"""

from __future__ import annotations

import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from ccvrp.io import (ccvrp_objective, check_solution, read_instance,  # noqa: E402
                      read_solution)

DATA = os.path.join(ROOT, "data")
SRC = "Zou et al. 2024"

# --- Table A.I: CMT -> (K, best value; identical for UHGS/AVNS/BSO/TIEA) ----
CMT = {1: (5, 2230.35), 2: (10, 2391.63), 3: (8, 4045.42), 4: (12, 4987.52),
       5: (17, 5806.02), 11: (7, 7314.55), 12: (10, 3558.92)}

# --- Tables A.II-A.IV: (K, "BKS" column of A.IV, TIEA short run, TIEA EX) ---
# Two obvious misprints of Table A.IV are corrected with Tables A.II/A.III:
# GWKC2 BKS printed 10560.16 (-> 100560.16), L6 BKS printed 8333388.51
# (-> 833388.51).
GWKC = {
    1: (9, 54675.49, 54739.85, 54739.85), 2: (10, 100560.16, 100560.16, 100560.16),
    3: (10, 170923.55, 170923.54, 170923.53), 4: (10, 261993.00, 261993.34, 261993.33),
    5: (5, 114163.64, 114163.63, 114163.63), 6: (7, 140430.09, 140430.09, 140430.09),
    7: (8, 178880.44, 179129.79, 178880.42), 8: (10, 193659.14, 193686.84, 193659.18),
    9: (14, 4721.39, 4721.39, 4721.39), 10: (16, 6706.25, 6712.53, 6712.53),
    11: (18, 9210.45, 9210.32, 9210.32), 12: (19, 12495.60, 12490.93, 12487.40),
    13: (26, 3627.45, 3627.45, 3627.39), 14: (29, 5187.56, 5196.47, 5187.56),
    15: (33, 7005.47, 7001.42, 6999.60), 16: (37, 9239.10, 9238.74, 9233.95),
    17: (22, 3060.14, 3059.42, 3059.42), 18: (27, 4199.43, 4206.01, 4199.42),
    19: (33, 5496.39, 5496.66, 5496.39), 20: (38, 7184.19, 7189.15, 7183.12),
}
LI = {
    1: (10, 373769.56, 373769.53, 373769.51), 2: (14, 218263.00, 218255.11, 218209.79),
    3: (10, 506252.00, 506252.21, 506252.15), 4: (10, 659440.00, 659441.23, 659441.19),
    5: (17, 251646.09, 251582.73, 251460.65), 6: (10, 833388.51, 833336.74, 833336.66),
    7: (19, 262890.15, 262881.75, 262794.11), 8: (10, 1028056.25, 1027938.60, 1027938.58),
    9: (10, 1243250.00, 1243246.88, 1243246.88), 10: (10, 1479270.00, 1479261.66, 1479261.66),
    11: (10, 1735980.00, 1735980.00, 1735980.00), 12: (10, 2013640.00, 2013447.82, 2013433.78),
}

# --- Tables A.VI-A.VIII: small sets -> (BKS, flag). The flag written here is
# "closed by the BCP of Lysgaard & Wohlk 2014" (instance not starred in the
# tables); it is superseded below by the results of Damiao et al. 2023. ------
SMALL = {
    "A-n32-k5": (2192, 1), "A-n33-k5": (1725, 1), "A-n33-k6": (1612, 1), "A-n34-k5": (2104, 1),
    "A-n36-k5": (2279, 1), "A-n37-k5": (1970, 1), "A-n37-k6": (2241, 1), "A-n38-k5": (2084, 1),
    "A-n39-k5": (2312, 1), "A-n39-k6": (2216, 1), "A-n44-k6": (2563, 1), "A-n45-k6": (2848, 1),
    "A-n45-k7": (2831, 1), "A-n46-k7": (2373, 1), "A-n48-k7": (3101, 1), "A-n53-k7": (3115, 1),
    "A-n54-k7": (3357, 1), "A-n55-k9": (2588, 1), "A-n60-k9": (3446, 1), "A-n61-k9": (2868, 0),
    "A-n62-k8": (3925, 1), "A-n63-k9": (4630, 1), "A-n63-k10": (3256, 1), "A-n64-k9": (4135, 1),
    "A-n65-k9": (3487, 1), "A-n69-k9": (3528, 1), "A-n80-k10": (5929, 0),
    "B-n31-k5": (1830, 1), "B-n34-k5": (2271, 1), "B-n35-k5": (2846, 1), "B-n38-k6": (2103, 1),
    "B-n39-k5": (1960, 0), "B-n41-k6": (2329, 1), "B-n43-k6": (2123, 1), "B-n44-k7": (2295, 1),
    "B-n45-k5": (2386, 1), "B-n45-k6": (2057, 0), "B-n50-k7": (2261, 0), "B-n50-k8": (2953, 1),
    "B-n51-k7": (3133, 1), "B-n52-k7": (2573, 1), "B-n56-k7": (2358, 1), "B-n57-k7": (3883, 0),
    "B-n57-k9": (4500, 1), "B-n63-k10": (4379, 1), "B-n64-k9": (2608, 0), "B-n66-k9": (4120, 0),
    "B-n67-k10": (2868, 0), "B-n68-k9": (4058, 1),
    "E-n22-k4": (845, 1), "E-n23-k3": (1908, 1), "E-n30-k3": (1984, 0), "E-n33-k4": (2852, 1),
    "E-n51-k5": (2213, 1), "E-n76-k7": (2920, 0), "E-n76-k8": (2686, 0), "E-n76-k10": (2366, 0),
    "E-n76-k14": (2080, 0), "E-n101-k8": (3954, 0), "E-n101-k14": (2955, 0),
    "M-n101-k10": (3565, 0), "M-n121-k7": (7223, 0), "M-n151-k12": (4917, 0),
    "P-n16-k8": (396, 1), "P-n19-k2": (849, 1), "P-n20-k2": (924, 1), "P-n21-k2": (928, 1),
    "P-n22-k8": (681, 1), "P-n23-k8": (616, 1), "P-n40-k5": (1541, 1), "P-n45-k5": (1894, 1),
    "P-n50-k7": (1554, 1), "P-n50-k8": (1533, 0), "P-n50-k10": (1347, 1), "P-n51-k10": (1487, 1),
    "P-n55-k7": (1764, 1), "P-n55-k8": (1620, 0), "P-n55-k10": (1463, 1), "P-n60-k10": (1704, 1),
    "P-n60-k15": (1509, 1), "P-n65-k10": (1948, 1), "P-n70-k10": (2121, 1), "P-n76-k4": (4610, 0),
    "P-n76-k5": (3795, 0), "P-n101-k4": (6943, 0),
}

# Additions / corrections from Damiao, Silva, Uchoa (2023, 4OR 21:47-71),
# Tables 2-5 (rounded distances): their BCP solved to proven optimality every
# A/B/E/M/P instance except M-n121-k7.
#  * E-n30-k3: proven optimum 1987. Zou et al. Table A.VII prints BKS 1984
#    (with UB 1987); the Zou et al. solution file also evaluates to 1987.
#  * B-n78-k10, P-n22-k2, P-n55-k15 are not in Zou et al.; values from Damiao.
DAMIAO = {"E-n30-k3": 1987, "B-n78-k10": 3838, "P-n22-k2": 991, "P-n55-k15": 1414}
SMALL.update({k: (v, 1) for k, v in DAMIAO.items()})
SMALL = {k: (v, 0 if k == "M-n121-k7" else 1) for k, (v, _) in SMALL.items()}
D23 = "Damiao et al. 2023"

# --- Table A.IX: lr -> rows (name, variant, file, K, BCP UB, TIEA-5000) -------
LR_FILES = ["10x4-1", "10x4-2", "10x4-3", "25x4-1", "25x4-2", "25x4-3",
            "50x4-1", "50x4-2", "50x4-3", "50x6-1", "50x6-2", "50x6-3",
            "100x4-1", "100x4-2", "100x4-3", "100x6-1", "100x6-2", "100x6-3"]
LR = [
    (1, 5, 545.69, 545.69), (2, 5, 832.69, 832.69), (3, 5, 832.78, 832.78),
    (4, 10, 2082.28, 2082.28), (5, 10, 1827.41, 1827.41), (6, 10, 1786.95, 1786.95),
    (7, 20, 5424.57, 5424.57), (8, 20, 3737.38, 3737.38), (9, 20, 3802.88, 3802.88),
    (10, 20, 2969.83, 2969.84), (11, 20, 3095.22, 3095.22), (12, 20, 3171.75, 3171.75),
    (10, 25, 2866.73, 2866.73), (11, 25, 2978.78, 2978.78), (12, 25, 3090.38, 3090.38),
    (13, 25, 8288.43, 8288.43), (14, 25, 7257.31, 7257.31), (15, 25, 8626.13, 8626.13),
    (16, 25, 5265.30, 5265.31), (17, 25, 6107.32, 6107.32), (18, 25, 5788.73, 5788.73),
]

# --- Table A.X: p/pr with K = 35 -> (BCP UB, TIEA-5000) -----------------------
MD35 = {
    "p01": (712.49, 712.50), "p02": (712.49, 712.50), "p03": (950.25, 950.25),
    "p04": (1955.31, 1955.31), "p05": (1982.33, 1982.33), "p06": (1552.13, 1552.13),
    "p07": (1520.46, 1520.46), "p08": (15372.60, 15372.60), "p09": (13070.74, 13070.74),
    "p10": (12052.56, 12052.56), "p11": (11955.58, 11955.58), "p12": (2897.06, 2897.06),
    "p15": (5794.11, 5794.11), "p18": (11433.91, 11433.91),
    "pr01": (1261.53, 1261.53), "pr02": (2572.84, 2572.84), "pr03": (4462.50, 4462.50),
    "pr04": (5804.15, 5804.15), "pr05": (7120.22, 7120.22), "pr06": (8603.85, 8603.85),
    "pr07": (1723.63, 1723.63), "pr08": (4004.11, 4004.11), "pr09": (5889.02, 5889.02),
    "pr10": (9113.49, 9113.49),
}

# --- Table A.XI: p/pr, "original" fleet -> (K, BCP UB or None, TIEA-5000) -----
# p02: Table A.XI prints K = 4, which is infeasible (demand 777 > 4 * 160);
# Damiao et al. 2023 (Table 9) give K = 5, used here.
MDORIG = {
    "p01": (11, 1055.35, 1055.35), "p02": (5, 2016.18, 2016.18), "p03": (11, 1749.29, 1749.29),
    "p04": (15, 2537.59, 2537.59), "p05": (8, 3749.92, 3749.92), "p06": (16, 2131.61, 2131.62),
    "p07": (16, 2108.89, 2108.89), "p08": (25, None, 17060.64), "p09": (26, None, 14774.18),
    "p10": (26, 14024.58, 14024.58), "p11": (26, None, 14005.41), "p12": (8, 5494.36, 5494.36),
    "p13": (9, 4914.66, 4914.66), "p14": (10, 4491.64, 4491.64), "p15": (16, 10590.41, 10590.41),
    "p16": (17, 10008.28, 10008.28), "p17": (18, 9493.84, 9493.84), "p18": (24, 15720.73, 15720.73),
    "p19": (25, 15105.26, 15105.26), "p20": (26, 14592.52, 14592.52), "p21": (34, None, 24941.00),
    "p22": (35, None, 24010.85), "p23": (36, None, 23372.41),
    "pr01": (4, 3748.11, 3748.11), "pr02": (8, 4834.46, 4834.46), "pr03": (11, 8353.05, 8353.05),
    "pr04": (14, 9071.44, 9071.45), "pr05": (19, None, 9469.51), "pr06": (23, None, 10799.16),
    "pr07": (6, 4760.65, 4760.65), "pr08": (12, 6997.11, 6997.11), "pr09": (17, 9027.82, 9027.82),
    "pr10": (24, None, 11188.54),
}

FIELDS = ["set", "instance", "variant", "file", "n_customers", "depots", "vehicles_K",
          "capacity_Q", "distances", "bks", "bks_source", "optimal_proved",
          "solution_file", "solution_reported_value", "solution_value_recomputed", "notes"]

SOL = "data/solutions/zou2024"


def best(cands):
    """Smallest reported value and the label(s) of who reports it."""
    cands = [(v, s) for v, s in cands if v is not None]
    vmin = min(v for v, _ in cands)
    return vmin, " = ".join(s for v, s in cands if v == vmin)


def row(set_, name, variant, relfile, k, dist, bks="", src="", opt="", sol="", solval="",
        notes=""):
    inst = read_instance(os.path.join(ROOT, relfile))
    num = lambda v: "" if v == "" or v is None else f"{v:.2f}"  # noqa: E731
    recomputed = ""
    if sol:
        routes = read_solution(os.path.join(ROOT, sol))
        viol = check_solution(inst, routes, k)
        if viol:
            notes = (notes + "; " if notes else "") + "solution file infeasible: " + "; ".join(viol)
        else:
            recomputed = f"{ccvrp_objective(inst, routes, dist == 'euclidean_rounded'):.4f}"
    return {
        "set": set_, "instance": name, "variant": variant, "file": relfile,
        "n_customers": inst.n_customers, "depots": len(inst.depots),
        "vehicles_K": k, "capacity_Q": f"{inst.capacity:g}", "distances": dist,
        "bks": num(bks), "bks_source": src, "optimal_proved": opt,
        "solution_file": sol, "solution_reported_value": num(solval),
        "solution_value_recomputed": recomputed, "notes": notes,
    }


def main() -> None:
    rows = []

    for i, (k, v) in CMT.items():
        f = f"data/ccvrp/CMT/CMT{i}.vrp"
        n = read_instance(os.path.join(ROOT, f)).n_customers
        sol = f"{SOL}/ccvrp_short_run/Christofides_{i}_{n}.txt"
        has = os.path.exists(os.path.join(ROOT, sol))
        rows.append(row("CMT", f"CMT{i}", "", f, k, "euclidean_real", v, f"{SRC} Table A.I",
                        1, sol if has else "", v if has else "",
                        "optimality proved by Damiao et al. 2023 (Table 6)"))

    for set_, table, prefix, folder, off, tab in (
            ("GWKC", GWKC, "Golden", "GWKC", 0, "A.II"), ("L", LI, "Li", "L", 20, "A.III")):
        for i, (k, lit, short, ex) in table.items():
            f = f"data/ccvrp/{folder}/{prefix}_{i + off}.vrp"
            n = read_instance(os.path.join(ROOT, f)).n_customers
            v, src = best([(lit, f"{SRC} Table A.IV (BKS column, earlier literature)"),
                           (short, f"{SRC} Table {tab} (TIEA)"),
                           (ex, f"{SRC} Table A.IV (TIEA EX)")])
            solname = f"{prefix}_{i + off:2d}_{n}.txt"
            for variant, sub, val in (("", "ccvrp_long_run", ex), ("short_run", "ccvrp_short_run", short)):
                rows.append(row(set_, f"{set_}{i}", variant, f, k, "euclidean_real", v, src, "",
                                f"{SOL}/{sub}/{solname}", val))

    for s in "ABEFMP":
        folder = os.path.join(DATA, "ccvrp", "small", s)
        key = lambda fn: [int(x) for x in re.findall(r"\d+", fn)]  # noqa: E731
        for fn in sorted(os.listdir(folder), key=key):
            name = fn[:-4]
            k = int(name.rsplit("-k", 1)[1])
            f = f"data/ccvrp/small/{s}/{fn}"
            if name in SMALL:
                v, opt = SMALL[name]
                tab = {"A": "A.VI", "P": "A.VIII"}.get(s, "A.VII")
                src = f"{SRC} Table {tab}"
                notes = ""
                if name in DAMIAO:
                    src = f"{D23} Table {dict(B=3, E=4, P=5)[s]}"
                if name == "E-n30-k3":
                    notes = "Zou et al. 2024 Table A.VII prints BKS 1984 (UB 1987); 1987 is the proven optimum"
                sol = f"{SOL}/small/{name}.txt"
                rows.append(row(s, name, "", f, k, "euclidean_rounded", v, src, opt,
                                sol if os.path.exists(os.path.join(ROOT, sol)) else "", "", notes))
            else:
                rows.append(row(s, name, "", f, k, "euclidean_rounded"))

    for i, k, bcp, tiea in LR:
        f = f"data/mdccvrp/lr/{LR_FILES[i - 1]}.txt"
        extra = k == 25 and i in (10, 11, 12)
        v, src = best([(bcp, f"{SRC} Table A.IX (BCP UB)"), (tiea, f"{SRC} Table A.IX (TIEA-5000)")])
        sol = f"{SOL}/lr/lr{i:02d}{' - 25V' if extra else ''}.txt"
        rows.append(row("lr", f"lr{i:02d}", "K25" if extra else "", f, k, "euclidean_real",
                        v, src, 1, sol, tiea, "optimality proved by Damiao et al. 2023 (Table 7)"))

    md_files = sorted(os.listdir(os.path.join(DATA, "mdccvrp", "p"))) + \
        sorted(os.listdir(os.path.join(DATA, "mdccvrp", "pr")))
    for name in md_files:
        set_ = "pr" if name.startswith("pr") else "p"
        f = f"data/mdccvrp/{set_}/{name}"
        k, bcp, tiea = MDORIG[name]
        v, src = best([(bcp, f"{SRC} Table A.XI (BCP UB)"), (tiea, f"{SRC} Table A.XI (TIEA-5000)")])
        rows.append(row(set_, name, "original_fleet", f, k, "euclidean_real", v, src, "",
                        f"{SOL}/p_pr_original_fleet/{name}.txt", tiea,
                        "K = 5 from Damiao et al. 2023; Zou et al. 2024 print K = 4 (infeasible)"
                        if name == "p02" else ""))
        if name in MD35:
            bcp, tiea = MD35[name]
            v, src = best([(bcp, f"{SRC} Table A.X (BCP UB)"), (tiea, f"{SRC} Table A.X (TIEA-5000)")])
            rows.append(row(set_, name, "K35", f, 35, "euclidean_real", v, src, "",
                            f"{SOL}/p_pr_35_vehicles/{name}.txt", tiea))

    xdir = os.path.join(DATA, "cvrp", "X")
    key = lambda fn: [int(x) for x in re.findall(r"\d+", fn)]  # noqa: E731
    for fn in sorted(os.listdir(xdir), key=key):
        name = fn[:-4]
        rows.append(row("X", name, "", f"data/cvrp/X/{fn}", int(name.rsplit("-k", 1)[1]),
                        "euclidean_rounded"))

    out = os.path.join(DATA, "instances.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
