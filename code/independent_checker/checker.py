#!/usr/bin/env python3
"""
Independent, from-scratch checker for Ramsey lower-bound witness graphs.

Mathematical definition being checked (and nothing more):
A simple undirected graph G on n vertices is a valid witness for
R(r, s) >= n + 1 iff:
  (a) G contains no clique of size r (no r mutually-adjacent vertices), AND
  (b) the complement of G contains no clique of size s
      (equivalently: G has no independent set of size s -- no s vertices
      with no edges among them).

This script:
  1. Parses a numpy-print-style 0/1 adjacency matrix text file.
  2. Independently validates structure: square, binary entries, zero
     diagonal, symmetric. Reports every violation found (does not stop at
     the first).
  3. Searches EXACTLY (soundly, exhaustively -- no heuristic that could
     miss a real clique) for a clique of size r in G, and a clique of
     size s in the complement of G, using a branch-and-bound search with
     a greedy-coloring upper bound (Tomita-style MCS/MCR pruning). This
     only prunes branches when the bound PROVES no sufficient clique can
     be completed from them, so it cannot miss a real clique.

Written from the mathematical definition alone. Pure standard library,
no third-party dependencies. No pre-existing verifier/converter code in
the host repository was consulted while writing this.
"""

import os
import sys
import time


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_matrix(path):
    """Parse a numpy-print-style 0/1 matrix file.

    Strips '[' and ']' (purely structural/decorative row/matrix
    delimiters -- not data), splits the remaining text on whitespace,
    parses every token as an int, confirms the token count is a perfect
    square side*side, reshapes row-major into an n x n matrix.

    Returns (matrix, n, errors):
      - matrix: list[list[int]] of shape n x n, or None if a fatal parse
        error occurred (non-integer token, or token count not a perfect
        square).
      - n: the side length, or None on fatal error.
      - errors: list[str], non-empty iff a fatal parse error occurred.
    """
    with open(path, "r") as f:
        text = f.read()

    stripped = text.replace("[", " ").replace("]", " ")
    tokens = stripped.split()

    try:
        values = [int(tok) for tok in tokens]
    except ValueError as e:
        return None, None, [f"non-integer token encountered while parsing: {e}"]

    count = len(values)
    if count == 0:
        return None, None, ["no tokens found in file"]

    side = int(round(count ** 0.5))
    if side * side != count:
        return None, None, [
            f"token count {count} is not a perfect square "
            f"(nearest integer sqrt {side}, side*side={side * side}); "
            f"cannot reshape into a square matrix"
        ]

    n = side
    matrix = [values[i * n:(i + 1) * n] for i in range(n)]
    return matrix, n, []


# ---------------------------------------------------------------------------
# Structural validation
# ---------------------------------------------------------------------------

def validate_matrix(matrix, n):
    """Check: every entry in {0,1}; zero diagonal; symmetric.

    Collects ALL violations (does not stop at the first). Returns a list
    of human-readable violation strings; empty list means all checks
    passed.
    """
    violations = []

    non_binary = []
    for i in range(n):
        row = matrix[i]
        for j in range(n):
            v = row[j]
            if v != 0 and v != 1:
                non_binary.append((i, j, v))
    if non_binary:
        violations.append(
            f"non-binary entries: {len(non_binary)} total; first up to 10 "
            f"(row,col,value): {non_binary[:10]}"
        )

    diag_bad = [i for i in range(n) if matrix[i][i] != 0]
    if diag_bad:
        violations.append(
            f"non-zero diagonal: {len(diag_bad)} total; rows (up to 10 shown): "
            f"{diag_bad[:10]}"
        )

    asym = []
    for i in range(n):
        row_i = matrix[i]
        for j in range(i + 1, n):
            if row_i[j] != matrix[j][i]:
                asym.append((i, j, row_i[j], matrix[j][i]))
    if asym:
        violations.append(
            f"asymmetric entries: {len(asym)} total; first up to 10 "
            f"(i,j,matrix[i][j],matrix[j][i]): {asym[:10]}"
        )

    return violations


# ---------------------------------------------------------------------------
# Adjacency representation
# ---------------------------------------------------------------------------

def build_adjacency_bitmasks(matrix, n):
    """adj[v] = python-int bitmask of v's neighbors, from matrix[v][u]==1."""
    adj = [0] * n
    for i in range(n):
        mask = 0
        row = matrix[i]
        for j in range(n):
            if i != j and row[j] == 1:
                mask |= (1 << j)
        adj[i] = mask
    return adj


def complement_adjacency(adj, n):
    """Complement graph adjacency: edge iff NOT an edge in original (and not self)."""
    full = (1 << n) - 1
    return [full & ~adj[v] & ~(1 << v) for v in range(n)]


# ---------------------------------------------------------------------------
# Exact clique search: does a clique of size >= target exist?
# ---------------------------------------------------------------------------

def find_clique_at_least(adj, n, target):
    """
    Exact, sound, complete search for a clique of size >= target in the
    graph given by adjacency bitmasks `adj` over n vertices.

    Returns a sorted list of vertex indices forming such a clique, or
    None if no clique of size >= target exists anywhere in the graph
    (i.e. the graph's clique number is < target).

    Method: branch-and-bound over vertex inclusion (try/don't-try each
    remaining candidate), with a greedy-coloring upper bound at each node
    (Tomita MCS/MCR-style): the candidate set P is greedily colored so
    that each color class is an independent set; since a clique can use
    at most one vertex per color class, (|R| + num_colors_used) upper-
    bounds the best clique reachable from this node. A branch is pruned
    ONLY when this bound proves target is unreachable, so this can never
    miss a real clique -- pruning is sound, and the search is exhaustive
    over any un-pruned possibility, so it is complete.
    """
    if target <= 0:
        return []
    if n < target:
        return None

    best = [None]

    def greedy_color(Pmask):
        # Extract vertex list from bitmask.
        P = []
        m = Pmask
        while m:
            low = m & (-m)
            v = low.bit_length() - 1
            P.append(v)
            m ^= low
        # Order by descending degree-within-P: heuristic only, improves
        # coloring tightness / pruning strength, does not affect
        # soundness or completeness.
        P.sort(key=lambda v: (adj[v] & Pmask).bit_count(), reverse=True)

        color_masks = []  # color_masks[c] = bitmask of vertices with color c
        vertex_color = {}
        for v in P:
            placed = False
            for ci in range(len(color_masks)):
                if adj[v] & color_masks[ci] == 0:
                    color_masks[ci] |= (1 << v)
                    vertex_color[v] = ci + 1
                    placed = True
                    break
            if not placed:
                color_masks.append(1 << v)
                vertex_color[v] = len(color_masks)

        result = [(v, vertex_color[v]) for v in P]
        result.sort(key=lambda t: t[1])  # ascending color
        return result

    def expand(R, Pmask):
        if best[0] is not None:
            return
        if Pmask == 0:
            if len(R) >= target:
                best[0] = sorted(R)
            return
        # Cheap cardinality bound before paying for coloring.
        if len(R) + Pmask.bit_count() < target:
            return

        colored = greedy_color(Pmask)  # ascending color
        avail_mask = Pmask
        for v, c in reversed(colored):  # descending color
            if best[0] is not None:
                return
            if len(R) + c < target:
                return  # bound: v and all remaining (color <= c) can't reach target
            if not (avail_mask >> v) & 1:
                continue
            R.append(v)
            newP = avail_mask & adj[v]
            expand(R, newP)
            R.pop()
            avail_mask &= ~(1 << v)

    full_mask = (1 << n) - 1
    expand([], full_mask)
    return best[0]


# ---------------------------------------------------------------------------
# Self-tests on small, hand-verifiable graphs
# ---------------------------------------------------------------------------

def _adj_from_edges(n, edges):
    adj = [0] * n
    for a, b in edges:
        adj[a] |= (1 << b)
        adj[b] |= (1 << a)
    return adj


def run_selftests():
    failures = []

    def check(name, cond):
        status = "ok" if cond else "FAILED"
        print(f"  [{status}] {name}")
        if not cond:
            failures.append(name)

    print("Self-tests on small hand-verifiable graphs:")

    # K3 (triangle): clique number 3.
    n = 3
    adj = _adj_from_edges(n, [(0, 1), (0, 2), (1, 2)])
    check("K3 has a 3-clique", find_clique_at_least(adj, n, 3) is not None)
    check("K3 has no 4-clique (n<target)", find_clique_at_least(adj, n, 4) is None)

    # K5: clique number 5.
    n = 5
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    adj = _adj_from_edges(n, edges)
    r5 = find_clique_at_least(adj, n, 5)
    check("K5 has a 5-clique", r5 is not None and len(r5) == 5)
    check("K5 has no 6-clique (n<target)", find_clique_at_least(adj, n, 6) is None)

    # Empty graph on 6 vertices: clique number 1, independence number 6.
    n = 6
    adj = [0] * n
    check("empty(6) has no 2-clique", find_clique_at_least(adj, n, 2) is None)
    comp = complement_adjacency(adj, n)  # complement of empty = K6
    c6 = find_clique_at_least(comp, n, 6)
    check("complement of empty(6) has a 6-clique", c6 is not None and len(c6) == 6)

    # C5 (5-cycle): triangle-free, clique number 2; self-complementary,
    # so its complement (also a 5-cycle) also has clique number 2, i.e.
    # independence number of C5 is 2.
    n = 5
    adj = _adj_from_edges(n, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])
    check("C5 has no 3-clique (triangle-free)", find_clique_at_least(adj, n, 3) is None)
    check("C5 has a 2-clique", find_clique_at_least(adj, n, 2) is not None)
    comp = complement_adjacency(adj, n)
    check("complement(C5) has no 3-clique (alpha(C5)=2)",
          find_clique_at_least(comp, n, 3) is None)
    check("complement(C5) has a 2-clique (alpha(C5)>=2)",
          find_clique_at_least(comp, n, 2) is not None)

    # Petersen graph: 10 vertices, triangle-free (clique number 2),
    # independence number 4 (well-known values).
    # Outer cycle 0-1-2-3-4-0; inner "pentagram" 5-7-9-6-8-5; spokes i-(i+5).
    n = 10
    edges = []
    for i in range(5):
        edges.append((i, (i + 1) % 5))          # outer 5-cycle
    inner = [5, 7, 9, 6, 8]
    for i in range(5):
        edges.append((inner[i], inner[(i + 1) % 5]))  # inner pentagram
    for i in range(5):
        edges.append((i, i + 5))                 # spokes
    adj = _adj_from_edges(n, edges)
    check("Petersen has no 3-clique (triangle-free)",
          find_clique_at_least(adj, n, 3) is None)
    check("Petersen has a 2-clique",
          find_clique_at_least(adj, n, 2) is not None)
    comp = complement_adjacency(adj, n)
    check("complement(Petersen) has no 5-clique (alpha(Petersen)=4)",
          find_clique_at_least(comp, n, 5) is None)
    a4 = find_clique_at_least(comp, n, 4)
    check("complement(Petersen) has a 4-clique (alpha(Petersen)=4)",
          a4 is not None and len(a4) == 4)

    # Planted K5 inside an otherwise empty graph on 8 vertices.
    n = 8
    planted = [(i, j) for i in range(5) for j in range(i + 1, 5)]
    adj = _adj_from_edges(n, planted)
    r5 = find_clique_at_least(adj, n, 5)
    check("planted K5 in empty(8): finds a 5-clique", r5 is not None and set(r5) == {0, 1, 2, 3, 4})
    check("planted K5 in empty(8): no 6-clique", find_clique_at_least(adj, n, 6) is None)

    # validate_matrix self-checks
    bad_diag = [[0, 1, 1], [1, 1, 0], [1, 0, 0]]
    v = validate_matrix(bad_diag, 3)
    check("validate_matrix catches non-zero diagonal", any("diagonal" in s for s in v))

    bad_sym = [[0, 1, 0], [0, 0, 1], [0, 1, 0]]
    v = validate_matrix(bad_sym, 3)
    check("validate_matrix catches asymmetry", any("asymmetric" in s for s in v))

    bad_bin = [[0, 2, 0], [2, 0, 0], [0, 0, 0]]
    v = validate_matrix(bad_bin, 3)
    check("validate_matrix catches non-binary entries", any("non-binary" in s for s in v))

    good = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
    v = validate_matrix(good, 3)
    check("validate_matrix passes a clean matrix", v == [])

    # parse_matrix perfect-square check
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("[[0 1 1]\n [1 0 1]]\n")  # 5 tokens, not a perfect square
        badpath = f.name
    m, nn, errs = parse_matrix(badpath)
    os.unlink(badpath)
    check("parse_matrix rejects non-square token count", m is None and len(errs) > 0)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("[[0 1 1]\n [1 0 1]\n [1 1 0]]\n")
        goodpath = f.name
    m, nn, errs = parse_matrix(goodpath)
    os.unlink(goodpath)
    check("parse_matrix parses a clean 3x3", m == [[0, 1, 1], [1, 0, 1], [1, 1, 0]] and nn == 3)

    print()
    if failures:
        print(f"SELF-TEST RESULT: {len(failures)} FAILURE(S): {failures}")
        return False
    else:
        print("SELF-TEST RESULT: all checks passed")
        return True


# ---------------------------------------------------------------------------
# Per-file check
# ---------------------------------------------------------------------------

def check_witness(path, r, s, expected_n, log):
    t0 = time.time()
    fname = os.path.basename(path)
    log(f"=== {fname} ===")
    log(f"path: {path}")
    log(f"claimed: r={r}, s={s}, expected_n={expected_n} "
        f"(claimed bound R({r},{s}) >= {expected_n + 1})")

    matrix, n, parse_errors = parse_matrix(path)
    if matrix is None:
        elapsed = time.time() - t0
        reason = "parse error: " + "; ".join(parse_errors)
        log("PARSE FAIL: " + "; ".join(parse_errors))
        log(f"elapsed: {elapsed:.3f}s")
        return dict(file=fname, r=r, s=s, expected_n=expected_n, n_actual=None,
                    status="FAIL", reason=reason, elapsed=elapsed, mismatch=None)

    log(f"parsed OK: n_actual={n}")
    mismatch = (n != expected_n)
    if mismatch:
        log(f"*** MISMATCH: n_actual ({n}) != expected_n ({expected_n}) *** "
            f"-- proceeding with checks on n_actual={n} anyway")

    violations = validate_matrix(matrix, n)
    if violations:
        for v in violations:
            log("STRUCTURE VIOLATION: " + v)
        elapsed = time.time() - t0
        log(f"elapsed: {elapsed:.3f}s")
        reason = "structural violations: " + " | ".join(violations)
        return dict(file=fname, r=r, s=s, expected_n=expected_n, n_actual=n,
                    status="FAIL", reason=reason, elapsed=elapsed, mismatch=mismatch)
    log("structure OK: square, all entries in {0,1}, zero diagonal, symmetric")

    adj = build_adjacency_bitmasks(matrix, n)

    log(f"searching for a {r}-clique in G ...")
    t1 = time.time()
    r_clique = find_clique_at_least(adj, n, r)
    log(f"  r-clique search took {time.time() - t1:.3f}s")
    if r_clique is not None:
        elapsed = time.time() - t0
        log(f"FAIL: found a {r}-clique at vertices {r_clique}")
        # print the induced edges as extra evidence
        edges = [(a, b) for i, a in enumerate(r_clique) for b in r_clique[i + 1:]]
        log(f"  induced edges (all present, confirming clique): {edges}")
        log(f"elapsed: {elapsed:.3f}s")
        return dict(file=fname, r=r, s=s, expected_n=expected_n, n_actual=n,
                    status="FAIL", reason=f"found {r}-clique at vertices {r_clique}",
                    elapsed=elapsed, mismatch=mismatch)
    log(f"no {r}-clique found (clique number of G is < {r})")

    comp_adj = complement_adjacency(adj, n)
    log(f"searching for a {s}-clique in complement(G) "
        f"(= independent set of size {s} in G) ...")
    t2 = time.time()
    s_clique = find_clique_at_least(comp_adj, n, s)
    log(f"  independent-set search took {time.time() - t2:.3f}s")
    if s_clique is not None:
        elapsed = time.time() - t0
        log(f"FAIL: found an independent set of size {s} in G at vertices {s_clique}")
        non_edges = [(a, b) for i, a in enumerate(s_clique) for b in s_clique[i + 1:]]
        log(f"  pairs confirmed as non-edges in G: {non_edges}")
        log(f"elapsed: {elapsed:.3f}s")
        return dict(file=fname, r=r, s=s, expected_n=expected_n, n_actual=n,
                    status="FAIL",
                    reason=f"found independent set of size {s} at vertices {s_clique}",
                    elapsed=elapsed, mismatch=mismatch)
    log(f"no independent set of size {s} found (independence number of G is < {s})")

    elapsed = time.time() - t0
    log(f"PASS: R({r},{s}) >= {n}+1 = {n + 1} confirmed for this witness")
    log(f"elapsed: {elapsed:.3f}s")
    return dict(file=fname, r=r, s=s, expected_n=expected_n, n_actual=n,
                status="PASS", reason="", elapsed=elapsed, mismatch=mismatch)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

CLAIMS = [
    ("R3_13_ge61.txt", 3, 13, 60),
    ("R3_18_ge100.txt", 3, 18, 99),
    ("R4_13_ge139.txt", 4, 13, 138),
    ("R4_14_ge148.txt", 4, 14, 147),
    ("R4_15_ge159.txt", 4, 15, 158),
    ("R4_16_ge174.txt", 4, 16, 173),
    ("R4_18_ge209.txt", 4, 18, 208),
    ("R4_19_ge219.txt", 4, 19, 218),
    ("R4_20_ge237.txt", 4, 20, 236),
]


def run_all(data_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    results = []
    overall_t0 = time.time()

    for fname, r, s, expected_n in CLAIMS:
        path = os.path.join(data_dir, fname)
        log_lines = []

        def log(msg, _lines=log_lines):
            print(msg)
            _lines.append(msg)

        result = check_witness(path, r, s, expected_n, log)
        results.append(result)

        log_path = os.path.join(out_dir, fname.replace(".txt", "") + ".log.txt")
        with open(log_path, "w") as f:
            f.write("\n".join(log_lines) + "\n")
        print(f"(log written to {log_path})")
        print()

    total_elapsed = time.time() - overall_t0

    # Summary table
    summary_lines = []

    def slog(msg):
        print(msg)
        summary_lines.append(msg)

    slog("=" * 100)
    slog("SUMMARY")
    slog("=" * 100)
    header = f"{'file':<20}{'r':>4}{'s':>4}{'expected_n':>12}{'n_actual':>10}{'status':>8}  reason"
    slog(header)
    slog("-" * len(header))
    for res in results:
        reason = res["reason"] if res["status"] == "FAIL" else "-"
        if res.get("mismatch"):
            reason = f"[N MISMATCH] {reason}" if reason != "-" else "[N MISMATCH]"
        slog(f"{res['file']:<20}{res['r']:>4}{res['s']:>4}{res['expected_n']:>12}"
             f"{str(res['n_actual']):>10}{res['status']:>8}  {reason}")
    slog("-" * len(header))
    slog(f"total wall-clock time for all {len(results)} files: {total_elapsed:.2f}s")
    for res in results:
        slog(f"  {res['file']:<20} elapsed={res['elapsed']:.3f}s")

    summary_path = os.path.join(out_dir, "summary.log.txt")
    with open(summary_path, "w") as f:
        f.write("\n".join(summary_lines) + "\n")
    print(f"\n(summary written to {summary_path})")

    return results


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        ok = run_selftests()
        sys.exit(0 if ok else 1)

    if "--all" in sys.argv:
        idx = sys.argv.index("--all")
        data_dir = sys.argv[idx + 1]
        out_dir = sys.argv[idx + 2]
        run_all(data_dir, out_dir)
        sys.exit(0)

    if len(sys.argv) >= 5:
        path, r, s, expected_n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        log_lines = []

        def log(msg):
            print(msg)
            log_lines.append(msg)

        check_witness(path, r, s, expected_n, log)
        sys.exit(0)

    print("Usage:")
    print("  python3 checker.py --selftest")
    print("  python3 checker.py --all <data_dir> <out_dir>")
    print("  python3 checker.py <matrix_path> <r> <s> <expected_n>")
    sys.exit(2)
