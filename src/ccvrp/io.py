"""Readers for the CCVRP / MDCCVRP benchmark files and CCVRP objective evaluation.

Dependency-free (standard library only).

Node numbering follows the convention of the published solution files:

* single depot (CVRPLIB ``.vrp``): depot = 0, customers = 1..n
  (i.e. CVRPLIB node id minus one);
* multi depot (Cordeau and Lalla-Ruiz & Voss files): customers = 1..n,
  depots = n+1..n+m (the numbering used inside the files themselves).

A solution is a list of routes; each route is a list of node ids whose first
element is the depot the vehicle leaves from. The depot is not repeated at the
end: in the CCVRP the return leg is not part of the objective.
"""

from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass
class Instance:
    name: str
    fmt: str  # "vrplib", "cordeau" or "lr"
    coords: Dict[int, Tuple[float, float]]
    demand: Dict[int, float]
    customers: List[int]
    depots: List[int]
    capacity: float
    # Fields below are informative: the CCVRP literature ignores duration
    # limits, and the fleet size is taken from data/instances.csv.
    duration_limit: Optional[float] = None
    service_time: Dict[int, float] = field(default_factory=dict)
    vehicles_per_depot: Optional[int] = None
    explicit: Optional[Dict[Tuple[int, int], float]] = None
    comment: str = ""

    @property
    def n_customers(self) -> int:
        return len(self.customers)

    def dist(self, i: int, j: int, rounded: bool = False) -> float:
        """Travel time between nodes i and j.

        ``rounded=True`` applies the TSPLIB EUC_2D convention
        (nearest integer), used in the literature for the small sets
        A, B, E, F, M, P. CMT, GWKC, L and the multi-depot sets use
        unrounded Euclidean distances.
        """
        if self.explicit is not None:
            return self.explicit[(i, j)]
        (x1, y1), (x2, y2) = self.coords[i], self.coords[j]
        d = math.hypot(x1 - x2, y1 - y2)
        return float(int(d + 0.5)) if rounded else d


# --------------------------------------------------------------------------
# Instance readers
# --------------------------------------------------------------------------

def _read_text(path: str) -> str:
    with open(path, "r", encoding="latin-1") as fh:
        return fh.read()


def read_vrplib(path: str) -> Instance:
    """CVRPLIB / TSPLIB95 CVRP file (EUC_2D, or EXPLICIT with LOWER_ROW)."""
    header: Dict[str, str] = {}
    sections: Dict[str, List[List[str]]] = {}
    current = None
    for raw in _read_text(path).splitlines():
        line = raw.strip()
        if not line or line == "EOF":
            continue
        if line.endswith("_SECTION"):
            current = line
            sections[current] = []
        elif current is None or (":" in line and line[0].isalpha()):
            key, _, value = line.partition(":")
            header[key.strip().upper()] = value.strip()
            current = None
        else:
            sections[current].append(line.split())

    dim = int(header["DIMENSION"])
    ewt = header.get("EDGE_WEIGHT_TYPE", "EUC_2D")
    depot_ids = [int(r[0]) for r in sections.get("DEPOT_SECTION", []) if int(r[0]) > 0]
    if depot_ids != [1]:
        raise ValueError(f"{path}: expected a single depot with id 1, got {depot_ids}")

    coords = {int(r[0]) - 1: (float(r[1]), float(r[2]))
              for r in sections.get("NODE_COORD_SECTION", [])}
    demand = {int(r[0]) - 1: float(r[1]) for r in sections["DEMAND_SECTION"]}
    if len(demand) != dim:
        raise ValueError(f"{path}: {len(demand)} demands for DIMENSION {dim}")

    explicit = None
    if ewt == "EXPLICIT":
        fmt = header.get("EDGE_WEIGHT_FORMAT", "")
        if fmt != "LOWER_ROW":
            raise ValueError(f"{path}: unsupported EDGE_WEIGHT_FORMAT {fmt!r}")
        vals = [float(v) for r in sections["EDGE_WEIGHT_SECTION"] for v in r]
        if len(vals) != dim * (dim - 1) // 2:
            raise ValueError(f"{path}: wrong number of explicit weights")
        explicit = {(i, i): 0.0 for i in range(dim)}
        k = 0
        for i in range(1, dim):
            for j in range(i):
                explicit[(i, j)] = explicit[(j, i)] = vals[k]
                k += 1
    elif ewt != "EUC_2D":
        raise ValueError(f"{path}: unsupported EDGE_WEIGHT_TYPE {ewt!r}")
    elif len(coords) != dim:
        raise ValueError(f"{path}: {len(coords)} coordinates for DIMENSION {dim}")

    service = float(header["SERVICE_TIME"]) if "SERVICE_TIME" in header else 0.0
    return Instance(
        name=header.get("NAME", os.path.basename(path)),
        fmt="vrplib",
        coords=coords,
        demand=demand,
        customers=list(range(1, dim)),
        depots=[0],
        capacity=float(header["CAPACITY"]),
        duration_limit=float(header["DISTANCE"]) if "DISTANCE" in header else None,
        service_time={i: service for i in range(1, dim)} if service else {},
        explicit=explicit,
        comment=header.get("COMMENT", ""),
    )


def read_cordeau(path: str) -> Instance:
    """Cordeau MDVRP file: ``type m n t``, then t lines ``D Q``, then
    n customer lines ``i x y d q ...`` and t depot lines."""
    rows = [ln.split() for ln in _read_text(path).splitlines() if ln.strip()]
    typ, m, n, t = (int(v) for v in rows[0][:4])
    if typ != 2:
        raise ValueError(f"{path}: not an MDVRP file (type {typ})")
    dq = [(float(r[0]), float(r[1])) for r in rows[1:1 + t]]
    if len(set(dq)) != 1:
        raise ValueError(f"{path}: depots with different D/Q are not supported")
    node_rows = rows[1 + t:1 + t + n + t]
    if len(node_rows) != n + t:
        raise ValueError(f"{path}: expected {n + t} node lines, found {len(node_rows)}")
    coords, demand, service = {}, {}, {}
    for k, r in enumerate(node_rows, start=1):
        if int(r[0]) != k:
            raise ValueError(f"{path}: node ids are not consecutive at {r[0]}")
        coords[k] = (float(r[1]), float(r[2]))
        service[k] = float(r[3])
        demand[k] = float(r[4])
    duration, capacity = dq[0]
    return Instance(
        name=os.path.basename(path),
        fmt="cordeau",
        coords=coords,
        demand=demand,
        customers=list(range(1, n + 1)),
        depots=list(range(n + 1, n + t + 1)),
        capacity=capacity,
        duration_limit=duration if duration > 0 else None,
        service_time={k: s for k, s in service.items() if s},
        vehicles_per_depot=m,
    )


def read_lr(path: str) -> Instance:
    """Lalla-Ruiz & Voss MDCCVRP file: n, m, Q, then n+m coordinate lines
    (customers first, depots last), then n+m demands (0 for depots)."""
    tok = _read_text(path).split()
    n, m, cap = int(tok[0]), int(tok[1]), float(tok[2])
    total = n + m
    if len(tok) != 3 + 3 * total:
        raise ValueError(f"{path}: expected {3 + 3 * total} numbers, found {len(tok)}")
    xy = [float(v) for v in tok[3:3 + 2 * total]]
    dem = [float(v) for v in tok[3 + 2 * total:]]
    coords = {k + 1: (xy[2 * k], xy[2 * k + 1]) for k in range(total)}
    demand = {k + 1: dem[k] for k in range(total)}
    if any(demand[d] != 0 for d in range(n + 1, total + 1)):
        raise ValueError(f"{path}: non-zero demand on a depot line")
    return Instance(
        name=os.path.splitext(os.path.basename(path))[0],
        fmt="lr",
        coords=coords,
        demand=demand,
        customers=list(range(1, n + 1)),
        depots=list(range(n + 1, total + 1)),
        capacity=cap,
    )


def read_instance(path: str, fmt: Optional[str] = None) -> Instance:
    """Read an instance, guessing the format from the path when not given."""
    if fmt is None:
        norm = path.replace("\\", "/").lower()
        if norm.endswith(".vrp"):
            fmt = "vrplib"
        elif "/lr/" in norm:
            fmt = "lr"
        else:
            fmt = "cordeau"
    return {"vrplib": read_vrplib, "cordeau": read_cordeau, "lr": read_lr}[fmt](path)


# --------------------------------------------------------------------------
# Solutions
# --------------------------------------------------------------------------

def read_solution(path: str) -> List[List[int]]:
    """Solution file with one route per line: depot id, then customer ids."""
    routes = []
    for line in _read_text(path).splitlines():
        ids = [int(v) for v in line.split()]
        if ids:
            routes.append(ids)
    return routes


def ccvrp_objective(inst: Instance, routes: Sequence[Sequence[int]],
                    rounded: bool = False, with_service: bool = False) -> float:
    """Sum of arrival times at the customers (the CCVRP objective).

    Each route starts at its first node (the depot) at time 0. The return to
    the depot is not counted. Service times are ignored unless
    ``with_service`` is set (the benchmark conventions ignore them).
    """
    total = 0.0
    for route in routes:
        t = 0.0
        for a, b in zip(route, route[1:]):
            t += inst.dist(a, b, rounded)
            total += t
            if with_service:
                t += inst.service_time.get(b, 0.0)
    return total


def check_solution(inst: Instance, routes: Sequence[Sequence[int]],
                   max_vehicles: Optional[int] = None) -> List[str]:
    """Return a list of feasibility violations (empty when feasible).

    Checks: every route starts at a depot and visits only customers, every
    customer is visited exactly once, capacity, and the fleet size.
    Duration limits are deliberately not checked (ignored in the CCVRP).
    """
    errors: List[str] = []
    depots, customers = set(inst.depots), set(inst.customers)
    seen: Dict[int, int] = {}
    for r, route in enumerate(routes, start=1):
        if route[0] not in depots:
            errors.append(f"route {r}: first node {route[0]} is not a depot")
        load = 0.0
        for c in route[1:]:
            if c not in customers:
                errors.append(f"route {r}: node {c} is not a customer")
                continue
            seen[c] = seen.get(c, 0) + 1
            load += inst.demand[c]
        if load > inst.capacity + 1e-9:
            errors.append(f"route {r}: load {load:g} exceeds capacity {inst.capacity:g}")
    missing = sorted(customers - set(seen))
    repeated = sorted(c for c, k in seen.items() if k > 1)
    if missing:
        errors.append(f"{len(missing)} customers not visited (e.g. {missing[:5]})")
    if repeated:
        errors.append(f"{len(repeated)} customers visited more than once (e.g. {repeated[:5]})")
    used = sum(1 for route in routes if len(route) > 1)
    if max_vehicles is not None and used > max_vehicles:
        errors.append(f"{used} routes used but only {max_vehicles} vehicles allowed")
    return errors
