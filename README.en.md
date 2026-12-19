# openai-math-audit

*Russian version: [README.md](README.md)*

Independent static audit of the [openai/math](https://github.com/openai/math) corpus (snapshot 15.12.2026)
and a sampled semantic re-check of formalizations via Comparator.

It does not replace or repeat other audits; our angle is the **dependency-structure map** (where the corpus
is fragile) plus a mass batch of Comparator runs on a Windows machine.

## What was counted (numbers)

| Metric                                               | Value                            |
| ---------------------------------------------------- | -------------------------------- |
| `.lean` files in `lean/`                             | 212,303                          |
| Lean lines                                           | 37,956,198                       |
| source size                                          | 2.16 GB                          |
| families / manuscripts (CONTENTS.md)                 | 380 / 752                        |
| `main_results` in `lean/formalization.yaml`          | 293 entries in 235 files         |
| comparator configs (JSON in `ComparatorChallenges/`) | 458                              |
| `review:` in the manifest                            | `unchecked`, `automation: agent` |
| modules in the import graph (OAI + Comparator)       | 212,301                          |
| import graph edges                                   | 501,112                          |
| modules in the closure of at least one main_result   | 119,635 (56 %)                   |
| median / maximum closure size                        | 103 / 33,170 modules             |

458 configs = 457 JSON files at the top level of `ComparatorChallenges/` + 1 nested
(`HodgeConjectureCMAbelianVarieties/main.json`); 231 configs are mentioned in `main_results`
(230 top-level + the nested one).

### Trust (static scan of the whole corpus)

- `native_decide` / `native_monotonic` / `Lean.ofReduceBool` — **0**
- `implemented_by`, `extern`, `unsafe def` — **0**
- declared axioms — **0** (8 matches are the word in comments)
- `sorry`: 463 files — but in `OAI/` it is only the word in comments; real `sorry`s are in
  `ComparatorChallenges/*.lean` (statement files, by design)
- `admit`: in `OAI/` it is the word in comments and one lemma named `admit`, not a tactic
- `partial def`: 75 files — metaprogramming (tactics/reification), does not affect the kernel

### Shared core (main finding)

Maximum fan-in: **25 of 235 results (10.6 %)** depend on the same modules.
The core for them is 131 modules, of which **109 are in the `OAI.NumberTheory.Transcendence.Tensor.*`
subtree** (157 files, 47,192 lines; "arithmetic tensor geometry"); the rest are `Transcendence.Shared.*`,
`Arith.Place/Geometry`. The core's share of a result's closure ranges from 1.2 % to 43 % (p-adic logarithms);
ABC ~23 %, e+π ~16 %, ERH ~11 %, Schanuel ~2.4 %.

The dependents include ABC (2), ERH (2), Schanuel (2), Beal, FLT, Zagier, p-adic Schanuel, e+π, Vojta (4),
and others. See `data/graph4_res.json` (`fanin_top`, `closure_sizes`).

### Comparator: 37 configs / 70 theorems

`lake env comparator.exe ComparatorChallenges/<Name>.json` → `Your solution is okay!` (Lean default kernel;
for the two configs with `enable_nanoda: true` also the independent Rust kernel nanoda v0.4.33).
Full list of verdicts: `data/verdicts.md`; raw output: `data/batch_results.jsonl`.

What passed: AmplitudeDamping, ArtinCAT0, PadicLogarithms, ClassicalABC, ExtendedRiemannHypothesis,
TraceIdealTransportSupport, ArtinParabolicIntersections + 30 small configs (batches 1–2: from CommonBasesFPRAS
to ForestSpace, see verdicts.md).

Limitations: 37 of 458 configs; only the link "challenge statement = type of the solution theorem"
(Comparator) was checked, not whether the statement matches the classical claim. The manifest says
`review: unchecked`; of 457 challenge statements (`.lean` at the top level of `ComparatorChallenges/`),
12 carry an external Formal Conjectures copyright and 445 do not; in total there are 717 `.lean` files
(457 top-level + 260 nested), 267 of which carry the external copyright. Formally verified ≠ understood.

## Priority independent audits

- [yuyauchuncn-dot/openai-math-audit](https://github.com/yuyauchuncn-dot/openai-math-audit) — citation graph, Lean coverage
- [ukbiwin-oss/openai-math-verification](https://github.com/ukbiwin-oss/openai-math-verification) — Comparator replication of 4 challenges, second kernel
- [davegoldblatt/openai-zeta-proof-check](https://github.com/davegoldblatt/openai-zeta-proof-check) — zeta 7/8, two kernels
- [unaltuzun/exponential-time-hypothesis-verify](https://github.com/unaltuzun/exponential-time-hypothesis-verify) — ETH, Comparator
- [erenciracioglu-dotcom/openai-math-9-4-lean-check](https://github.com/erenciracioglu-dotcom/openai-math-9-4-lean-check) — ω ≤ 9/4 on Windows

## Structure

```
README.md / README.en.md   — repository description (RU / EN)
NOTE.md / NOTE.en.md       — draft notes (RU / EN)
REPORT.md / REPORT.en.md   — full report (RU / EN)
REVIEW.md                  — internal reviewer checklist (RU; not for publication)
data/graph4_res.json       — fan-in top-100, closure sizes of 235 roots, external imports
data/scan_basic.json       — static scan result (marker counters)
data/batch_results.jsonl   — raw Comparator batch results
data/verdicts.md           — summary table of 37 configs / 70 theorems
scripts/graph4.py          — import graph (all import forms: public/private/meta/all) and fan-in
scripts/tensor_share.py    — Tensor core's share of each result's closure
scripts/scan_basic.py      — static trust scan of the corpus
scripts/preflight.py       — static closure check before building
scripts/copy_closure_real.py — copying a closure along actual imports
scripts/batch_compare.py   — pipeline: preflight → lake build → Comparator → jsonl
scripts/ready_roots.py     — which roots are already built / what remains
```

## How to reproduce

1. Download the corpus: `git clone --filter=blob:none --sparse --depth 1 https://github.com/openai/math.git` → `git sparse-checkout set lean`.
2. Lean 4.34.1 (Windows: unpack `lean-4.34.1-windows.zip`), mathlib `d13f23b7` + dependencies pinned as in `lean/lake-manifest.json`; `lake exe cache get` (8908 olean files).
3. The scripts take paths from environment variables: `MATH_RESEARCH` (working folder), `MATH_CORPUS` (path to the clone's `lean/`), `LEAN_PROJECT` (project with mathlib/oleans), `COMPARATOR_EXE`, `LEAN4EXPORT`, `LAKE`.
4. Comparator: the old `leanprover/comparator` v4.34.0 (master requires Lean 4.35 and is declared deprecated) — on Windows without `landrun`: in `Main.lean`, replace the `buildLandrunArgs` wrappers with direct execution (details in `REPORT.md`, §9, and in the "lean-proof-verification" skill).

## License

Text and scripts — MIT (© 2026 KUBIK LAB / ООО «Кубик Лаб»; author: Gera). The openai/math corpus is Apache-2.0 (theirs); we do not republish it.
