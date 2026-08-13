#!/usr/bin/env python3
"""INDEPENDENT witness verifier. Deliberately simple; shares no code with any
search/encoder module. A witness this script accepts proves the lower bound
R(m_0,...,m_{k-1}) > n by exhibiting a k-coloring of E(K_n) with no
monochromatic K_{m_c} in any color c.

Witness file format (text):
  line 1: n k m_0 m_1 ... m_{k-1}
  then one line per edge: i j c   (0-based vertices, i<j, color 0<=c<k)
Every edge of K_n must appear exactly once.

Checks performed:
  1. header well-formed, every edge present exactly once, colors in range
  2. for each color c: no clique of size m_c in the graph of color-c edges
     (simple recursive enumeration over neighborhoods — no bitset tricks)

On success writes <witness>.verified with a summary line and exits 0.
On any failure prints the reason and exits 1.

Usage: verify_witness.py witness.txt
"""
import sys


def has_clique(adj: dict[int, set[int]], m: int) -> bool:
    """True iff the graph given by adj contains a clique of size m."""
    if m <= 1:
        return m == 1 and len(adj) > 0 or m <= 0
    verts = sorted(adj)

    def extend(clique_size: int, cand: set[int]) -> bool:
        if clique_size == m:
            return True
        for v in sorted(cand):
            if extend(clique_size + 1, cand & adj[v] & {u for u in cand if u > v}):
                return True
        return False

    for v in verts:
        if extend(1, {u for u in adj[v] if u > v}):
            return True
    return False


def main() -> int:
    path = sys.argv[1]
    lines = [ln.split() for ln in open(path) if ln.strip() and not ln.startswith("#")]
    head = [int(x) for x in lines[0]]
    n, k, sizes = head[0], head[1], head[2:]
    if len(sizes) != k:
        print(f"FAIL: header says k={k} but lists {len(sizes)} clique sizes")
        return 1
    seen: dict[tuple[int, int], int] = {}
    for parts in lines[1:]:
        i, j, c = int(parts[0]), int(parts[1]), int(parts[2])
        if not (0 <= i < j < n and 0 <= c < k):
            print(f"FAIL: bad edge line {parts}")
            return 1
        if (i, j) in seen:
            print(f"FAIL: duplicate edge ({i},{j})")
            return 1
        seen[(i, j)] = c
    expect = n * (n - 1) // 2
    if len(seen) != expect:
        print(f"FAIL: {len(seen)} edges given, K_{n} has {expect}")
        return 1
    for c in range(k):
        adj: dict[int, set[int]] = {v: set() for v in range(n)}
        for (i, j), cc in seen.items():
            if cc == c:
                adj[i].add(j)
                adj[j].add(i)
        if has_clique(adj, sizes[c]):
            print(f"FAIL: color {c} contains a K_{sizes[c]}")
            return 1
    msg = (f"VERIFIED: n={n} k={k} sizes={sizes} — no monochromatic K_(m_c) in any "
           f"color; witness proves R{tuple(sizes)} > {n}")
    print(msg)
    with open(path + ".verified", "w") as f:
        f.write(msg + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
