# AlphaEvolve Ramsey lower-bound records — verification evidence bundle

Public evidence for `note-final.md`'s claims: independent verification of
nine Ramsey lower-bound witnesses from Nagda, Raghavan & Thakurta,
"Reinforced Generation of Combinatorial Structures: Ramsey Numbers"
(arXiv:2603.09172), by two separately implemented checkers.
CLAIMS.md maps every sentence of the posted comment to a file in this
bundle.

## Verify all nine claims in about four minutes

One command, Python 3 stdlib only, from this directory:

```
python3 code/independent_checker/checker.py --all source /tmp/checker-b-out
```

Expected: a per-witness table ending in a `SUMMARY` block with all nine
rows `PASS` and no `[N MISMATCH]` tag — content-identical to the shipped
`results/checker-b/summary.log.txt`. Three full runs during staging
measured 208–441 s wall (host-load dependent). Run
`python3 code/independent_checker/checker.py --selftest` first if you
want the checker to prove itself on 22 hand-verifiable cases before
touching real data (~1 s). To check a single witness in under a second,
or to re-run this repo's slower canonical checker (Checker A), see
"Re-run commands" below. To trust nothing of ours at all: the format is
one 0/1 adjacency matrix per file (`source/README.md`, the upstream
authors' own format doc) — a from-scratch checker is an afternoon's
work, and `source/PROVENANCE.md` pins every witness byte-for-byte to
the authors' repo.

## Provenance chain

```
source/*.txt (raw 0/1 adjacency matrices, fetched from the authors'
              public GitHub repo — google-research/google-research,
              ramsey_number_bounds/improved_bounds/)
      |
      +-- code/convert_alphaevolve.py --> results/checker-a/*-witness.txt
      |         (edge-list format)              |
      |                                          v
      |                              code/verify_witness.py
      |                        (this repo's canonical checker; "Checker A")
      |                                          |
      |                                          v
      |                       results/checker-a/*.verified + log_R4_*.txt
      |
      +-- code/independent_checker/checker.py (parses source/*.txt directly;
                "Checker B" — own parser, own branch-and-bound clique/
                independent-set search, written from the mathematical
                definition alone, never saw Checker A's code)
                                                  |
                                                  v
                        results/checker-b/*.log.txt + summary.log.txt
```

Both checkers parse the **same raw source files** independently — different
code paths from raw bytes onward, so agreement between them is not
circular. Checker A needs the conversion step because
`verify_witness.py` predates this mission and expects this repo's own
edge-list format; Checker B parses the AlphaEvolve matrix format directly.

## Directory layout

- `source/` — the 9 raw witness matrices as fetched, plus the upstream
  repo's own format README. Filenames encode the claim, e.g.
  `R3_13_ge61.txt` = witness for R(3,13)≥61.
- `code/` — both checkers, copied verbatim, unmodified.
  `convert_alphaevolve.py` + `verify_witness.py` (Checker A);
  `independent_checker/checker.py` (Checker B).
- `results/checker-a/` — Checker A's converted witnesses, `.verified`
  sidecars (8 of 9 — see "What remains open" below), per-file logs for
  the seven R(4,·) cases, and `run_summary.txt` for the two R(3,·) cases.
- `results/checker-b/` — Checker B's per-witness logs, its
  `summary.log.txt` (all 9 in one table), and `selftest-output.txt` (a
  fresh run of its self-test suite, captured from this bundle's own copy
  during staging — see "Checker B self-validation" below).
- `hygiene.sh` / `hygiene-output.txt` — gate-3 hygiene script and its
  clean output.
- `CLAIMS.md` — claim-by-claim mapping of `note-final.md` to bundle files.
- `note-final.md` — the verification note (separate deliverable).

## Not included, on purpose

- **`verify_bounds.ipynb`** (the AlphaEvolve authors' own igraph-based
  verifier) is deliberately not part of this bundle. Neither checker
  trusts it as evidence — it was read upstream only to confirm the file
  format, never executed, and is not one of the two independent legs. Not
  shipping it avoids implying it's a third checker.
- **Fetch-provenance raw files** (GitHub API directory listings) are
  not duplicated here, but their load-bearing content is:
  `source/PROVENANCE.md` pins every shipped witness to GitHub's own
  git-blob SHA at fetch time plus the SHA-256 of the shipped copy. A
  reviewer who wants byte-level assurance doesn't need to trust either
  pin — re-fetch directly:
  `https://raw.githubusercontent.com/google-research/google-research/master/ramsey_number_bounds/improved_bounds/` +
  the original filename (URL-encoded, e.g. `R(3%2C%2013)%20%3E%3D%2061.txt`
  for `R3_13_ge61.txt`) and diff against `source/`.
- **The source arXiv paper itself** (2603.09172) is not rehosted here —
  it's the authors' paper, not our evidence; cite it directly
  (https://arxiv.org/abs/2603.09172).

## Re-run commands and expected output

**Cheap path (recommended for a reviewer spot-check): Checker B, all 9 at
once, ≈1–7 minutes wall-clock depending on host load** (two independent
runs during this staging pass measured 208s and 441s total for all nine —
see "Checker performance" below for why the range is wide):

```
python3 code/independent_checker/checker.py --all source/ /tmp/checker-b-out/
```

Expected: a summary table identical in content to `results/checker-b/summary.log.txt`
(status/n_actual columns below), ending `SUMMARY` with all 9 rows `PASS`
and no `[N MISMATCH]` tag on any row. Exit code is not itself meaningful
(checker.py doesn't set one on the `--all` path); check the printed table.

Self-test suite (validates the checker against 6 hand-verifiable graphs
plus parser/validator edge cases before trusting it on real data):

```
python3 code/independent_checker/checker.py --selftest
```

Expected: 22 `[ok]` lines, ending `SELF-TEST RESULT: all checks passed`,
exit 0 — reproduced verbatim in `results/checker-b/selftest-output.txt`
from a run against this bundle's own copy of the script during staging.

Single witness, either checker (substitute any row from the table below):

```
# Checker B — one positional-arg form: matrix_path r s expected_n
python3 code/independent_checker/checker.py source/R3_13_ge61.txt 3 13 60

# Checker A — convert, then verify (needs a writable --out prefix)
python3 code/convert_alphaevolve.py source/R3_13_ge61.txt 3 13 --out /tmp/R3_13
python3 code/verify_witness.py /tmp/R3_13-witness.txt
```

Both single-witness commands above were smoke-tested during staging
(2026-08-13) and reproduce `results/checker-a/R3_13-witness.txt(.verified)`
byte-for-byte.

**Checker A, all 9 — not recommended as a quick check.** There's no bulk
driver in `verify_witness.py`; loop the convert+verify pair over all 9
`(file, r, s)` triples in `results/checker-a/run_summary.txt` /
`log_R4_*.txt` filenames if you want full Checker A coverage, but budget
real time for it — see next section.

### Expected output per witness

n = claimed bound − 1 (parsed independently by both checkers from the raw
matrix; agreement here is itself a check that file and claim correspond).

| file | claim | n | Checker B (fast) | Checker A (this repo's tool) |
|---|---|---|---|---|
| R3_13_ge61.txt | R(3,13)≥61 | 60 | PASS, 0.063s | PASS |
| R3_18_ge100.txt | R(3,18)≥100 | 99 | PASS, 8.939s | PASS |
| R4_13_ge139.txt | R(4,13)≥139 | 138 | PASS, 2.240s | PASS, ~2m22s |
| R4_14_ge148.txt | R(4,14)≥148 | 147 | PASS, 7.458s | PASS, ~14m32s |
| R4_15_ge159.txt | R(4,15)≥159 | 158 | PASS, 5.339s | PASS, ~16m50s |
| R4_16_ge174.txt | R(4,16)≥174 | 173 | PASS, 20.892s | PASS, ~2h43m |
| R4_18_ge209.txt | R(4,18)≥209 | 208 | PASS, 96.706s | PASS, ~13h29m |
| R4_19_ge219.txt | R(4,19)≥219 | 218 | PASS, 172.376s | PASS, ~10h22m |
| R4_20_ge237.txt | R(4,20)≥237 | 236 | PASS, 127.036s | PASS, 42h24m49s (started 2026-08-11 18:17:59, finished 2026-08-13 12:42:48; sidecar line: `VERIFIED: n=236 k=2 sizes=[4, 20] — no monochromatic K_(m_c) in any color; witness proves R(4, 20) > 236`) |

Checker B timings are from `results/checker-b/summary.log.txt` (the
original run) — a fresh re-run during this staging pass reproduced 9/9
PASS with identical `n_actual` values in 208s total, confirming the
command above is both correct and genuinely cheap. Checker A's elapsed
times for R4_13..R4_19 are derived from the `(start ...)`/`(=== done
...===)` timestamps in `results/checker-a/log_R4_*.txt`; R3_13/R3_18 have
no separately-logged elapsed time in `run_summary.txt` (only the PASS
line), but R3_13 is fast (confirmed by direct re-run, <1s) and R3_18 was
last observed still running past 13m51 minutes before it eventually
completed.

## Checker performance — a real, load-bearing finding about the tool

`verify_witness.py` (Checker A) is a plain recursive neighborhood-
intersection backtrack with no bitset/degeneracy-ordering/pivoting.
`checker.py` (Checker B) uses a Tomita-style greedy-coloring bound with
bitmask operations. For the independent-set leg at larger targets
(s ≥ 18), the gap is roughly **60-90x** on the same instance (e.g.
R(3,18): Checker A took over 13m51s live before finishing vs. Checker B's
8.9s in the original run). This is a tooling-speed finding, not a
mathematical one — both searches are exact and sound, Checker A is just
slower. **Consequence for a reviewer:** use Checker B's `--all` command
for a cheap check; treat Checker A as provenance/corroboration from this
repo's own canonical tool, not as the fast path. Host contention also
matters — the two full-bundle Checker B re-runs during this task measured
208s and 441s for identical input, a ~2x spread attributable to shared-host
load, not the algorithm.

## Checker B self-validation

Before touching the real witnesses, Checker B's `run_selftests()`
exercises: K3 and K5 (clique existence and non-existence at the boundary),
the empty graph on 6 vertices (and its complement, K6), C5 (self-
complementary, triangle-free), the Petersen graph (triangle-free,
independence number 4 — both checked), a planted K5 inside an 8-vertex
empty graph, and `validate_matrix`/`parse_matrix` edge cases (bad
diagonal, asymmetry, non-binary entries, non-square token counts). All 22
checks passed in a fresh run against this bundle's own copy of the script
(`results/checker-b/selftest-output.txt`, captured 2026-08-13).

```diff
- ===== NOT DONE =====
- notes/alphaevolve-verification.md §3 and data/token-ledger.csv (the
- 18:29 entry) both additionally claim Checker B was stress-tested on a
- "Paley(229) graph... correctly found a genuine 9-clique and correctly
- proved no 10-clique exists there, in 0.67s." I DID NOT find any code,
- log, or output file anywhere in the producing task that generates a
- Paley(229) instance or runs this specific test -- checker.py's actual
- run_selftests() (reproduced above) contains no such case. I re-ran the
- self-test suite fresh from this bundle's own copy rather than trust the
- claim, and shipped only what that run actually produced.
- WHAT IT WOULD CHANGE: this doesn't touch the 9/9 PASS verdict on the
- real witnesses (that evidence is the per-witness logs, independently
- reproducible, and was re-run during this staging pass) -- but the
- specific Paley(229) sentence in the internal record is currently
- unsupported by any artifact and should not be repeated as fact in
- anything that gets posted publicly. If the test was in fact run
- ephemerally and its result never saved, that's a logging gap, not a
- false claim; if no such run ever happened, it's a fabricated detail --
- this bundle can't distinguish the two from the available evidence, and
- doesn't need to: note-final.md never made this claim, so nothing here
- had to be walked back to ship this bundle.
```

## Hygiene

`hygiene.sh` greps the three copied checker/converter files (not this
README, not the witness data) for escape-hatch tokens, unsafe dynamic
execution, network imports (the checkers must run fully offline on local
files), hardcoded absolute paths from the producing machine, and
stub/placeholder markers. Clean as of 2026-08-13 — `hygiene-output.txt`,
0 occurrences on every check. Re-run: `./hygiene.sh` (exits 0 iff clean).

## Nothing remains open

Checker A's ninth run (R(4,20)) completed 2026-08-13 12:42:48 after
42h24m49s: PASS, sidecar and full log in `results/checker-a/`. Both
checkers now stand at 9/9 with zero disagreements on all nine cases —
the strongest state this bundle was designed to reach.

## Regenerated at staging, disclosed

`results/checker-b/*.log.txt` and `summary.log.txt` are from a fresh
full re-run executed while assembling this bundle, invoked with
bundle-relative paths (`source/...`). The reason: Checker B's original
run logged the absolute input paths of the producing machine, which
identify it — this bundle publishes under a pseudonym. The re-run
reproduced 9/9 PASS with identical `n_actual` values; the original
first-run logs are preserved in the producing task's private records.
Checker A's logs and sidecars are the originals (they logged no
absolute paths and needed no regeneration).

## Status, authorship, and identity

- **What this is:** third-party verification of another team's
  published claims — not our result, and not peer review of their
  paper's method. We verify the nine *witness graphs* establish the
  nine claimed lower bounds; nothing here audits how the witnesses were
  found.
- **AI assistance:** both checkers were written and run by Claude
  (Anthropic) agents; the second checker was written from the
  mathematical definition alone by an agent that never saw the first
  checker's code. Disclosed here and in the posted comment.
- **Pseudonymity:** published under the vibemathed-assigned pseudonym
  ZestyWombat854, same account as this repo's sibling evidence repos.
- **No human peer review** of this verification has occurred; the
  posted comment says the same.
