#!/usr/bin/env python3
"""
ZERO-DEPENDENCY, PURE-INTEGER / EXACT-RATIONAL INDEPENDENT VERIFIER
for all six theorems of:

  Gaurang Kumar, "Extremal Covering Systems: Sharp Density Bounds,
  Exact Impossibility Certificates, and Record-Breaking Constructions" (2026).

Uses ONLY Python standard library modules (fractions, json, math, os, time).
ZERO floating-point arithmetic in any assertion. ZERO external solvers.
"""
from fractions import Fraction
import json
import math
import os
import time


# ============================================================================
# DATA: VERIFIED CONGRUENCE SYSTEMS
# ============================================================================

KLEIN_M6_M150 = [
    (5, 6), (0, 7), (2, 8), (0, 9), (4, 10), (7, 12), (2, 14), (1, 15),
    (6, 16), (3, 18), (0, 20), (3, 21), (13, 24), (2, 25), (6, 27), (12, 28),
    (26, 30), (17, 32), (18, 35), (15, 36), (30, 40), (38, 42), (6, 45), (25, 48),
    (32, 50), (15, 54), (22, 56), (52, 60), (48, 63), (48, 70), (17, 75), (62, 80),
    (36, 84), (42, 90), (1, 96), (12, 100), (73, 105), (105, 108), (110, 112),
    (102, 126), (8, 140), (122, 150),
]

HKLT_OP3_732 = [
    (3, 8), (5, 9), (8, 10), (9, 12), (10, 15), (7, 16), (2, 18), (16, 20),
    (1, 24), (24, 25), (26, 27), (0, 30), (31, 32), (29, 36), (6, 40), (22, 45),
    (13, 48), (34, 50), (8, 54), (12, 60), (47, 64), (61, 72), (19, 75), (26, 80),
    (82, 90), (66, 96), (4, 100), (89, 108), (102, 120), (79, 128), (17, 135), (37, 144),
    (64, 150), (146, 160), (52, 180), (79, 192), (54, 200), (17, 216), (39, 225), (42, 240),
    (260, 270), (229, 288), (144, 300), (242, 320), (142, 360), (15, 384), (154, 400), (341, 432),
    (114, 450), (226, 480), (125, 540), (85, 576), (294, 600), (82, 640), (44, 675), (682, 720),
    (754, 800), (85, 864), (864, 900), (373, 960), (341, 1080), (911, 1152), (1194, 1200), (314, 1350),
    (322, 1440), (1394, 1600), (719, 1728), (414, 1800), (402, 1920), (1853, 2160), (1954, 2400), (1529, 2700),
    (2101, 2880), (1714, 3200), (143, 3456), (3114, 3600), (1826, 4320), (594, 4800), (5309, 5400), (1042, 5760),
    (3554, 7200), (3829, 8640), (8629, 9600), (989, 10800), (12114, 14400), (15349, 17280), (2389, 21600),
    (19314, 28800), (6709, 43200),
]

HKLT_OP3_642 = [
    (3, 8), (5, 9), (0, 10), (9, 12), (7, 15), (7, 16), (2, 18), (6, 20),
    (13, 24), (24, 25), (26, 27), (12, 30), (31, 32), (29, 36), (36, 40), (28, 45),
    (25, 48), (34, 50), (8, 54), (18, 60), (47, 64), (1, 72), (19, 75), (16, 80),
    (17, 81), (88, 90), (15, 96), (14, 100), (89, 108), (108, 120), (13, 135), (97, 144),
    (4, 150), (56, 160), (71, 162), (58, 180), (79, 192), (64, 200), (112, 216), (54, 225),
    (48, 240), (152, 270), (193, 288), (294, 300), (136, 320), (125, 324), (48, 360), (164, 400),
    (44, 405), (193, 432), (354, 450), (136, 480), (508, 540), (335, 576), (144, 600), (368, 648),
    (654, 675), (168, 720), (644, 800), (638, 810), (49, 864), (444, 900), (936, 960), (868, 1080),
    (1164, 1200), (337, 1296), (1104, 1350), (648, 1440), (1564, 1600), (1178, 1620), (143, 1728), (1044, 1800),
    (1529, 2025), (2088, 2160), (364, 2400), (1201, 2592), (1554, 2700), (2808, 2880), (1988, 3240), (1644, 3600),
    (2744, 4050), (1368, 4320), (3964, 4800), (4175, 5184), (2904, 5400), (2065, 6480), (3444, 7200), (4364, 8100),
    (7128, 8640), (5604, 10800), (9841, 12960), (11004, 14400), (13729, 16200), (204, 21600), (11816, 25920),
    (20209, 32400), (32604, 43200), (59089, 64800),
]

ZHANG_M11_L1663200 = [
    (10, 11), (1, 12), (2, 14), (6, 15), (7, 16), (11, 18), (18, 20), (17, 21),
    (2, 22), (19, 24), (15, 25), (26, 27), (8, 28), (3, 30), (31, 32), (18, 33),
    (34, 35), (5, 36), (22, 40), (32, 42), (12, 44), (12, 45), (10, 48), (10, 50),
    (35, 54), (39, 55), (12, 56), (9, 60), (60, 63), (22, 66), (62, 70), (59, 72),
    (0, 75), (70, 77), (2, 80), (52, 84), (16, 88), (27, 90), (79, 96), (0, 99),
    (30, 100), (41, 105), (17, 108), (14, 110), (96, 112), (46, 120), (56, 126), (40, 132),
    (42, 135), (48, 140), (95, 144), (135, 150), (42, 154), (114, 160), (159, 165), (4, 168),
    (20, 175), (168, 176), (99, 180), (98, 189), (66, 198), (70, 200), (26, 210), (179, 216),
    (34, 220), (40, 224), (30, 225), (213, 231), (226, 240), (140, 252), (184, 264), (267, 270),
    (245, 275), (134, 280), (195, 288), (33, 297), (45, 300), (28, 308), (228, 315), (174, 330),
    (218, 336), (300, 350), (152, 352), (219, 360), (224, 378), (334, 385), (360, 396), (370, 400),
    (386, 420), (287, 432), (294, 440), (405, 450), (322, 462), (399, 480), (429, 495), (266, 504),
    (50, 525), (136, 528), (357, 540), (362, 560), (492, 594), (195, 600), (588, 616), (522, 630),
    (214, 660), (152, 672), (555, 675), (171, 693), (580, 700), (699, 720), (24, 756), (4, 770),
    (36, 792), (495, 800), (270, 825), (76, 840), (303, 864), (608, 880), (105, 900), (448, 924),
    (528, 945), (624, 990), (592, 1008), (950, 1050), (952, 1056), (627, 1080), (834, 1120), (194, 1155),
    (888, 1188), (850, 1200), (592, 1232), (948, 1260), (1294, 1320), (105, 1350), (108, 1386), (1370, 1400),
    (339, 1440), (1284, 1485), (276, 1512), (614, 1540), (1530, 1575), (954, 1584), (720, 1650), (496, 1680),
    (514, 1760), (1150, 1800), (424, 1848), (648, 1890), (620, 1925), (1094, 1980), (666, 2016), (1617, 2079),
    (1450, 2100), (1482, 2160), (1934, 2200), (1034, 2310), (1482, 2376), (550, 2400), (2440, 2464), (1020, 2475),
    (1526, 2520), (1954, 2640), (2355, 2700), (168, 2772), (350, 2800), (528, 2970), (2544, 3024), (1214, 3080),
    (550, 3150), (256, 3168), (394, 3300), (1002, 3360), (1218, 3465), (3550, 3600), (928, 3696), (3168, 3780),
    (3364, 3850), (374, 3960), (3066, 4158), (2350, 4200), (762, 4320), (4170, 4400), (4394, 4620), (1095, 4725),
    (600, 4752), (570, 4950), (3402, 5040), (3496, 5280), (4550, 5400), (1116, 5544), (2754, 5600), (4189, 5775),
    (2448, 5940), (2922, 6048), (2714, 6160), (5050, 6300), (1054, 6600), (2478, 6930), (1750, 7200), (6648, 7392),
    (3795, 7425), (1908, 7560), (5674, 7700), (432, 7920), (3372, 8316), (5370, 8400), (834, 8800), (6714, 9240),
    (7700, 9450), (6072, 9504), (5580, 9900), (6282, 10080), (2853, 10395), (8150, 10800), (3952, 11088), (724, 11550),
    (6282, 11880), (776, 12320), (5950, 12600), (9048, 13200), (10094, 13860), (5082, 15120), (14768, 15400), (7992, 15840),
    (1032, 16632), (16728, 16800), (11295, 17325), (8914, 18480), (2670, 18900), (13212, 20790), (11344, 22176), (1054, 23100),
    (19608, 26400), (19050, 27720), (19080, 29700), (1242, 30240), (30168, 33264), (12570, 34650), (16728, 36960), (2502, 41580),
    (11688, 46200), (24282, 47520), (11322, 55440), (38880, 59400),
]

HKLT_OP2_ERRATUM_360 = [
    (5, 6), (0, 8), (0, 9), (6, 10), (1, 12), (10, 15), (15, 18), (2, 20),
    (20, 24), (4, 30), (31, 36), (18, 40), (30, 45), (14, 60), (7, 72),
    (21, 90), (28, 120), (114, 180), (150, 360),
]


def verify_covering_system(name, congs, expected_min_d, expected_max_d, expected_L):
    t0 = time.time()
    mods = [d for _, d in congs]
    assert len(mods) == len(set(mods)), f"{name}: duplicate moduli"
    assert min(mods) == expected_min_d, f"{name}: min modulus mismatch"
    assert max(mods) == expected_max_d, f"{name}: max modulus mismatch"
    L = 1
    for d in mods:
        L = math.lcm(L, d)
    assert L == expected_L, f"{name}: LCM {L} != {expected_L}"
    counts = bytearray(L)
    for r, d in congs:
        assert 0 <= r < d, f"{name}: residue out of range ({r}, {d})"
        for x in range(r, L, d):
            if counts[x] < 255:
                counts[x] += 1
    uncovered = counts.count(0)
    assert uncovered == 0, f"{name}: {uncovered} uncovered residues mod {L}"
    irred = 0
    for r, d in congs:
        unique_hits = False
        for x in range(r, L, d):
            if counts[x] == 1:
                unique_hits = True
                break
        assert unique_hits, f"{name}: congruence ({r}, {d}) is redundant!"
        irred += 1
    rec_sum = sum(Fraction(1, d) for d in mods)
    print(
        f"  PASS [{name}]: {len(congs)} congruences, m={expected_min_d}, M={expected_max_d:,}, "
        f"L={L:,}, 0 uncovered, {irred}/{len(congs)} irredundant, sum(1/d)={rec_sum} ({time.time()-t0:.2f}s)"
    )


def verify_theorem_1():
    print("\n=== THEOREM 1: HKLT Open Problem 4 (Corollaries & Sharp Counterexamples) ===")

    def q_all_primes(primes):
        k = len(primes)
        S = {}
        for mask in range(1, 1 << k):
            val = Fraction(1, 1)
            for i in range(k):
                if mask & (1 << i):
                    val *= Fraction(1, primes[i] - 1)
            S[mask] = val
        total = Fraction(0, 1)

        def rec_all(avail_mask, prod, sign):
            nonlocal total
            if avail_mask == 0:
                total += sign * prod
                return
            lsb = avail_mask & -avail_mask
            rec_all(avail_mask ^ lsb, prod, sign)
            sub = avail_mask
            while sub:
                if sub & lsb:
                    rec_all(avail_mask ^ sub, prod * S[sub], -sign)
                sub = (sub - 1) & avail_mask

        rec_all((1 << k) - 1, Fraction(1, 1), 1)
        return total

    assert q_all_primes([3]) == Fraction(1, 2)
    assert q_all_primes([3, 5]) == Fraction(1, 4)
    assert q_all_primes([3, 5, 7]) == Fraction(5, 48)
    assert q_all_primes([3, 5, 7, 11]) == Fraction(1, 32)
    print("  PASS [Corollary 1]: q_all({3})=1/2, {3,5}=1/4, {3,5,7}=5/48, {3,5,7,11}=1/32 > 0")

    s_even = sum(Fraction(1, d) for d in (3, 5, 7, 9, 11, 13))
    s_odd = sum(Fraction(1, d) for d in (5, 7, 11, 13, 17, 19, 23))
    s_odd6 = Fraction(5, 4) * Fraction(7, 6) * Fraction(11, 10) * Fraction(13, 12) * Fraction(17, 16) - 1
    assert s_even == Fraction(43024, 45045) and s_even < 1
    assert s_odd == Fraction(24749279, 37182145) and s_odd < 1
    assert s_odd6 == Fraction(7801, 9216) and s_odd6 < 1
    print(f"  PASS [Corollaries 3 & 4]: {s_even} < 1, {s_odd} < 1, {s_odd6} < 1")

    def check_counterexample(label, A, p, B0):
        A0 = [2**a for a in range(1, A + 1)] + [2 * p]
        M = A0 + B0
        assert len(M) == len(set(M)), f"{label}: duplicate moduli"
        for m in B0:
            assert m % 2 == 1 and (m % 3 == 0 or m % 5 == 0) and math.gcd(m, 2 * p) == 1
        assert 3 in B0 and 5 in B0
        x_A = sum(Fraction(1, m) for m in A0)
        C1_B = sum(Fraction(1, m) for m in B0)
        C2_B = Fraction(0, 1)
        for i in range(len(B0)):
            for j in range(i + 1, len(B0)):
                if math.gcd(B0[i], B0[j]) == 1:
                    C2_B += Fraction(1, B0[i] * B0[j])
        for i in range(len(B0)):
            for j in range(i + 1, len(B0)):
                if math.gcd(B0[i], B0[j]) == 1:
                    for k in range(j + 1, len(B0)):
                        assert not (math.gcd(B0[i], B0[k]) == 1 and math.gcd(B0[j], B0[k]) == 1)
        q_B0 = 1 - C1_B + C2_B
        one_minus_B3 = (1 - x_A) * q_B0
        assert one_minus_B3 > 0

        P_A = (2**A) * p
        cov_A = bytearray(P_A)
        for a in range(1, A + 1):
            d = 2**a
            r = (2**(a - 1) - 1) % d
            for x in range(r, P_A, d):
                cov_A[x] = 1
        d_p = 2 * p
        r_p = 2 * p - 1
        for x in range(r_p, P_A, d_p):
            cov_A[x] = 1
        u_A = Fraction(cov_A.count(0), P_A)
        assert u_A == Fraction(p - 1, (2**A) * p)
        assert math.gcd(P_A, 15) == 1
        u_C = u_A * Fraction(8, 15)
        violation = one_minus_B3 - u_C
        assert violation > 0, f"{label}: no violation!"
        print(
            f"  PASS [{label}]: |M|={len(M)} ({len(A0)}+{len(B0)}), "
            f"u(C)={u_C}, 1-B3={float(one_minus_B3):.6e}, violation=+{float(violation):.6e}"
        )

    smooth_primes = [3, 5, 7, 11, 13, 17]
    B0_8p = []
    for n in range(3, 3001):
        t = n
        for q in smooth_primes:
            while t % q == 0:
                t //= q
        if t == 1 and (n % 3 == 0 or n % 5 == 0):
            B0_8p.append(n)
    assert len(B0_8p) == 127
    check_counterexample("8-Prime Record (omega(L)=8)", 12, 19, B0_8p)

    B0_60 = [
        3, 5, 9, 15, 21, 25, 27, 33, 35, 39, 45, 51, 55, 57, 63, 65, 69, 75,
        81, 87, 93, 99, 105, 111, 117, 123, 129, 135, 141, 147, 153, 159, 165,
        171, 177, 183, 189, 195, 201, 207, 213, 225, 231, 255, 285,
    ]
    assert len(B0_60) == 45
    check_counterexample("60-Modulus Record (|M|=60)", 14, 73, B0_60)


def verify_theorem_2():
    print("\n=== THEOREM 2: HKLT Open Problem 2 (m=6, L=2^a * 3^2 * 5 for all a >= 1) ===")
    D180 = [6, 9, 10, 12, 15, 18, 20, 30, 36, 45, 60, 90, 180]
    D45 = [1, 3, 5, 9, 15, 45]

    for a, exp_s in [(0, Fraction(1, 5)), (1, Fraction(17, 30)), (2, Fraction(3, 4))]:
        L = (2**a) * 45
        divs = [d for d in range(6, L + 1) if L % d == 0]
        s = sum(Fraction(1, d) for d in divs)
        assert s == exp_s and s < 1
    print("  PASS [a in {0,1,2}]: sum(1/d) = 1/5, 17/30, 3/4 < 1")

    u_vals = [u for u in range(360) if u % 9 == 8 and u % 40 == 1]
    assert len(u_vals) == 1
    u = u_vals[0]
    target_r6 = {0, 1, 3, 4}
    target_r12 = {0, 1, 4, 5, 8, 9}
    for r9 in range(9):
        for r10 in range(10):
            c = next(c for c in range(90) if c % 9 == r9 and c % 10 == r10)
            for r6 in range(6):
                for r12 in range(12):
                    a9, a10, a6, a12 = (r9 - c) % 9, (r10 - c) % 10, (r6 - c) % 6, (r12 - c) % 12
                    if a6 % 3 == 2:
                        a9, a10, a6, a12 = (u * a9) % 9, (u * a10) % 10, (u * a6) % 6, (u * a12) % 12
                    if a12 % 4 in (2, 3):
                        a9, a10, a6, a12 = (a9 + 90) % 9, (a10 + 90) % 10, (a6 + 90) % 6, (a12 + 90) % 12
                    assert a9 == 0 and a10 == 0 and a6 in target_r6 and a12 in target_r12
    print("  PASS [CRT symmetry]: all 6,480 tuples reduce to 24 canonical roots")

    t0 = time.time()
    total_nodes = total_leaves = total_tight = global_max_W = 0

    def verify_leaf(allowed, nz):
        W = [0] * 180
        seen = set()
        for x, w in nz:
            assert isinstance(x, int) and 0 <= x < 180 and isinstance(w, int) and w > 0 and x not in seen
            seen.add(x)
            W[x] = w
        sum_W = sum(W)
        sum_M = 0
        for m in D180:
            mx = 0
            for r in allowed[m]:
                s = sum(W[x] for x in range(r, 180, m))
                if s > mx:
                    mx = s
            sum_M += mx
        sum_lam = 0
        for d in D45:
            mx = 0
            for u4 in range(4):
                buckets = [0] * d
                for x in range(u4, 180, 4):
                    if W[x]:
                        buckets[x % d] += W[x]
                m_u = max(buckets)
                if m_u > mx:
                    mx = m_u
            sum_lam += mx
        assert sum_lam > 0 and sum_W >= sum_M + sum_lam
        return sum_W == sum_M + sum_lam, max(W)

    def walk(node, allowed):
        nonlocal total_nodes, total_leaves, total_tight, global_max_W
        total_nodes += 1
        if node["type"] == "leaf":
            total_leaves += 1
            tight, mw = verify_leaf(allowed, node["W"])
            if tight:
                total_tight += 1
            if mw > global_max_W:
                global_max_W = mw
            return
        m = node["m"]
        A1, A2 = set(node["A1"]), set(node["A2"])
        assert A1 and A2 and A1.isdisjoint(A2) and (A1 | A2) == allowed[m]
        orig = allowed[m]
        allowed[m] = A1
        walk(node["c1"], allowed)
        allowed[m] = A2
        walk(node["c2"], allowed)
        allowed[m] = orig

    for r6 in (0, 1, 3, 4):
        for r12 in (0, 1, 4, 5, 8, 9):
            path = f"certs/op2/branch_{r6}_{r12}.json"
            assert os.path.exists(path), f"Missing {path} (run python3 builders/build_hklt_op2_cert.py first)"
            with open(path) as f:
                data = json.load(f)
            allowed = {m: set(range(m)) for m in D180}
            allowed[9] = {0}
            allowed[10] = {0}
            allowed[6] = {r6}
            allowed[12] = {r12}
            walk(data["tree"], allowed)
    print(
        f"  PASS [24/24 exact-integer dual trees]: {total_nodes:,} nodes, "
        f"{total_leaves:,} leaves ({total_tight:,} tight), max W={global_max_W} ({time.time()-t0:.2f}s)"
    )

    cov360 = bytearray(360)
    mods360 = [d for _, d in HKLT_OP2_ERRATUM_360]
    assert len(mods360) == len(set(mods360)) and all(360 % d == 0 and d >= 6 for d in mods360)
    for r, d in HKLT_OP2_ERRATUM_360:
        for x in range(r, 360, d):
            cov360[x] = 1
    assert cov360.count(0) == 51
    print("  PASS [HKLT Section 6 Erratum]: a=3, L=360 attains 51 uncovered (not 52)")


def verify_theorem_3():
    print("\n=== THEOREM 3: Jiheng Zhang Conjecture 1 (m=11, L=1,663,200) ===")
    verify_covering_system("Zhang Conjecture 1 Disproof", ZHANG_M11_L1663200, 11, 59400, 1663200)
    divs216k = [d for d in range(10, 216001) if 216000 % d == 0]
    s216k = sum(Fraction(1, d) for d in divs216k)
    assert s216k < 1
    print(f"  PASS [m=10, L=216,000 impossibility]: sum(1/d) = {s216k} = {float(s216k):.6f} < 1")


def verify_theorem_4():
    print("\n=== THEOREM 4: HKLT Open Problem 3 (5-Smooth m=8) ===")
    verify_covering_system("HKLT OP3 Kill #1 (7,3,2)", HKLT_OP3_732, 8, 43200, 86400)
    verify_covering_system("HKLT OP3 Kill #2 (6,4,2)", HKLT_OP3_642, 8, 64800, 129600)

    units_120 = [u for u in range(120) if math.gcd(u, 120) == 1 and u % 24 == 1]
    for r8 in range(8):
        for r15 in range(15):
            t0 = next(t for t in range(120) if (r8 + t) % 8 == 0 and (r15 + t) % 15 == 0)
            for r10 in range(10):
                assert any((u * ((r10 + t0) % 10)) % 10 in {0, 1, 5, 6} for u in units_120)
    units_360 = [u for u in range(360) if math.gcd(u, 360) == 1]
    u_fix3 = [u for u in units_360 if u % 40 == 1]
    u_fix5 = [u for u in units_360 if u % 72 == 1]
    for r12 in range(12):
        assert any((u * r12) % 3 in (0, 1) and (u * r12) % 4 == r12 % 4 for u in u_fix3)
    for r15 in range(15):
        assert any((u * r15) % 5 in (0, 1) and (u * r15) % 3 == r15 % 3 for u in u_fix5)
    print("  PASS [OP3 CRT orbits]: M=120 and M=360 exhaustively verified")

    def geom_sum(p, lo, hi):
        if hi is None:
            return Fraction(1, p**lo) * Fraction(p, p - 1)
        return sum(Fraction(1, p**e) for e in range(lo, hi + 1))

    def compute_caps(A, B, C, a0, b0, c0, fixed_mods):
        fset = set(fixed_mods)
        caps = {}
        for i in range(a0 + 1):
            for j in range(b0 + 1):
                for k in range(c0 + 1):
                    g = (2**i) * (3**j) * (5**k)
                    s2 = Fraction(1, 2**i) if i < a0 else geom_sum(2, a0, A)
                    s3 = Fraction(1, 3**j) if j < b0 else geom_sum(3, b0, B)
                    s5 = Fraction(1, 5**k) if k < c0 else geom_sum(5, c0, C)
                    tot = s2 * s3 * s5 - Fraction(1, g)
                    if g >= 8 and g not in fset:
                        tot += Fraction(1, g)
                    if tot > 0:
                        caps[g] = tot * g
        return caps

    def exp_allowed(d, b0):
        if b0 >= 2:
            if d in (8, 9):
                return {0}
            if d == 10:
                return {0, 5}
            if d == 12:
                return {r for r in range(12) if r % 3 in (0, 1)}
            if d == 15:
                return {r for r in range(15) if r % 5 in (0, 1)}
            return set(range(d))
        if d in (8, 15):
            return {0}
        if d == 10:
            return {r for r in range(10) if r % 5 in (0, 1)}
        return set(range(d))

    for fname in (
        "certs/op3/cert_a3_inf_inf.json",
        "certs/op3/cert_inf_b2_c2.json",
        "certs/op3/cert_4_4_2.json",
        "certs/op3/cert_inf_inf_c1.json",
    ):
        t0 = time.time()
        assert os.path.exists(fname), f"Missing {fname} (run python3 builders/build_hklt_op3_certs.py first)"
        with open(fname) as f:
            cert = json.load(f)
        A, B, C = cert["A"], cert["B"], cert["C"]
        a0, b0, c0 = cert["a0"], cert["b0"], cert["c0"]
        M = (2**a0) * (3**b0) * (5**c0)
        assert M == cert["M"]
        nodes_ok = leaves_ok = 0

        def walk(node, fixed_pairs):
            nonlocal nodes_ok, leaves_ok
            nodes_ok += 1
            if node["type"] == "leaf":
                caps = compute_caps(A, B, C, a0, b0, c0, [d for d, _ in fixed_pairs])
                uncov = set(range(M))
                for d, r in fixed_pairs:
                    uncov -= set(range(r, M, d))
                w_dict = {int(k): int(v) for k, v in node["w"].items()}
                assert w_dict and all(x in uncov and wx > 0 for x, wx in w_dict.items())
                rhs = Fraction(sum(w_dict.values()))
                lhs = Fraction(0)
                for g, Cg in caps.items():
                    buckets = {}
                    for x, wx in w_dict.items():
                        r = x % g
                        buckets[r] = buckets.get(r, 0) + wx
                    lhs += Cg * max(buckets.values())
                assert lhs < rhs
                leaves_ok += 1
            else:
                d = int(node["d"])
                assert M % d == 0 and d >= 8
                assert {int(k) for k in node["children"].keys()} == exp_allowed(d, b0)
                for r_str, ch in node["children"].items():
                    walk(ch, fixed_pairs + [(d, int(r_str))])

        walk(cert["tree"], [])
        print(f"  PASS [OP3 dual tree {cert['name']}]: M={M}, nodes={nodes_ok}, leaves={leaves_ok} ({time.time()-t0:.2f}s)")


def verify_theorem_5():
    print("\n=== THEOREM 5: Jonah Klein Conjecture 1 (m=6, M=150) & M<=149 Reduction ===")
    verify_covering_system("Klein Conjecture 1 Disproof", KLEIN_M6_M150, 6, 150, 151200)

    pool = set(range(6, 150))
    while True:
        L = 1
        for d in pool:
            L = math.lcm(L, d)
        removed = set()
        tmp = L
        p = 2
        while p * p <= tmp:
            if tmp % p == 0:
                pe = 1
                while tmp % p == 0:
                    tmp //= p
                    pe *= p
                mults = [d for d in pool if d % pe == 0]
                if len(mults) < p:
                    removed.update(mults)
            p += 1
        if tmp > 1:
            mults = [d for d in pool if d % tmp == 0]
            if len(mults) < tmp:
                removed.update(mults)
        if not removed:
            break
        pool -= removed

    assert max(pool) == 144 and len(pool) == 52
    L_red = 1
    for d in pool:
        L_red = math.lcm(L_red, d)
    assert L_red == 332640
    S11 = sorted(d for d in pool if d % 11 == 0)
    S41 = sorted(d for d in pool if d % 11 != 0)
    assert len(S11) == 11 and len(S41) == 41
    lcm_k = 1
    for d in S11:
        lcm_k = math.lcm(lcm_k, d // 11)
    assert lcm_k == 2520
    print(
        f"  PASS [Prime-Power Elimination]: [6,149] collapses to {len(pool)} moduli "
        f"(max={max(pool)}, L={L_red:,}, |S41|={len(S41)}, |S11|={len(S11)}, lcm(k_c)={lcm_k})"
    )


def verify_theorem_6():
    print("\n=== THEOREM 6: HKLT Open Problem 1 (5-Smooth m=9 Exact Bounds) ===")
    inf_ge9 = Fraction(15, 4) - sum(Fraction(1, d) for d in (1, 2, 3, 4, 5, 6, 8))
    assert inf_ge9 == Fraction(47, 40)
    print(f"  PASS [Infinite 5-smooth sum d >= 9]: {inf_ge9} = {float(inf_ge9):.6f}")

    def gsum(p, lo, hi):
        if hi is not None and hi < lo:
            return Fraction(0, 1)
        if hi is None:
            return Fraction(1, p**lo) * Fraction(p, p - 1)
        return sum(Fraction(1, p**e) for e in range(lo, hi + 1))

    def total_sum(A, B, C):
        s = gsum(2, 0, A) * gsum(3, 0, B) * gsum(5, 0, C)
        for d, (e2, e3, e5) in [(1,(0,0,0)),(2,(1,0,0)),(3,(0,1,0)),(4,(2,0,0)),(5,(0,0,1)),(6,(1,1,0)),(8,(3,0,0))]:
            if (A is None or e2 <= A) and (B is None or e3 <= B) and (C is None or e5 <= C):
                s -= Fraction(1, d)
        return s

    def eff_after_9(A, B, C):
        no3 = gsum(2, 0, A) * gsum(5, 0, C)
        for d, (e2, e5) in [(1,(0,0)),(2,(1,0)),(4,(2,0)),(5,(0,1)),(8,(3,0))]:
            if (A is None or e2 <= A) and (C is None or e5 <= C):
                no3 -= Fraction(1, d)
        return total_sum(A, B, C) - Fraction(1, 9) * no3

    def eff_inside_U9_16_25(A, B, C):
        w2 = Fraction(15, 16) + gsum(2, 1, A)
        w3 = Fraction(8, 9) + gsum(3, 1, B)
        w5 = Fraction(24, 25) + gsum(5, 1, C)
        val = w2 * w3 * w5
        for d, (e2, e3, e5) in [
            (1,(0,0,0)),(2,(1,0,0)),(3,(0,1,0)),(4,(2,0,0)),(5,(0,0,1)),
            (6,(1,1,0)),(8,(3,0,0)),(9,(0,2,0)),(16,(4,0,0)),(25,(0,0,2)),
        ]:
            if (A is None or e2 <= A) and (B is None or e3 <= B) and (C is None or e5 <= C):
                f2 = Fraction(15, 16) if e2 == 0 else Fraction(1, 2**e2)
                f3 = Fraction(8, 9) if e3 == 0 else Fraction(1, 3**e3)
                f5 = Fraction(24, 25) if e5 == 0 else Fraction(1, 5**e5)
                val -= f2 * f3 * f5
        return val

    assert total_sum(None, 2, None) - Fraction(1, 9) < 1 and eff_after_9(None, 2, None) == Fraction(89, 90) < 1
    assert total_sum(None, None, 1) - Fraction(1, 9) < 1 and eff_after_9(None, None, 1) == Fraction(89, 90) < 1
    for label, (A, B, C), exp_val in [
        ("a<=4", (4, None, None), Fraction(3797, 4800)),
        ("(5,3,4)", (5, 3, 4), Fraction(3999, 5000)),
    ]:
        assert total_sum(A, B, C) - Fraction(1, 9) < 1
        assert eff_after_9(A, B, C) - Fraction(1, 16) * Fraction(8, 9) < 1
        assert eff_after_9(A, B, C) - Fraction(1, 25) * Fraction(8, 9) < 1
        v = eff_inside_U9_16_25(A, B, C)
        assert v == exp_val and v < Fraction(4, 5), f"{label}: got {v}"
    print(
        "  PASS [Exact rational elimination]: b<=2 (89/90<1), c<=1 (89/90<1), "
        "a<=4 (3797/4800<4/5), (5,3,4) (3999/5000<4/5)"
    )


def main():
    t_start = time.time()
    print("========================================================================")
    print("  ZERO-DEPENDENCY PURE-ARITHMETIC VERIFICATION SUITE (ALL 6 THEOREMS)")
    print("========================================================================")
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    verify_theorem_4()
    verify_theorem_5()
    verify_theorem_6()
    print("\n========================================================================")
    print(f"  ALL 6 THEOREMS INDEPENDENTLY VERIFIED IN {time.time()-t_start:.2f}s (0 ERRORS)")
    print("========================================================================")


if __name__ == "__main__":
    main()
