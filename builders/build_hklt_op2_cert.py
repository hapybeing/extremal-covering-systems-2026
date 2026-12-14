#!/usr/bin/env python3
"""
Exact-Integer Dual Certificate Tree Generator for HKLT Open Problem 2
(arXiv:2605.18644v1): For all integers a >= 1, no distinct covering system
exists with minimum modulus m = 6 and LCM L = 2^a * 3^2 * 5.

Generates 24 exact-integer dual certificate trees under certs/op2/
covering all CRT-reduced root pairs (r6, r12) in {0,1,3,4} x {0,1,4,5,8,9}.

Requirements: ortools
"""
import os
import time
import json
from math import gcd, lcm
from fractions import Fraction
from multiprocessing import Pool
from ortools.linear_solver import pywraplp

D180 = [6, 9, 10, 12, 15, 18, 20, 30, 36, 45, 60, 90, 180]
D45 = [1, 3, 5, 9, 15, 45]
OUT_DIR = "certs/op2"
os.makedirs(OUT_DIR, exist_ok=True)


def verify_subset_certificate(allowed, W):
    sum_W = sum(W)
    if sum_W == 0:
        return False
    sum_M = 0
    for m in D180:
        mx = 0
        for r in allowed[m]:
            s = 0
            for x in range(r, 180, m):
                s += W[x]
            if s > mx:
                mx = s
        sum_M += mx
    sum_lam = 0
    for d in D45:
        mx = 0
        for u in range(4):
            buckets = [0] * d
            for x in range(u, 180, 4):
                if W[x]:
                    buckets[x % d] += W[x]
            m_u = max(buckets)
            if m_u > mx:
                mx = m_u
        sum_lam += mx
    return sum_W >= sum_M + sum_lam and sum_lam > 0


class ExactCertBuilder:
    def __init__(self, label=""):
        self.label = label
        self.solver = pywraplp.Solver.CreateSolver("GLOP")
        assert self.solver is not None
        self.x_vars = {}
        for m in D180:
            for r in range(m):
                self.x_vars[(m, r)] = self.solver.NumVar(0.0, 1.0, f"x_{m}_{r}")
        self.z_vars = {}
        for d in D45:
            for u in range(4):
                for r in range(d):
                    self.z_vars[(d, u, r)] = self.solver.NumVar(
                        0.0, self.solver.infinity(), f"z_{d}_{u}_{r}"
                    )
        self.t_var = self.solver.NumVar(0.0, self.solver.infinity(), "t")
        for m in D180:
            ct = self.solver.Constraint(1.0, 1.0)
            for r in range(m):
                ct.SetCoefficient(self.x_vars[(m, r)], 1.0)
        self.cov_cts = []
        for x in range(180):
            ct = self.solver.Constraint(1.0, self.solver.infinity())
            for m in D180:
                ct.SetCoefficient(self.x_vars[(m, x % m)], 1.0)
            u = x % 4
            for d in D45:
                ct.SetCoefficient(self.z_vars[(d, u, x % d)], 1.0)
            self.cov_cts.append(ct)
        for d in D45:
            ct = self.solver.Constraint(-self.solver.infinity(), 0.0)
            for u in range(4):
                for r in range(d):
                    ct.SetCoefficient(self.z_vars[(d, u, r)], 1.0)
            ct.SetCoefficient(self.t_var, -1.0)
        self.obj = self.solver.Objective()
        self.obj.SetCoefficient(self.t_var, 1.0)
        self.obj.SetMinimization()
        self.nodes = 0
        self.leaves = 0
        self.t0 = time.time()

    def set_bounds(self, allowed):
        for m in D180:
            am = allowed[m]
            if len(am) == 1:
                r0 = next(iter(am))
                for r in range(m):
                    v = self.x_vars[(m, r)]
                    v.SetBounds(1.0, 1.0) if r == r0 else v.SetBounds(0.0, 0.0)
            else:
                for r in range(m):
                    v = self.x_vars[(m, r)]
                    v.SetBounds(0.0, 1.0) if r in am else v.SetBounds(0.0, 0.0)

    def solve_lp_only(self, allowed):
        self.set_bounds(allowed)
        status = self.solver.Solve()
        assert status == pywraplp.Solver.OPTIMAL
        return self.obj.Value()

    def solve_node(self, allowed):
        self.set_bounds(allowed)
        status = self.solver.Solve()
        assert status == pywraplp.Solver.OPTIMAL
        t_val = self.obj.Value()
        if t_val >= 1.0 - 1e-9:
            w_float = [max(0.0, self.cov_cts[x].dual_value()) for x in range(180)]
            for max_den in [10, 60, 360, 1000, 10000, 100000, 1000000]:
                fracs = [
                    Fraction(v).limit_denominator(max_den) if v > 1e-12 else Fraction(0)
                    for v in w_float
                ]
                L_den = 1
                for f in fracs:
                    L_den = lcm(L_den, f.denominator)
                W = [int(fracs[x] * L_den) for x in range(180)]
                g = 0
                for v in W:
                    if v:
                        g = gcd(g, v)
                if g > 1:
                    W = [v // g for v in W]
                if verify_subset_certificate(allowed, W):
                    return t_val, W, None
            return t_val, "NEEDS_EXACT_RATIONAL", None
        x_sol = {
            (m, r): self.x_vars[(m, r)].solution_value()
            for m in D180
            for r in allowed[m]
        }
        return t_val, None, x_sol

    def choose_branch(self, allowed, x_sol, depth):
        cands = []
        for m in D180:
            if len(allowed[m]) <= 1:
                continue
            vals = [(x_sol[(m, r)], r) for r in allowed[m]]
            vals.sort(reverse=True)
            max_v = vals[0][0]
            if max_v >= 1.0 - 1e-6:
                continue
            A1, A2 = set(), set()
            s1, s2 = 0.0, 0.0
            for v, r in vals:
                if s1 <= s2:
                    A1.add(r)
                    s1 += v
                else:
                    A2.add(r)
                    s2 += v
            if not A1 or not A2:
                lst = sorted(allowed[m])
                mid = len(lst) // 2
                A1, A2 = set(lst[:mid]), set(lst[mid:])
            prio = (1.0 - max_v) / (m ** 0.5)
            cands.append((prio, m, A1, A2))
        if not cands:
            return None
        cands.sort(reverse=True)
        if depth <= 5 and len(cands) > 1:
            best_cand = None
            best_score = -1.0
            for _, m, A1, A2 in cands[:3]:
                orig = allowed[m]
                allowed[m] = A1
                t1 = min(1.0, self.solve_lp_only(allowed))
                allowed[m] = A2
                t2 = min(1.0, self.solve_lp_only(allowed))
                allowed[m] = orig
                score = 10.0 * min(t1, t2) + max(t1, t2)
                if score > best_score:
                    best_score = score
                    best_cand = (m, A1, A2)
            return best_cand
        return cands[0][1], cands[0][2], cands[0][3]

    def build_tree(self, allowed, depth=0):
        self.nodes += 1
        t_val, W, x_sol = self.solve_node(allowed)
        if W == "NEEDS_EXACT_RATIONAL":
            raise RuntimeError(f"Exact rational needed at t_val={t_val}")
        if W is not None:
            self.leaves += 1
            nz = [[x, W[x]] for x in range(180) if W[x] > 0]
            return {"type": "leaf", "W": nz}
        br = self.choose_branch(allowed, x_sol, depth)
        if br is None:
            raise RuntimeError(f"INTEGER COUNTEREXAMPLE FOUND! t_val={t_val}")
        m, A1, A2 = br
        orig = allowed[m]
        allowed[m] = A1
        c1 = self.build_tree(allowed, depth + 1)
        allowed[m] = A2
        c2 = self.build_tree(allowed, depth + 1)
        allowed[m] = orig
        return {
            "type": "branch",
            "m": m,
            "A1": sorted(A1),
            "A2": sorted(A2),
            "c1": c1,
            "c2": c2,
        }


def solve_root_pair(args):
    r6, r12 = args
    fname = f"{OUT_DIR}/branch_{r6}_{r12}.json"
    if os.path.exists(fname):
        with open(fname) as f:
            d = json.load(f)
        return (r6, r12, d["nodes"], d["leaves"], 0.0)
    t0 = time.time()
    builder = ExactCertBuilder(label=f"{r6},{r12}")
    allowed = {m: set(range(m)) for m in D180}
    allowed[9] = {0}
    allowed[10] = {0}
    allowed[6] = {r6}
    allowed[12] = {r12}
    tree = builder.build_tree(allowed)
    dt = time.time() - t0
    with open(fname, "w") as f:
        json.dump(
            {
                "r6": r6,
                "r12": r12,
                "nodes": builder.nodes,
                "leaves": builder.leaves,
                "tree": tree,
            },
            f,
            separators=(",", ":"),
        )
    print(
        f"DONE (r6={r6}, r12={r12}): nodes={builder.nodes:5d}, "
        f"leaves={builder.leaves:5d}, time={dt:6.2f}s",
        flush=True,
    )
    return (r6, r12, builder.nodes, builder.leaves, dt)


if __name__ == "__main__":
    t_all = time.time()
    pairs = [(r6, r12) for r6 in [0, 1, 3, 4] for r12 in [0, 1, 4, 5, 8, 9]]
    n_workers = min(4, os.cpu_count() or 2)
    with Pool(n_workers) as pool:
        results = pool.map(solve_root_pair, pairs)
    total_nodes = sum(r[2] for r in results)
    total_leaves = sum(r[3] for r in results)
    print(
        f"ALL 24 BRANCHES PROVEN IN {time.time()-t_all:.2f}s! "
        f"Total nodes={total_nodes}, total leaves={total_leaves}"
    )
