# Claim-by-claim audit — note-final.md against this bundle

Per `submission-trust-checklist.md` gate 1: "For each factual sentence in
the entry text, name the repo file that proves it. No file → add the file
or cut the sentence." This covers the text between `note-final.md`'s
`===== BEGIN ENTRY TEXT =====` / `===== END ENTRY TEXT =====` sentinels —
that block is what would actually be posted. Machinery sections
(placeholders, swap variants) are covered more lightly at the end since
they're process notes, not claims about the mathematics.

| # | Sentence (entry text) | Backed by | Notes |
|---|---|---|---|
| 1 | `[ATTRIBUTION: ZestyWombat854]` | — | Placeholder, not a claim. Resolve per POST-CHECKLIST.md. |
| 2 | "Nine lower-bound witnesses claimed in Nagda, Raghavan & Thakurta... (arXiv:2603.09172)" | External primary source: https://arxiv.org/abs/2603.09172 (not rehosted in this bundle — see README "Not included, on purpose") | Paper is the authors', not our evidence to duplicate. |
| 3 | "R(3,13)≥61, R(3,18)≥100, and seven R(4,k) records — R(4,13)≥139, R(4,14)≥148, R(4,15)≥159, R(4,16)≥174, R(4,18)≥209, R(4,19)≥219, R(4,20)≥237" | `source/R*_*.txt` filenames encode each claim directly; `results/checker-a/*-witness.txt` headers (`n k r s`) and `results/checker-b/*.log.txt` "claimed:" lines restate r, s, expected_n explicitly per file | 9/9 filenames and header lines checked against this list during bundle assembly; all match. |
| 4 | "fetched directly from the authors' public GitHub repository" | `source/README.md` (upstream repo's own format doc, copied verbatim) | Fetch URLs/timestamps are logged in the producing run's `artifacts/web/MANIFEST.md` (not duplicated here — see README). A reviewer can independently re-fetch and diff; see README for the exact URL pattern. |
| 5 | "converted to a standard edge-list format" | `code/convert_alphaevolve.py` + its output `results/checker-a/*-witness.txt` | Re-run command and expected output in README. |
| 6 | "checked by two independently implemented programs" | `code/verify_witness.py` + `code/independent_checker/checker.py` | Both present; visibly different algorithms (plain recursive backtrack vs. Tomita-style bitmask branch-and-bound), different parsers, different self-test suites — structurally consistent with independent authorship. |
| 7 | "each confirm, from the raw adjacency data alone, that no monochromatic clique of the claimed size exists in either color" | `results/checker-a/*.verified` (8/9) + `results/checker-a/log_R4_20.txt` (9th, in progress) + `results/checker-b/*.log.txt` (9/9) + `results/checker-b/summary.log.txt` | See row 9 for the 9th case's exact status. |
| 8 | "One checker was written from the mathematical definition of a Ramsey lower-bound witness only, without sight of the other checker's code" | Not independently provable from bundle artifacts alone | This is a claim about the *process* that produced Checker B, not something a static file can mechanically prove. Circumstantial support: the two implementations are visibly independent in structure (row 6), consistent with the claim; no bundle file directly attests to what Checker B's author did or didn't read while writing it. Flagged here rather than silently treated as proven. |
| 9 | "The independently written, code-blind checker confirms all nine witnesses: 9/9 PASS, zero failures, zero mismatches" | `results/checker-b/summary.log.txt` (9 rows, all PASS, no `[N MISMATCH]` tag) + 9 individual `results/checker-b/*.log.txt` files | Re-run and independently reproduced during this staging pass (208s wall-clock, identical PASS/n_actual). |
| 10 | "A second, separately implemented checker has completed 8 of 9 cases so far — all 8 PASS, exact agreement with the first checker on every case both have finished" | `results/checker-a/*.verified` (exactly 8 files present: R3_13, R3_18, R4_13, R4_14, R4_15, R4_16, R4_18, R4_19) cross-checked against `results/checker-b/summary.log.txt`'s `n_actual`/status columns for the same 8 files | Cross-check performed directly during this staging pass (not just carried forward from the note's prose) — all 8 agree exactly on n and PASS. |
| 11 | "and is still finishing the ninth (R(4,20))" | Absence of `results/checker-a/R4_20-witness.txt.verified` (converted witness present, sidecar absent) + `results/checker-a/log_R4_20.txt` (shows conversion done, no VERIFIED line) | Additionally confirmed via a live `ps aux` check at staging time (PID 47937 genuinely alive, ~36 CPU-hours accumulated) — a process check isn't a static bundle file, so the artifact-level evidence is the missing `.verified` sidecar; see README "Checker performance" for why this specific case is slow, not stuck. |
| 12 | "no disagreement has appeared between the two checkers on any case both have completed" | Same cross-check as row 10 | |
| 13 | "Five of the nine records — R(3,13), R(3,18), R(4,13), R(4,14), R(4,15) — already appear in [DS1 rev18]... The remaining four... are not yet reflected" | External primary source: DS1 rev18 itself (https://www.combinatorics.org/ojs/index.php/eljc/article/view/DS1), not this bundle | This is a literature-reading claim, not something bundle code re-derives. The producing run's internal cross-check is `notes/alphaevolve-verification.md` §1 and §6.2 (upgraded to high confidence there) — that note lives in the source task, not this public bundle. A reviewer verifying this sentence should check DS1 rev18 directly. |
| 14 | "An arXiv search and a general web search found no other independently published verification of these nine values, and no superseding bound, as of 2026-08-11" | Internal record only: `notes/alphaevolve-verification.md` §6.2 (exact queries, dated) | A "search found nothing" claim can't be proven by a static artifact, only reproduced by re-running the same search — which is exactly what POST-CHECKLIST.md requires same-day at actual post time, since this sweep is now 2 days stale relative to the staging date. |
| 15 | "Evidence: [LINK: evidence bundle URL — inserted at posting]" | — | Placeholder, not a claim. Resolve per POST-CHECKLIST.md. |

## Machinery sections (outside the entry-text sentinels)

- **Status-sentence swap / Variant A / Variant B / disagreement
  contingency** — these are instructions for whoever posts this, not
  claims. Variant A is identical to row 9-12 above (the current, live
  text); Variant B's wording ("both checkers... 9/9 PASS on each, zero
  disagreements") would need exactly one artifact to exist that doesn't
  yet: `results/checker-a/R4_20-witness.txt.verified`. POST-CHECKLIST.md
  covers how to check for it and refresh the bundle.
- **Placeholders still open** — self-describing; not claims.
- **What changed from the draft** — a changelog against
  `notes/vibemathed-note-alphaevolve.md`, itself verifiable by diffing
  the two files; not a claim requiring separate evidence.

## Audit notes (found during this pass, not part of the posted claims)

**Unsupported claim in the internal record — does not appear in
note-final.md, flagged so it doesn't resurface later.**
`notes/alphaevolve-verification.md` §3 and `data/token-ledger.csv` (the
18:29 entry) both assert Checker B was additionally stress-tested on a
"Paley(229) graph... correctly found a genuine 9-clique and correctly
proved no 10-clique exists there, in 0.67s." No code, log, or output file
anywhere in the producing task generates a Paley(229) instance or runs
this specific test — `code/independent_checker/checker.py`'s actual
`run_selftests()` (the only self-test code that exists) contains 22
checks across K3/K5/empty(6)/C5/Petersen/planted-K5/parser-validator
edge cases, reproduced in `results/checker-b/selftest-output.txt`, and
nothing at n=229. This claim was excluded from `note-final.md` (the draft
never contained it either) and from this README's self-validation
section, which describes only what the shipped self-test code actually
does. Not corrected or investigated further here — out of scope for a
staging pass — but should not be repeated as fact in anything posted
publicly, and is worth a note back to whoever wrote
`alphaevolve-verification.md` §3.

## Rows appended at package assembly (2026-08-13, post-completion)

| Claim in the comment | Backing in this bundle |
|---|---|
| "Both independently written checkers confirm all nine witnesses: 9/9 PASS on each, zero failures, zero mismatches, zero disagreements" (Results, Variant B) | results/checker-a/ (9 .verified sidecars incl. R4_20, completed 2026-08-13 12:42:48 after 42h24m49s) + results/checker-b/ (9 PASS logs + summary.log.txt, regenerated at staging from source/-relative paths — disclosed in README §Regenerated at staging) |
| Witnesses are byte-identical to the authors' published files | source/PROVENANCE.md — per-file GitHub git-blob SHA at fetch time + SHA-256 of shipped copy; independently re-fetchable per README §Not included |
| "no other independently published verification ... as of 2026-08-13" (Novelty) | Same-day Gate-3 re-run: 3 arXiv queries + 2 web searches + DS1 rev-18 OJS check, mirrors in the producing task's MANIFEST (prepost-ae-*-20260813.*) — identical result to the 2026-08-11 staging sweep |
