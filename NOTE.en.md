# 38 million lines of Lean: what is actually machine-checkable in the openai/math corpus

**A trust map for a 212,000-file Lean corpus**

*(all figures were computed locally — see the `openai-math-audit` repository for data and scripts.
Русская версия: `NOTE.md`)*

In December 2026 OpenAI published `openai/math` on GitHub — hundreds of manuscripts and tens of thousands of
Lean 4 proof files. Legends grew fast: "AI proved the Riemann hypothesis", "AI proved ABC", "everything is
machine-verified". We are not mathematicians — we are programmers with a home PC — and wanted to see what is
really checkable here and how to put numbers on it.

## In short: the trust map

This is a trust map for a 212,000-file Lean corpus. The audit does not answer "are the theorems true"; it answers
"what exactly is checked here, and on what grounds".

- **129 of 631 theorems passed Comparator in our runs** (65 configs of 458: a batch of 37 plus 27 more plus 1):
  the type of the solution theorem equals the challenge statement, the proof (after export via `lean4export`) was
  accepted by the Lean kernel (for 2 configs also by the independent Rust kernel nanoda), no axioms beyond the
  permitted ones. MathVet checked another 417 configs of its snapshot, Andrew Sutherland (MIT) checked 27 of our 38
  uncovered ones, `Sunflower` was checked by Papex Labs (27 Nov 2026: Comparator with the OpenAI config + nanoda,
  both kernels accepted). "Proved exactly as stated in the challenge"; whether the statement itself is right is a
  separate question (see below).
- **All 631 statements were parsed, and 457/457 top-level statements compile** — the condition is written in the
  language without errors. That is "the blueprint is readable", not "the house stands".
- **120 manuscripts** were compared with their statements (5 manually from PDF plus 25+25+25+40 random
  single-paper `lean/docs`; LaTeX sources of the snapshot; criterion: conditions, conclusion, quantifiers and
  constants match in substance): **108 match, 12 are weaker (10.0 %)**, no direct contradiction with the text
  was found; all 12 are self-caveats of the docs. The verdict is one auditor reading statements, not a proof
  that no discrepancies exist in the corpus.
- **Comparator covers 456 of 458 configs (99.6 %)** when our runs (65 configs), MathVet's runs (417 of the 419
  challenge files of their 29 Oct snapshot: 401 sandboxed + 16; lists joined by name: 417 exact + 1 nested +
  1 renamed), the independent checks of Andrew Sutherland (MIT: 27 of the 38 that remained uncovered after MathVet and our first 37 configs ones, several kernels —
  Lean default, nanoda, lean4lean, con-leche, con-ron, paranoid) and one config by Papex Labs (`Sunflower`) are
  combined. **2 configs are not covered:** ArithmeticHierarchy (Papex, 2 Dec 2026: statement and axioms passed,
  but no kernel answered — machine recalled, nanoda stack overflow) and nested Hodge (≈33,170 modules; closure
  build in progress). Accounting without double counting: 417 (MathVet) + 31 ours outside MathVet (the other 34
  of our 65 they already have) + 7 Sutherland (of his 27, 20 are already in ours) + 1 Papex = 456 (lists: `data/coverage_accounting.md`). Coverage is
  about the "statement ↔ proof" pairs, not about whether the statements themselves are right.

Verification is a filter, not a pump: Lean and Comparator do not suggest new theorems, they just do not let an
error pass unnoticed. What they do give: formalization forces precise statements (you see exactly what was
proved), checking replaces "trust the author" with "the kernel accepted it", and definitions/lemmas get reused.

## What we did

We downloaded the corpus (only the `lean/` directory, snapshot 15.12.2026), measured it, ran a static scan over it, built the
import graph (what depends on what), and re-checked a sample of proofs with Comparator — the tool the Lean
community uses to check that a "statement" and a "proof" match. Everything on an ordinary Windows PC; scripts
and numbers are in the `openai-math-audit` repository.

## Scale that you don't see at first glance

- **212,303** Lean files, **37,956,198** lines, 2.16 GB of source. (The import graph has 212,301 modules — two
  fewer: the service files `OAI.lean` and `lakefile.lean`; 10 files with no `import` line enter the graph as
  imported leaves.)
- 380 result families, 752 manuscripts (per `CONTENTS.md`), 458 comparator configs
  (457 at the top level of `ComparatorChallenges/` plus one nested).
- For comparison: the "1.4 million lines" mentioned in videos is one family (Schanuel). The whole corpus is
  27 times larger.

## What "machine-verified" means (and what it does not)

Lean is a proof assistant. A theorem is written as a type, its proof as a term; a small kernel checks that the
term has that type. Besides the rules of the language itself, Lean has a small set of standard axioms; in this
corpus and in Comparator three are permitted: `propext` (extensionality), `Quot.sound` (quotient types) and
`Classical.choice` (classical logic). Everything else must be derived from them.

We scanned the whole corpus for "trust holes":

- `native_decide` / `native_monotonic` (proving by computation in the compiler — adds the trust axiom
  `Lean.ofReduceBool`) — **0**;
- `sorry` / `admit` (placeholders, "I'll prove it later") in solution files — **0** (a raw word search finds
  hundreds of hits, but in `OAI/` those are the English word in comments and one lemma named `admit`, not a
  tactic). Real `sorry`s exist only in challenge files, which hold a statement without a proof — by design;
- declared axioms — **0** (8 matches of the word `axiom` are in comments).

So the scan did not find the listed constructs in the solution files (a limited claim: the scan looks for text
markers, it does not check proofs). But there is an important gap: **Lean does not check that
the statement written down is the statement you meant**. The kernel only sees "this term has this type";
what that type means and whether it is the theorem we were after is not its call.

### How Comparator closes that gap

In the corpus the statement and the proof live in different files: `ComparatorChallenges/<Name>.lean` holds a
single statement (often with `sorry`), while the solution module holds the same theorem with a proof. Without
a separate check they can drift apart: the solution may state a "similar" theorem — with an extra hypothesis, a
different quantifier, a slightly different definition — and Lean will compile that too.

Comparator puts a mechanical examiner between them. From the config (challenge file, solution file, theorem
names, `permitted_axioms`) it exports both environments via `lean4export` and checks three things:

- the type of the theorem in the solution is exactly the one stated in the challenge;
- the proof uses no axioms beyond the permitted ones (`propext`, `Quot.sound`, `Classical.choice`) — that is,
  no `sorry`, no custom axioms, no `native_decide`;
- the exported proof is accepted by the Lean kernel (and for two configs also by the independent Rust kernel nanoda).

Only if all three hold: "Your solution is okay!". The framing matters: the challenge (and its imports) is
trusted, while the solution is the party trying to convince you. The examiner checks the answer against the
exam paper; whether the paper itself is the right one is not its call.

We ran **65 configs / 129 theorems** this way — all passed ("Your solution is okay!"): a first batch of 37
configs / 70 theorems, 27 more configs / 58 theorems (Hirsch, Beal, FLT, ERH, abc, Vojta, Schanuel, VPVNP,
YamabeFamily, MultitapeWeakETH, NearSquareRootMultiplication, SubexponentialSAT, LinearProgramming and others)
and 1 config / 1 theorem — `SmoothPoincareClearing` (Comparator ran 12.4 h on a 3637-module closure; Lean 4.34.1,
mathlib `d13f23b7`, comparator v4.34.0, lean4export v4.34.0, corpus `d8a83e95`; the first
check of this solution module that we know of — the statement is the same as `SmoothPoincare`, which Sutherland
and Toledo checked). Two configs also with the independent Rust kernel (nanoda). Along the way we had to build Comparator on Windows without the Linux
sandbox landrun: in the old comparator (v4.34.0) it is the only Linux-specific part; it is replaced by direct
child-process execution — without file-system isolation (the statement-vs-proof check is unaffected, but for
reproduction on Windows this matters).

An honesty caveat: `lean/formalization.yaml` carries `review: unchecked`. Of the 457 challenge statements
(`ComparatorChallenges/*.lean`), 445 carry no external Formal Conjectures copyright and 12 do; in total
`ComparatorChallenges/` contains 717 `.lean` files (457 top-level + 260 nested), of which 267 carry the
external copyright. The gap remains exactly where the machine does not close it: if the statement itself is
not the classical theorem (wrong function, wrong quantifiers, a missing condition), both sides will agree and
Comparator will not notice. "Formally verified" is not the same as "independently understood and confirmed
by a mathematician".

## What a "statement" is here: the statement audit

After Comparator one question remains: what is actually written in the statements? We parsed all 458 configs / 631 theorems.

| Item | Value |
| --- | --- |
| configs / theorems | 458 / 631 (457 top-level `.lean` + the nested Hodge one) |
| configs with local `def`/`abbrev` | 432 of 458 (10,258 `def`, 1,760 `Prop`) |
| types referencing a local definition | 524 of 631 (a local `Prop` — 363) |
| average type length: without → with local `def` unfolded | 163 → 500 characters |
| `lean/docs/*.md`: result scope + "Comparator links" table | 253 files, 510 rows; 454 of 457 top-level configs and 227 of 227 outside `main_results` are mentioned |

- **A statement is a mini-dictionary.** Nearly every config introduces its own definitions; "reading the theorem"
  means reading them too. There is no "statement → manuscript" link in `formalization.yaml`: it lives in
  `lean/docs/*.md` (Result → `file#L`), and docs honestly say where the formalization is weaker than claimed.
- **The 12 Formal Conjectures files**: 12 top-level configs carry the FC header (not 267 — 267 is all `.lean`
  with the header, including 255 of 260 in the nested Hodge subtree). Against the FC snapshot of 19.12: 8 of 12
  are an exact subset of FC statements, Schanuel is renamed, SmoothPoincare is negated, FLT is not in FC.
- **Statement compilation:** 457/457 top-level challenge modules + the nested Hodge one (260 files) — exit 0.
  Five triviality probes (`simp | decide | omega | trivial`) — none of the statements closed.
- **Comparison with manuscript texts:** 120 articles — 5 manually from PDF (021, 125, 167, 380×2) and 115
  random single-paper `lean/docs` (pool 183, draws without replacement, seed 20261220/20261221/20261222/20261223;
  LaTeX sources of the snapshot). 108 match in substance, **12 are weaker (10.0 %)** (e.g. docs 212: strict
  convexity is outside Lean; docs 009: injectivity instead of bijection); no direct contradiction with the text,
  all 12 are self-caveats of the docs. The 12/120 share is for this sample only, not an estimate for all 752.
- **Another sample — 30 statements of layer 1** (seed 20261219; strata: 10 `main_results` / 10 outside / 10 with
  a local `Prop`; star results excluded): after a blind re-check by a second annotator (14/30 agree, three
  verdicts tightened) — 15 match, 7 with a caveat, 5 weakened, 3 not assessed (auxiliary lemmas). These are not
  the same 30 units as above.
- **Cross-check with MathVet** (their review on the 29 Oct snapshot): 75 of our manuscripts (of 80) and 24 of the
  30 layer-1 statements were laid out against their verdicts — no conflicts; differences are only in the unit of
  account (family/headline vs article). MathVet figures are pre-referee, snapshot `4eaee875`.
- **`main_results` is a hand-written list of "the main":** 293 entries → 231 configs and 235 distinct solution
  files (235 are the roots of the 001 import graph, same snapshot; 231 is the number of comparator configs: 9 configs span 2–3
  files, 6 files are shared by 2 configs). 227 configs are outside the list; the schema does not link
  `main_results` to `sources` (200 papers), and the selection is uneven: the formalized headline results of
  docs 005, 161, 191, 144 are not in main. "Main result" here is not a completeness mark.

## The interesting part: where the corpus has a single point of failure

We built the import graph of all 212,301 modules (501,112 edges) and looked at how many different "main" results
depend on the same code. The picture:

- 56 % (119,635 of the 212,301 graph modules) are in the import closure of at least one of the 235 main results;
- the median result rests on ~103 modules, the heaviest on 33,170;
- **the maximum overlap is 25 results out of 235 (10.6 %)**; all of them rest on the same 131-module core, of
  which 109 are from the `OAI.NumberTheory.Transcendence.Tensor.*` subtree (the subtree has 157 modules,
  ~47 thousand lines). That is the "arithmetic tensor geometry".

The list includes ABC (two versions), the extended Riemann hypothesis (two), Schanuel (two), Beal, FLT, Zagier,
p-adic Schanuel, e+π, Vojta (four) and others. A caveat: this is a shared area of import dependency, not a proof
of causal necessity — importing a module does not mean it takes part in the actual proof. The core's share of
an import closure varies: 43 % for p-adic logarithms, 23 % for ABC, 16 % for e+π, 2.4 % for Schanuel (but that
is still 146 of 5,983 modules).

The point is simple: if there is an error in this 131-module core, or in the definitions it rests on,
all 25 claimed results would have to be checked for dependence on it. "One lemma breaks and everything collapses"
turns from a cliché into a concrete list.

## External context (December 2026)

- **MathVet** (math.vet) — fidelity table for 373 families of its snapshot (29 Oct): 41 % "as stated",
  25 % "narrower", 34 % no Lean; Comparator on 417 of 419 challenges (401 sandboxed + 16). Pre-referee review,
  snapshot `4eaee875`; our verdicts were cross-checked against theirs (no conflicts).
- **Andrew Sutherland (MIT)** — independent checks on `math.mit.edu/~drew` pages (lean4export → isolated
  machines, Lean 4.34.1, several kernels: Lean default, nanoda, lean4lean, con-leche, con-ron, paranoid):
  27 of the 38 that remained uncovered after MathVet and our first 37 configs configs — all pass; on the new BSD family (386, commit `25d68c0`) — 48/48.
- **HumanLean (ETH Zürich)** — proof faithfulness: discrepancies between a paper and its formalization.
- **V. Podoliako, "An outside reading of the statement files of OpenAI's BSD family"** (alphaXiv, 20 Dec) —
  the same angle as our statement audit: reading the statement files of family 386, 11 Lean probes; no high
  or medium concerns, 3 low + 1 informational.
- **ukbiwin-oss/openai-math-verification** — independent Comparator replications of 4 challenges on two
  machines and the second kernel nanoda (13 challenges); `SubexponentialSAT` at `4eaee875` is accepted by
  both kernels.
- **Papex Labs** (papex.org) — 55 claims, Comparator on 31 (OpenAI configs, snapshot `3344da59`; [RECORD](https://github.com/papexlabs/checks/blob/main/audit-oai-math-2026-11-24/RECORD.md)):
  Sunflower — pass (27 Nov, Lean kernel and nanoda; [PXC-627](https://papex.org/PXC-627)), ArithmeticHierarchy —
  statement and axioms pass, but no kernel answered (2 Dec: build 10 h 47 min, machine recalled, nanoda stack
  overflow; [PXC-623](https://papex.org/PXC-623)).
- **erdosproblemaday.com (P. White)** — rebuild and fresh kernel replay of Sunflower (7,315 modules), bridge to
  Formal Conjectures #20; **C. Toledo (cert-machine)** — Comparator replay of `SmoothPoincare` with Lean and
  nanoda (38 min, rented machine).
- **Xena / K. Buzzard** — 4-step check standard; 38 of ~290 Lean files do not state the main theorem;
  **mrubinst** — ERH (5 checkers); **yuyauchuncn-dot** — citation graph; **mathcommunity/oai-math-revised** —
  community corrections and discussions.

## What this is not

- It is **not a proof of correctness** of the corpus: our runs are 65 configs out of 458 (456 of 458 with
  MathVet, Sutherland and Papex), and only at the level of "statement = type of the proven theorem". Comparing a formal
  statement with the classical one is work for a human who knows the field; other independent audits have
  partially done that (see "External context" and the links in the repo).
- It is **not "AI solved the Riemann hypothesis"**: what is proved is a formal statement; what it means and
  whether it is meaningful is a separate question, for mathematicians.
- It is **not a reason to believe or disbelieve**: the corpus is open, the tools are free, anyone can check it on
  their machine; on ours (Windows 10, i5-13600K, 32 GB RAM, Lean 4.34.1) it took 15 minutes for the first module and about
  an hour for a batch of 16 configs.
- It is **not a proof of equivalence of statements**: "matches" in the statement audit means "one auditor found
  no discrepancy", not "the statements are proved equivalent" (part of the verdicts was re-checked by a second
  annotator: on 40 docs rows, initial agreement 34/40; after adjudicating six disputed cases 39/40; the remaining
  disputed one (D22) was resolved separately — final 40/40; this is a different sample from the 30 layer-1
  statements, do not add them up).

## What remains

- 2 of 458 configs are not covered by Comparator: **ArithmeticHierarchy** (Papex: statement and axioms passed,
  but no kernel answered) and the **nested Hodge** one (33,170 modules; closure build in progress).
- Of 631 theorems, 129 are machine-checked by our runs (65 configs; plus 417 configs by MathVet, 27 by
  Sutherland and 1 by Papex); of the 752 manuscripts, 120 were compared with statements. The rest is a sample, not a full pass;
  verdicts are a reading of statements and texts (one auditor plus a second annotator).
- OpenAI's own `review: unchecked` is an invitation to statement review. Until someone closes it,
  "formalized" remains a weaker claim than "verified".

Data, scripts and verdicts are in the `openai-math-audit` repository; it also links other independent
audits, done earlier and in parallel. All figures refer to the `lean/` snapshot of 15.12.2026 (commit
`d8a83e95…`); the Formal Conjectures snapshot is `052e410` (19.12.2026). After our snapshot openai/math
published commit `25d68c0` (19–20 Dec: family 386, BSD, +4 manuscripts and +45 configs) — it is not in
our figures.
