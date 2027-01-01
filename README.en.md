# openai-math-audit

*Russian version: [README.md](README.md)*

Independent static audit of the [openai/math](https://github.com/openai/math) corpus (snapshot 15.12.2026),
a sampled semantic re-check via Comparator and a statement audit (all 631 statements parsed; 120 manuscripts
compared) — a "trust map for a 212,000-file Lean corpus".

It does not replace or repeat other audits; our angle is the **dependency-structure map** (where the corpus
is fragile), a mass batch of Comparator runs on a Windows machine, and the layer of "what exactly is written
in the statements".

## What was counted (numbers)

| Metric                                               | Value                            |
| ---------------------------------------------------- | -------------------------------- |
| `.lean` files in `lean/`                             | 212,303                          |
| Lean lines                                           | 37,956,198                       |
| source size                                          | 2.16 GB                          |
| families / manuscripts (CONTENTS.md)                 | 380 / 752                        |
| `main_results` in `lean/formalization.yaml`          | 293 entries in 235 files         |
| comparator configs (JSON in `ComparatorChallenges/`) | 458                              |
| Comparator, our runs                                 | 65 configs / 129 theorems        |
| Comparator coverage (ours ∪ MathVet ∪ Sutherland ∪ Papex) | 456 of 458 (99.6 %)        |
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

### Comparator: 65 configs / 129 theorems (our runs)

`lake env comparator.exe ComparatorChallenges/<Name>.json` → `Your solution is okay!` (Lean kernel; for the two
configs with `enable_nanoda: true` also the independent Rust kernel nanoda v0.4.33).

Three batches:

- **37 configs / 70 theorems** — AmplitudeDamping, ArtinCAT0, PadicLogarithms, ClassicalABC,
  ExtendedRiemannHypothesis, TraceIdealTransportSupport, ArtinParabolicIntersections + 30 small configs
  (batches 1–2: from CommonBasesFPRAS to ForestSpace). Table: `data/verdicts.md`, raw: `data/batch_results.jsonl`.
- **27 configs / 58 theorems** (tier 1–2 follow-up): Hirsch, EffectiveABC, HoffmanBasis, RiemannZetaValues,
  ZagierMZV, AlgebraicIndependenceEPi, AlgebraicIndependenceExpPi, ExponentialPowers, TranscendentalExpExp,
  MinimalFourTermException, ComplexLogarithms, SharpHigherABC, Beal, FermatLastTheorem,
  CurvePeriodApproximation, CurvePeriodSubspace, PiPolynomialApproximation, HeckeArtin, UnboundedVojta,
  TruncatedVojta, EffectiveVojta, VPVNP, YamabeFamily, MultitapeWeakETH, NearSquareRootMultiplication,
  SubexponentialSAT, LinearProgramming. Table: `data/verdicts_extra.md`, raw: `data/uncovered_results.jsonl`.
- **1 config / 1 theorem** — `SmoothPoincareClearing` (`OAI.Geometry.SmoothPoincareClearing.smooth_dimension_four_false`):
  Comparator ran 12.4 h (Lean 4.34.1, mathlib `d13f23b7`, comparator v4.34.0, lean4export v4.34.0; corpus `d8a83e95`),
  the Lean kernel accepted (log: `data/spc_comparator.log`). The first check of this solution
  module that we know of (same statement as `SmoothPoincare`, which Sutherland and Toledo checked; closure build
  — 3637 modules).

**Comparator coverage (our 65 ∪ MathVet 417 ∪ Sutherland 27 ∪ Papex Labs 1) — 456 of 458 configs (99.6 %).**
Accounting without double counting: 417 + 31 ours outside MathVet (34 of our 65 are already theirs) + 7
Sutherland (of his 27, 20 are already ours) + 1 Papex (`Sunflower`: 27 Nov 2026, Comparator with the OpenAI
config + nanoda; the Lean kernel and nanoda accepted; snapshot `3344da59`) = 456. This is about "statement ↔ proof"
pairs, not about whether the statements themselves are right. Lists per term: `data/coverage_accounting.md`. Uncovered: 2 — **ArithmeticHierarchy** (Papex, 2 Dec 2026:
statement and axioms passed, but no kernel answered — machine recalled, nanoda stack overflow) and **nested
Hodge** (33,170 modules; closure build in progress).

Limitations: only the link "challenge statement = type of the solution theorem" (Comparator) was checked, not
whether the statement matches the classical claim. The manifest says `review: unchecked`; of 457 challenge
statements (`.lean` at the top level of `ComparatorChallenges/`), 12 carry an external Formal Conjectures
copyright and 445 do not; in total there are 717 `.lean` files (457 top-level + 260 nested), 267 of which carry
the external copyright. Formally verified ≠ understood.

### Statement audit (20.12.2026)

All 458 configs / 631 theorems parsed; details in `NOTE.en.md`, section "What a 'statement' is here".

- 432/458 configs introduce local `def`/`abbrev` (10,258 `def`, 1,760 `Prop`); 524/631 types reference a local
  `def`, 363 a local `Prop`; average type length 163 → 500 characters.
- `lean/docs/*.md` (253 files) — 510 "Comparator links" rows; 454/457 configs covered, 227/227 outside `main_results`.
- compilation: 457/457 top-level statements + the nested Hodge one — exit 0; 5 triviality probes — none closed.
- text comparison: 120 of 752 articles — 108 match, 12 weaker (10.0 %), no contradictions
  (`data/manuscripts_verdicts.json`: 115 verdicts + 5 manual PDF checks; pool 183 single-paper docs, seed
  20261220/21/22/23; the 12/120 share is for this sample only, not an estimate for all 752).
- layer 1 (30 statements, seed 20261219; after a blind re-check by a second annotator): 15 match, 7 with a
  caveat, 5 weakened, 3 not assessed.
- cross-check with MathVet: 75 manuscripts and 24/30 layer-1 statements — no conflicts (MathVet pre-referee, snapshot `4eaee875`).
- 12 top-level configs carry the Formal Conjectures header; 8/12 are an exact subset of the FC snapshot statements.
- `main_results`: 293 entries → 231 configs; 227 configs outside it; `sources` — 200 papers (the schema does not link them).
- "matches" = "no discrepancy found by one auditor", not a proof of equivalence.

## Priority independent audits

- [yuyauchuncn-dot/openai-math-audit](https://github.com/yuyauchuncn-dot/openai-math-audit) — citation graph, Lean coverage
- [A. Sutherland (MIT)](https://math.mit.edu/~drew/) — independent checks (lean4export, several kernels: Lean default, nanoda, lean4lean, con-leche, con-ron, paranoid): 27 of the 38 that remained uncovered after MathVet and our first 37 configs configs — pass; BSD family (386) — 48/48
- [V. Podoliako — outside reading of the BSD statement files](https://www.alphaxiv.org/abs/2612.outside-reading-openai-bsd-statement-files.pdf) — reading the statement files of family 386, 11 Lean probes; no high/medium concerns
- [ukbiwin-oss/openai-math-verification](https://github.com/ukbiwin-oss/openai-math-verification) — Comparator replication of 4 challenges, second kernel
- [davegoldblatt/openai-zeta-proof-check](https://github.com/davegoldblatt/openai-zeta-proof-check) — zeta 7/8, two kernels
- [unaltuzun/exponential-time-hypothesis-verify](https://github.com/unaltuzun/exponential-time-hypothesis-verify) — ETH, Comparator
- [erenciracioglu-dotcom/openai-math-9-4-lean-check](https://github.com/erenciracioglu-dotcom/openai-math-9-4-lean-check) — ω ≤ 9/4 on Windows
- [Papex Labs](https://papex.org/blog/what-is-lean-what-checked-in-lean-covers) — 55 claims, Comparator on 31 (OpenAI configs, snapshot `3344da59`; [RECORD](https://github.com/papexlabs/checks/blob/main/audit-oai-math-2026-11-24/RECORD.md)): Sunflower — pass (27 Nov, [PXC-627](https://papex.org/PXC-627)), ArithmeticHierarchy — statement/axioms pass, no kernel answered (2 Dec, [PXC-623](https://papex.org/PXC-623))
- [erdosproblemaday.com (P. White)](https://www.erdosproblemaday.com/day/20-openai-sunflower-lean-replayed-and-535-follows) — rebuild and fresh kernel replay of Sunflower (7,315 modules), bridge to Formal Conjectures #20
- [C. Toledo, cert-machine](https://carlostoledo.co/reports/smooth-poincare.html) — Comparator replay of SmoothPoincare (Lean + nanoda), 38 min on a rented machine
- [MathVet](https://math.vet/openai-math) — fidelity table for 373 families (41% "as stated" / 25% narrower / 34% no Lean), Comparator on 417 of 419 challenges of their snapshot (401 sandboxed + 16)
- [HumanLean](https://humanlean.ai) — proof faithfulness (differences in statements and arguments; Navier–Stokes, Quasi-Riemann, 3 openai/math papers, 29 PapersWithLean)
- [Xena Project / K. Buzzard](https://xenaproject.wordpress.com/2026/11/12/and-the-proof-is-checked-in-lean/) — 4-step check standard; 38 of ~290 Lean files do not state the main theorem
- [mrubinst.github.io/openai-erh-lean-check](https://mrubinst.github.io/openai-erh-lean-check) — independent ERH check (1083 modules, five checkers)

## Structure

```
README.md / README.en.md   — repository description (RU / EN)
NOTE.md / NOTE.en.md       — draft notes (RU / EN)
REPORT.md / REPORT.en.md   — full report (RU / EN)
data/graph4_res.json       — fan-in top-100, closure sizes of 235 roots, external imports
data/scan_basic.json       — static scan result (marker counters)
data/batch_results.jsonl   — raw Comparator batch results
data/verdicts.md           — summary table of 37 configs / 70 theorems (batch 1)
data/verdicts_extra.md     — 28 configs / 59 theorems (follow-up)
data/uncovered_results.jsonl — raw Comparator results of the follow-up
data/spc_comparator.log    — Comparator log of the SmoothPoincareClearing run (12.4 h)
data/coverage_accounting.md — coverage accounting 456/458 without double counting (config lists)
data/manuscripts_verdicts.json — 120 manuscript ↔ statement verdicts (108/12)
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
5. Statement compilation check: `lake build ComparatorChallenges` partially fails on Windows while reading `.olean` files — rebuild one by one with `lake env lean`; result: 457/457 top-level + the nested Hodge challenge — exit 0 (warnings only `declaration uses sorry`). Versions: Lean 4.34.1, mathlib `d13f23b7`, comparator v4.34.0, lean4export v4.34.0, nanoda 0.4.33.

## License

Text and scripts — MIT (© 2026 KUBIK LAB / ООО «Кубик Лаб»; author: Gera). The openai/math corpus is Apache-2.0 (theirs); we do not republish it.
