# Extremal Covering Systems: Sharp Density Bounds, Exact Impossibility Certificates, and Record-Breaking Constructions

This repository contains the LaTeX manuscript, exact-integer dual certificate builders, and a single **zero-dependency pure-Python verifier** (`verify_all.py`) for:

**Gaurang Kumar**, *Extremal Covering Systems: Sharp Density Bounds, Exact Impossibility Certificates, and Record-Breaking Constructions* (December 2026).

## Main Results (6 Independently Verified Theorems)

1. **HKLT Open Problem 4 (`arXiv:2605.18644v1`):**
   - Pure analytic **Single-Clique Shearer Criterion** proving HKLT Theorem 1.9 unconditionally for $\omega(L) \le 5$, $|M| \le 7$, all-odd systems with $\omega(L) \le 6$, and arbitrary $\omega(L)$ whenever some prime complement has reciprocal sum $\le 1$.
   - Two new record explicit counterexamples: $\omega(L) = 8$ ($|M| = 140$, violation $+3.2898 \times 10^{-5}$) and $|M| = 60$ ($\omega(L) = 21$, violation $+3.3168 \times 10^{-6}$), narrowing the prime threshold $\omega^*(L)$ to $\{6, 7, 8\}$.
2. **HKLT Open Problem 2 (`arXiv:2605.18644v1`):**
   - Complete proof for **all finite $a \ge 1$** that no distinct covering system exists with $m = 6$ and $L = 2^a \cdot 3^2 \cdot 5$ (34,334-node / 17,179-leaf exact-integer dual certificate tree).
   - Erratum to HKLT Section 6: for $a = 3$ ($L = 360$), the minimum uncovered count is **51** (not 52).
3. **Jiheng Zhang Conjecture 1 (`arXiv:2611.01282v1`):**
   - Disproved via a strictly irredundant 244-congruence covering system with $m = 11$ and $L = 1{,}663{,}200$ (half of Zhang's conjectured $3{,}326{,}400$).
4. **HKLT Open Problem 3 (`arXiv:2605.18644v1`, $5$-smooth $m = 8$):**
   - Two strictly irredundant systems beating HKLT's $(8,3,2)$ ($L = 172{,}800$): $(7,3,2)$ ($L = 86{,}400$, 89 congruences) and $(6,4,2)$ ($L = 129{,}600$, 98 congruences).
   - Four exact-integer dual certificate impossibility theorems: $a \ge 4$ (4 leaves), $c \ge 2$ (755 leaves), $c = 2 \Rightarrow b \ge 3$ (136 leaves), and $(4,4,2)$ impossible (377 leaves).
5. **Jonah Klein Conjecture 1 (*INTEGERS* 26 (2026), #A38):**
   - Disproved via a strictly irredundant 42-congruence $7$-smooth system with $m = 6$, $M = 150 < 168$, $L = 151{,}200$.
   - Exact Iterative Prime-Power Elimination proving $M(6) \notin \{145, 146, 147, 148, 149\}$ and reducing $M(6) \le 149$ to $S_{41} \cup \{0 \pmod{2520}\}$ over $\mathbb{Z}/30{,}240\mathbb{Z}$.
6. **HKLT Open Problem 1 ($5$-smooth $m = 9$):**
   - Exact rational bounds proving $a \ge 5$, $b \ge 3$, $c \ge 2$, and ruling out $(5, 3, c)$ for $c \le 4$.

## Zero-Dependency Verification

1. **Generate the exact-integer dual certificate trees** (~3–4 minutes total on 4 cores; requires `ortools`, `numpy`, `scipy`):
   ```bash
   python3 builders/build_hklt_op3_certs.py
   python3 builders/build_hklt_op2_cert.py
   ```
2. **Run the zero-dependency pure-Python verifier** (~5 seconds; uses ONLY Python standard library `fractions`, `json`, `math`, `os`, `time` — zero floating-point arithmetic, zero solver trust):
   ```bash
   python3 verify_all.py
   ```

## Repository Contents

- `extremal_covering_systems_2026.tex` — Self-contained `amsart` manuscript.
- `verify_all.py` — Standalone zero-dependency pure-arithmetic verifier for all 6 theorems.
- `builders/build_hklt_op2_cert.py` — Deterministic builder for the 24 HKLT Open Problem 2 dual certificate trees (34,334 nodes, 17,179 leaves).
- `builders/build_hklt_op3_certs.py` — Deterministic builder for the 4 HKLT Open Problem 3 dual certificate trees (4, 136, 377, 755 leaves).
- `CITATION.cff` & `LICENSE` (MIT).
