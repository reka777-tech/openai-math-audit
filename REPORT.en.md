# openai/math: an independent static audit of the corpus (interim report)

Date: 17.12.2026. Author: Gera. Non-commercial research "for interest".
Russian version: [REPORT.md](REPORT.md)

## 1. What was counted and how

- Mirror: `github.com/openai/math`, commit 15.12.2026 (main branch), sparse clone of the `lean/` directory (213,050 files).
- Tools: `rg` (imports), Python (graph, statistics), Lean 4.34.1 locally (building and axioms).
- Scripts and data: the experiment's working folder `math-research/` (`graph4.py`, `scan_basic.py`,
  `tensor_share.py`, `data/imports3.txt`, `graph4_*.pkl`, `JOURNAL.md`); `scripts/` and `data/` were
  transferred into the public repository.

## 2. Scale (measured)

| Metric                                            | Value                                            |
| ------------------------------------------------- | ------------------------------------------------ |
| `.lean` files                                     | **212,303**                                      |
| Lean lines                                        | **37,956,198**                                   |
| source size                                       | 2.16 GB                                          |
| result families / manuscripts                     | 380 / 752 (CONTENTS.md)                          |
| `main_results` in formalization.yaml              | 293 entries in 235 files                         |
| comparator configs (JSON)                         | 458 (457 top-level + 1 nested)                   |
| `.lean` in `ComparatorChallenges/` (incl. nested) | 717 (457 top-level + 260 nested)                 |
| statement review                                  | `review: status: unchecked`, `automation: agent` |

458 JSON configs = 457 at the top level of `ComparatorChallenges/` + the nested `HodgeConjectureCMAbelianVarieties/main.json`;
`formalization.yaml` mentions 231 configs (230 top-level + the nested `main`), 227 top-level ones are not mentioned.
In total `ComparatorChallenges/` has 717 `.lean` files (457 top-level + 260 nested).

## 3. "Trust": static scan of the whole corpus

- `native_decide` / `native_monotonic` / `Lean.ofReduceBool` — **0**
- `implemented_by`, `extern`, `unsafe def` — **0**
- `axiom` (real declarations) — **0** (8 matches are the word in comments)
- `sorry`: 463 files — but in `OAI/` there are 5 matches and all of them are the word in comments;
  real `sorry`s are in `ComparatorChallenges/` (statement files, by design)
- `admit`: in `OAI/` it is the word in comments and one lemma named `admit`, not a tactic
- `partial def`: 75 files — metaprogramming (tactics/reification), does not affect the kernel

## 4. Import graph and the shared core

- 212,301 modules, 501,112 edges (after a fix: Lean 4.34 has `meta import` —
  60 lines that the first scan missed).
- In the closure of at least one of the 235 main_results — **119,635 modules (56%)**.
- Closures: median **103** modules, maximum **33,170** (Hodge CM abelian varieties
  Solution), then Hierarchy.Strict 21,408, ZilberPink.EffectiveTheorems 13,517.
- Maximum fan-in — **25 of 235 results (10.6%)**.
  The core for these 25: 131 modules, of which 109 are the `OAI.NumberTheory.Transcendence.Tensor.*` subtree
  (157 files, 47,192 lines); the rest are `Transcendence.Shared.*`, `Arith.Place/Geometry`.
- Tensor core's share of a result's closure: from 1.2% (ZilberPink) to **43%** (p-adic logarithms),
  ABC ~23%, e+π ~16%, extended RH ~11%, Schanuel ~2.4% (with its 5,983 modules that is still 146).
- Fragility: one error in these 157 files potentially affects 25 claimed results,
  including ABC, ERH, Schanuel, Beal, FLT, Zagier.

## 5. Local builds (Lean 4.34.1, mathlib @ d13f23b7, Windows 10)

| Result                                             | Modules | Time   | Axioms                                |
| -------------------------------------------------- | ------- | ------ | ------------------------------------- |
| `OAI.GAD.main` (channel capacity)                  | 35      | 933 s  | propext, Classical.choice, Quot.sound |
| `OAI.ArtinCAT0.main`                               | 20      | 757 s  | the same                              |
| `OAI.NumberTheory.Transcendence.PadicLogarithms.*` | 293     | 227 s* | the same (3 declarations)             |

\* after other modules had been built earlier; includes the Tensor.* core.

## 6. Corpus history: acknowledged errors

- 07.10.2026: **3 manuscripts** withdrawn (a sign error in the stabilization-trace argument),
  **14** manuscripts fixed, 13 references updated; formalized 300/719 ≈ 42%.
- 29.10.2026: formalization fix (namespace mismatch in the Comparator challenge/solution).
- 26.10: formalization of Hodge CM, local smoothing, ETH false.
- 23.11: VP ≠ VNP. 24.11: 9 manuscripts (incl. matrix mult exponent 9/4, strongly poly LP).
- 04.12: 6 manuscripts on exotic S⁴ (smooth Poincaré).
- 12.12: 12 manuscripts (Transcendence ×8, Diophantine ×3, ERH ×1).
- 14.12: 4 manuscripts (Beal, ERM, adelic comparison, heights).

## 7. Risks and open questions

- Challenge statements: of 457 challenge statements (`ComparatorChallenges/*.lean`), 12 carry an external
  Formal Conjectures copyright and 445 do not; in total `ComparatorChallenges/` has 717 `.lean` files
  (457 top-level + 260 nested), 267 of which carry the external copyright → for most of them there is no
  independent party in the "statement ↔ proof" pair yet; `review: unchecked`.
- Semantic comparison of statements (Comparator) was done on a sample: **37 configs / 70 theorems**
  (see §9); the remaining 421 configs were not checked.
- Checked on a sample: 3 results built, ~6 statements read by eye (the textual comparison itself — before Comparator).
- 227 auxiliary top-level configs are a separate layer, not examined by formal criteria.

## 8. What could become a takeaway

- The observation "25 of 235 results rest on one 157-file core" is a measurable fact
  that is absent from public reviews.
- The method "static trust audit + import graph + #print axioms" is a reproducible recipe
  (already written up in the `lean-proof-verification` skill).
- Next step, if we continue: (a) finish Comparator for the small-closure tier (≥30 modules — the next tier),
  (b) a manual audit of the statements of the 10 main results, (c) writing up the note/video.

## 9. Comparator: semantic comparison of statements (done locally on Windows)

- Built `leanprover/comparator` v4.34.0 with our Lean 4.34.1, with a patch: the `landrun` sandbox (Linux) is replaced by direct execution of child processes. Build 101 s; `lean4export` — from the pin.
Runs of `lake env comparator.exe ComparatorChallenges/<Name>.json`:

| Config                    | Theorems | Time   | Verdict                |
| ------------------------- | -------- | ------ | ---------------------- |
| AmplitudeDamping          | 1        | ~2 min | Your solution is okay! |
| ArtinCAT0                 | 1        | 89 s   | Your solution is okay! |
| PadicLogarithms           | 6        | 364 s  | Your solution is okay! |
| ClassicalABC              | 3        | 473 s  | Your solution is okay! |
| ExtendedRiemannHypothesis | 3        | 766 s  | Your solution is okay! |

- Meaning: the challenge statements (statement files from `ComparatorChallenges/`) match the types of the solution theorems, the axioms are within the permitted set, the Lean kernel accepted the export. This is no longer "it compiles" but a semantic check of the statement — the narrowest spot in formalizations.

### Batch 1 (18.12.2026): 16 configs with small closures

`batch_compare.py batch1.txt`: preflight along actual imports → one build of 30 targets → Comparator per config.
- **14 configs OK** ("Your solution is okay!"), 17 theorems: CommonBasesFPRAS, LogBrunnMinkowski, IndependentProducts (4 th.),
  PlaneColoring, MidpointLenses, DoublingHilbert, AbhyankarSathaye, CHObstruction, OneWayLiveness, MatchingEntropy,
  GrahamSpherical, TwoWayComplementation, ConjugatePoints, ForestSpace.
- 1 config (TraceIdealTransportSupport): the Lean kernel accepted it at first, but `enable_nanoda: true` required a second kernel.
  nanoda installed: the ready-made v0.2.0 did not fit (old config), so `nanoda_lib` master (v0.4.33) was built from sources
  (Rust 1.100.1 gnu) → run: "nanoda kernel accepts the solution" + "Lean default kernel accepts the solution" +
  "Your solution is okay!" (17 theorems).
- The second (and last) config with `enable_nanoda: true` — ArtinParabolicIntersections (4 theorems, the solution is 782 modules):
  built (after 3 attempts — an I/O flake with 20 parallel lean processes on heavy modules), then both kernels accepted it.
  All nanoda configs are closed.
- Total after batch 1: **21 configs / 52 theorems** (the first 5 — 14 th.; batch 1 — 16 configs: 14 configs/17 th. + TraceIdealTransportSupport 17 th. + ArtinParabolicIntersections 4 th.).

### Batch 2 (18.12.2026): 16 configs, closures of 11–30 modules

- **16 of 16 OK**: SurfaceConeCandidateSupport, CartierChartCompactnessSupport, DeligneDrinfeld, BoundedRecovery, QACParity,
  GotsmanLinial, RegularParity, BackwardIntertwiners, AsymptoticallyMinimalLittlewood, InfiniteMatroid, SubsphereCurrent,
  ChoicelessPolynomialTime, DaugavetModuli, EuclideanRamsey, CompactBanach, SingleFold.
- Total Comparator: **37 configs / 70 theorems** (the first 5 — 14 th.; batch 1 — 16 configs / 38 th.;
  batch 2 — 16 configs / 18 th.); both nanoda configs were checked by two kernels (Lean + nanoda).
