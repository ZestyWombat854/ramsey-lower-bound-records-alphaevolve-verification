#!/usr/bin/env python3
"""Convert AlphaEvolve/Google-Research Ramsey lower-bound witness files
(github.com/google-research/google-research/tree/master/ramsey_number_bounds/improved_bounds,
linked from arXiv:2603.09172's /URI annotations) into our witness format:
  line 1: n k m_0 m_1 ... m_{k-1}
  then one line per edge: i j c   (0-based, i<j, color 0<=c<k)

Source format (per that repo's own README.md): a numpy-print-style n x n
0/1 adjacency matrix, e.g.
  [[0 0 1 ...]
   [0 0 0 ...]
   ...]
row-wrapped across multiple text lines, whitespace-delimited, brackets
purely decorative. matrix[i][j]==1 means graph edge (i,j) present.

Per that README: "an n-node graph with no r-clique or s-independent set
implies a lower bound of n+1 on R(r,s)." Encoded here as a 2-coloring:
color 0 = graph edge (must avoid K_r), color 1 = graph non-edge /
complement edge (must avoid K_s, i.e. no independent set of size s).

This script only parses the file into edges -- it does NOT check for
cliques itself (that independence is verify_witness.py's job, a separate
from-scratch implementation with no igraph/numpy dependency). It does
independently re-check the matrix is square, binary, symmetric, and
zero-diagonal before trusting its shape -- does not assume the source
file is well-formed.

Usage: convert_alphaevolve.py FILE R S --out PREFIX
  (R, S are the claimed "R(r, s) >= n+1" parameters, supplied by the
  caller -- not parsed from the filename -- so the caller states the
  claim being checked explicitly.)
"""
import argparse
import sys


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("r", type=int)
    ap.add_argument("s", type=int)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.file) as f:
        content = f.read()
    cleaned = content.replace("[", " ").replace("]", " ")
    tokens = cleaned.split()
    try:
        values = [int(t) for t in tokens]
    except ValueError as e:
        print(f"FAIL: non-integer token in matrix: {e}", file=sys.stderr)
        return 1

    side_f = len(values) ** 0.5
    side = round(side_f)
    if side * side != len(values):
        print(f"FAIL: {len(values)} values is not a perfect square (side~{side_f})", file=sys.stderr)
        return 1
    n = side
    rows = [values[i * n:(i + 1) * n] for i in range(n)]

    for i in range(n):
        if rows[i][i] != 0:
            print(f"FAIL: nonzero diagonal at ({i},{i}): {rows[i][i]}", file=sys.stderr)
            return 1
        for j in range(n):
            if rows[i][j] not in (0, 1):
                print(f"FAIL: non-binary entry {rows[i][j]} at ({i},{j})", file=sys.stderr)
                return 1
            if rows[i][j] != rows[j][i]:
                print(f"FAIL: matrix not symmetric at ({i},{j}): {rows[i][j]} vs {rows[j][i]}",
                      file=sys.stderr)
                return 1

    edges = {}
    for i in range(n):
        for j in range(i + 1, n):
            edges[(i, j)] = 0 if rows[i][j] == 1 else 1

    out = f"{args.out}-witness.txt"
    with open(out, "w") as f:
        f.write(f"{n} 2 {args.r} {args.s}\n")
        for i in range(n):
            for j in range(i + 1, n):
                f.write(f"{i} {j} {edges[(i, j)]}\n")
    print(f"wrote {out}: n={n} k=2 sizes=[{args.r}, {args.s}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
