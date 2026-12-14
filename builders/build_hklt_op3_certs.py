#!/usr/bin/env python3
"""
Exact-Integer Dual Certificate Tree Generator for HKLT Open Problem 3
(5-smooth m = 8 covering systems, L = 2^a * 3^b * 5^c).

Generates all 4 zero-gap exact-integer dual certificate trees under certs/op3/:
  1. cert_a3_inf_inf.json  : (3, inf, inf), M=120  (7 nodes,   4 leaves)
  2. cert_inf_b2_c2.json   : (inf, 2, 2),   M=360  (153 nodes, 136 leaves)
  3. cert_4_4_2.json       : (4, 4, 2),     M=360  (407 nodes, 377 leaves)
  4. cert_inf_inf_c1.json  : (inf, inf, 1), M=360  (809 nodes, 755 leaves)

Requirements: numpy, scipy
"""
from fractions import Fraction
from multiprocessing import Pool
import json
import os
import time

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix, eye, hstack, lil_matrix, vstack

OUT_DIR = "certs/op3"
os.makedirs(OUT_DIR, exist_ok=True)


def geom_sum(p, lo, hi):
    if hi is None:
        return Fraction(1, p**lo) * Fraction(p, p - 1)
    return sum(Fraction(1, p**e) for e in range(lo, hi + 1))


def compute_caps(A, B, C, a0, b0, c0, fixed_mods):
    M = (2**a0) * (3**b0) * (5**c0)
    fset = set(fixed_mods)
    caps = {}
    for i in range(a0 + 1):
        for j in range(b0 + 1):
            for k in range(c0 + 1):
                g = (2**i) * (3**j) * (5**k)
                s2 = Fraction(1, 2**i) if i < a0 else geom_sum(2, a0, A)
                s3 = Fraction(1, 3**j) if j < b0 else geom_sum(3, b0, B)
                s5 = Fraction(1, 5**k) if k < c0 else geom_sum(5, c0, C)
                total_inv_d = s2 * s3 * s5 - Fraction(1, g)
                if g >= 8 and g not in fset:
                    total_inv_d += Fraction(1, g)
                if total_inv_d > 0:
                    caps[g] = total_inv_d * g
    return M, caps


def verify_exact_weights(caps, w_dict):
    rhs = sum(w_dict.values())
    if rhs <= 0:
        return False
    lhs = Fraction(0)
    for g, Cg in caps.items():
        buckets = {}
        for x, wx in w_dict.items():
            if wx < 0:
                return False
            r = x % g
            buckets[r] = buckets.get(r, 0) + wx
        Wg = max(buckets.values()) if buckets else 0
        lhs += Cg * Wg
    return lhs < rhs


def mw_find_weights(caps, cap_gs, cap_vals_f, uncov_idx, max_iter=80):
    k = len(uncov_idx)
    if k == 0:
        return None
    w_int = {int(x): 1 for x in uncov_idx}
    if verify_exact_weights(caps, w_int):
        return w_int
    mods_rem = [uncov_idx % g for g in cap_gs]
    w = np.ones(k, dtype=np.float64)
    for it in range(max_iter):
        lhs_f = 0.0
        grad = np.full(k, -1.0)
        for idx_g, g in enumerate(cap_gs):
            rem = mods_rem[idx_g]
            sums = np.bincount(rem, weights=w, minlength=g)
            rg = int(np.argmax(sums))
            Wg = sums[rg]
            Cg = cap_vals_f[idx_g]
            lhs_f += Cg * Wg
            grad[rem == rg] += Cg
        rhs_f = float(np.sum(w))
        if lhs_f < rhs_f * (1.0 - 1e-6):
            mx = float(np.max(w))
            for scale in (1000, 10000, 100000):
                w_dict = {
                    int(uncov_idx[i]): int(round(w[i] / mx * scale))
                    for i in range(k)
                    if int(round(w[i] / mx * scale)) > 0
                }
                if verify_exact_weights(caps, w_dict):
                    return w_dict
        eta = 0.25 / (1.0 + 0.02 * it)
        w *= np.exp(-eta * grad)
        s = np.sum(w)
        if s > 0:
            w /= s
    return None


def build_dual_lp_data(M, caps):
    cap_gs = sorted(caps.keys())
    cap_vals_f = [float(caps[g]) for g in cap_gs]
    y_start = {}
    n_y = 0
    for g in cap_gs:
        y_start[g] = n_y
        n_y += g
    n_caps = len(cap_gs)
    A_caps = lil_matrix((n_caps, n_y), dtype=float)
    b_caps = np.zeros(n_caps)
    for idx, g in enumerate(cap_gs):
        for r in range(g):
            A_caps[idx, y_start[g] + r] = 1.0
        b_caps[idx] = float(caps[g])
    A_cov = lil_matrix((M, n_y), dtype=float)
    for x in range(M):
        for g in cap_gs:
            A_cov[x, y_start[g] + (x % g)] = -1.0
    return cap_gs, cap_vals_f, A_caps.tocsc(), b_caps, A_cov.tocsr(), n_y


def try_certify_leaf(caps, cap_gs, cap_vals_f, A_caps, b_caps, A_cov, n_y, uncov_idx):
    w = mw_find_weights(caps, cap_gs, cap_vals_f, uncov_idx, max_iter=60)
    if w is not None:
        return w
    k = len(uncov_idx)
    if k == 0:
        return None
    A_f = vstack([A_caps, A_cov[uncov_idx]], format="csc")
    b_f = np.concatenate([b_caps, -np.ones(k)])
    res_f = linprog(c=np.zeros(n_y), A_ub=A_f, b_ub=b_f, bounds=(0, None), method="highs-ds")
    if res_f.success:
        return None
    w = mw_find_weights(caps, cap_gs, cap_vals_f, uncov_idx, max_iter=300)
    if w is not None:
        return w
    zeros_blk = csc_matrix((A_caps.shape[0], k))
    neg_I = -eye(k, format="csc")
    A_ub = vstack(
        [hstack([A_caps, zeros_blk], format="csc"), hstack([A_cov[uncov_idx], neg_I], format="csc")],
        format="csc",
    )
    b_ub = np.concatenate([b_caps, -np.ones(k)])
    c = np.concatenate([np.zeros(n_y), np.ones(k)])
    res = linprog(c=c, A_ub=A_ub, b_ub=b_ub, bounds=(0, None), method="highs-ds")
    if not res.success or res.fun <= 1e-9:
        return None
    duals = np.maximum(-res.ineqlin.marginals[len(cap_gs):], 0.0)
    mx = np.max(duals)
    if mx <= 0:
        return None
    for scale in (1000, 10000, 100000, 1000000):
        w_dict = {
            int(uncov_idx[i]): int(round(duals[i] / mx * scale))
            for i in range(k)
            if int(round(duals[i] / mx * scale)) > 0
        }
        if verify_exact_weights(caps, w_dict):
            return w_dict
    return None


def solve_m120(name, A, B, C, branch_mods, out_json):
    t0 = time.time()
    a0, b0, c0, M = 3, 1, 1, 120
    allowed = {d: list(range(d)) for d in branch_mods}
    allowed[8] = [0]
    allowed[15] = [0]
    allowed[10] = [r for r in range(10) if r % 5 in (0, 1)]

    xs = np.arange(M)
    cov_masks = {(d, r): (xs % d == r) for d in branch_mods for r in allowed[d]}
    depth_data = []
    for dp in range(len(branch_mods) + 1):
        _, caps = compute_caps(A, B, C, a0, b0, c0, branch_mods[:dp])
        depth_data.append((caps,) + build_dual_lp_data(M, caps))

    nodes = 0
    leaves = 0
    failed = False

    def dfs(depth, uncov_mask):
        nonlocal nodes, leaves, failed
        if failed:
            return None
        nodes += 1
        if depth >= 3:
            caps, cap_gs, cap_vals_f, Ac, bc, Acov, ny = depth_data[depth]
            w_dict = try_certify_leaf(caps, cap_gs, cap_vals_f, Ac, bc, Acov, ny, np.where(uncov_mask)[0])
            if w_dict is not None:
                leaves += 1
                return {"type": "leaf", "w": w_dict}
            if depth == len(branch_mods):
                failed = True
                return None
        d = branch_mods[depth]
        children = {}
        for r in allowed[d]:
            ch = dfs(depth + 1, uncov_mask & ~cov_masks[(d, r)])
            if failed:
                return None
            children[str(r)] = ch
        return {"type": "branch", "d": d, "children": children}

    tree = dfs(0, np.ones(M, dtype=bool))
    assert not failed, f"{name} failed to certify"
    cert = {
        "name": name, "A": A, "B": B, "C": C,
        "a0": a0, "b0": b0, "c0": c0, "M": M,
        "branch_mods": branch_mods, "nodes": nodes, "leaves": leaves, "tree": tree,
    }
    with open(out_json, "w") as f:
        json.dump(cert, f, separators=(",", ":"))
    print(f"GENERATED {out_json}: nodes={nodes}, leaves={leaves}, time={time.time() - t0:.2f}s", flush=True)


def _solve_m360_r10(args):
    A, B, C, branch_mods, r10 = args
    a0, b0, c0, M = 3, 2, 1, 360
    allowed = {d: list(range(d)) for d in branch_mods}
    allowed[8] = [0]
    allowed[9] = [0]
    allowed[10] = [r10]
    allowed[12] = [r for r in range(12) if r % 3 in (0, 1)]
    allowed[15] = [r for r in range(15) if r % 5 in (0, 1)]

    xs = np.arange(M)
    cov_masks = {(d, r): (xs % d == r) for d in branch_mods for r in allowed[d]}
    depth_data = []
    for dp in range(len(branch_mods) + 1):
        _, caps = compute_caps(A, B, C, a0, b0, c0, branch_mods[:dp])
        depth_data.append((caps,) + build_dual_lp_data(M, caps))

    nodes = 0
    leaves = 0
    failed = False

    def dfs(depth, uncov_mask):
        nonlocal nodes, leaves, failed
        if failed:
            return None
        nodes += 1
        if depth >= 3:
            caps, cap_gs, cap_vals_f, Ac, bc, Acov, ny = depth_data[depth]
            w_dict = try_certify_leaf(caps, cap_gs, cap_vals_f, Ac, bc, Acov, ny, np.where(uncov_mask)[0])
            if w_dict is not None:
                leaves += 1
                return {"type": "leaf", "w": w_dict}
            if depth == len(branch_mods):
                failed = True
                return None
        d = branch_mods[depth]
        children = {}
        for r in allowed[d]:
            ch = dfs(depth + 1, uncov_mask & ~cov_masks[(d, r)])
            if failed:
                return None
            children[str(r)] = ch
        return {"type": "branch", "d": d, "children": children}

    init_mask = (~cov_masks[(8, 0)]) & (~cov_masks[(9, 0)]) & (~cov_masks[(10, r10)])
    subtree = dfs(3, init_mask)
    return r10, failed, nodes, leaves, subtree


def solve_m360(name, A, B, C, branch_mods, out_json):
    t0 = time.time()
    with Pool(2) as pool:
        results = pool.map(_solve_m360_r10, [(A, B, C, branch_mods, 0), (A, B, C, branch_mods, 5)])
    assert not any(r[1] for r in results), f"{name} failed to certify"
    tree = {
        "type": "branch", "d": 8, "children": {
            "0": {
                "type": "branch", "d": 9, "children": {
                    "0": {
                        "type": "branch", "d": 10, "children": {str(r[0]): r[4] for r in results}
                    }
                }
            }
        }
    }
    tot_nodes = 3 + sum(r[2] for r in results)
    tot_leaves = sum(r[3] for r in results)
    cert = {
        "name": name, "A": A, "B": B, "C": C,
        "a0": 3, "b0": 2, "c0": 1, "M": 360,
        "branch_mods": branch_mods, "nodes": tot_nodes, "leaves": tot_leaves, "tree": tree,
    }
    with open(out_json, "w") as f:
        json.dump(cert, f, separators=(",", ":"))
    print(f"GENERATED {out_json}: nodes={tot_nodes}, leaves={tot_leaves}, time={time.time() - t0:.2f}s", flush=True)


if __name__ == "__main__":
    solve_m120("a=3_b=inf_c=inf", 3, None, None, [8, 15, 10, 12, 20, 24], f"{OUT_DIR}/cert_a3_inf_inf.json")
    solve_m360("a=inf_b=2_c=2", None, 2, 2, [8, 9, 10, 12, 15, 18, 20, 24, 30], f"{OUT_DIR}/cert_inf_b2_c2.json")
    solve_m360("4_4_2", 4, 4, 2, [8, 9, 10, 12, 15, 18, 20, 24, 30], f"{OUT_DIR}/cert_4_4_2.json")
    solve_m360("a=inf_b=inf_c=1", None, None, 1, [8, 9, 10, 12, 15, 18, 20, 24, 30], f"{OUT_DIR}/cert_inf_inf_c1.json")
