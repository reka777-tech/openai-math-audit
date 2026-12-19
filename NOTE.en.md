# 38 million lines of Lean: what is actually machine-checkable in the openai/math corpus

*(draft note; all figures were computed locally — see the `openai-math-audit` repository for data and scripts.
Русская версия: `NOTE.md`)*

In December 2026 OpenAI published `openai/math` on GitHub — hundreds of manuscripts and tens of thousands of
Lean 4 proof files. Legends grew fast: "AI proved the Riemann hypothesis", "AI proved ABC", "everything is
machine-verified". We are not mathematicians — we are programmers with a home PC — and wanted to see what is
really checkable here and how to put numbers on it.

## What we did

We downloaded the corpus (only the `lean/` directory), measured it, ran a static scan over it, built the
import graph (what depends on what), and re-checked a sample of proofs with Comparator — the tool the Lean
community uses to check that a "statement" and a "proof" match. Everything on an ordinary Windows PC; scripts
and numbers are in the `openai-math-audit` repository.

## Scale that you don't see at first glance

- **212,303** Lean files, **37,956,198** lines, 2.16 GB of source.
- 380 result families, 752 manuscripts (per `CONTENTS.md`), 458 comparator configs
  (457 at the top level of `ComparatorChallenges/` plus one nested).
- For comparison: the "1.4 million lines" mentioned in videos is one family (Schanuel). The whole corpus is
  27 times larger.

## What "machine-verified" means (and what it does not)

Lean is a proof assistant. A theorem is written as a type, its proof as a term; a small kernel checks that the
term has that type. There are three standard axioms (classical logic, extensionality, quotient types);
everything else must be derived from them.

We scanned the whole corpus for "trust holes":

- `native_decide` / `native_monotonic` (proving by computation in the compiler — adds the trust axiom
  `Lean.ofReduceBool`) — **0**;
- `sorry` / `admit` (placeholders, "I'll prove it later") in solution files — **0** (a raw word search finds
  hundreds of hits, but in `OAI/` those are the English word in comments and one lemma named `admit`, not a
  tactic). Real `sorry`s exist only in challenge files, which hold a statement without a proof — by design;
- declared axioms — **0** (8 matches of the word `axiom` are in comments).

So on the "formal cleanliness" level the corpus is tidy. But there is an important gap: **Lean does not check that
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
- the export is accepted by the Lean kernel (and for two configs also by the independent Rust kernel nanoda).

Only if all three hold: "Your solution is okay!". The framing matters: the challenge (and its imports) is
trusted, while the solution is the party trying to convince you. The examiner checks the answer against the
exam paper; whether the paper itself is the right one is not its call.

We ran **37 configs / 70 theorems** this way — all passed ("Your solution is okay!"), and two configs also with
the independent Rust kernel (nanoda). Along the way we had to build Comparator on Windows without the Linux
sandbox landrun: in the old comparator (v4.34.0) it is the only Linux-specific part.

An honesty caveat: `lean/formalization.yaml` carries `review: unchecked`. Of the 457 challenge statements
(`ComparatorChallenges/*.lean`), 445 carry no external Formal Conjectures copyright and 12 do; in total
`ComparatorChallenges/` contains 717 `.lean` files (457 top-level + 260 nested), of which 267 carry the
external copyright. The gap remains exactly where the machine does not close it: if the statement itself is
not the classical theorem (wrong function, wrong quantifiers, a missing condition), both sides will agree and
Comparator will not notice. "Formally verified" is not the same as "independently understood and confirmed
by a mathematician".

## The interesting part: where the corpus has a single point of failure

We built the import graph of all 212,301 modules (501,112 edges) and looked at how many different "main" results
depend on the same code. The picture:

- 56 % of modules are in the import closure of at least one of the 235 main results;
- the median result rests on ~103 modules, the heaviest on 33,170;
- **the maximum overlap is 25 results out of 235 (10.6 %)**; all of them rest on the same 131-module core, of
  which 109 are the `OAI.NumberTheory.Transcendence.Tensor.*` subtree (157 files, ~47 thousand lines). That is
  the "arithmetic tensor geometry".

The list includes ABC (two versions), the extended Riemann hypothesis (two), Schanuel (two), Beal, FLT, Zagier,
p-adic Schanuel, e+π, Vojta (four) and others. The core's share of a proof varies: 43 % of the closure for
p-adic logarithms, 23 % for ABC, 16 % for e+π, 2.4 % for Schanuel (but that is still 146 of 5,983 modules).

The point is simple: if there is an error in this 131-module core, or in the definitions it rests on,
25 claimed results are up for re-examination at once. "One lemma breaks and everything collapses" turns from a
cliché into a concrete list.

## What this is not

- It is **not a proof of correctness** of the corpus: 37 configs out of 458, and only at the level of
  "statement = type of the proven theorem". Comparing a formal statement with the classical one is work for a
  human who knows the field; other independent audits have partially done that (links in the repo).
- It is **not "AI solved the Riemann hypothesis"**: what is proved is a formal statement; what it means and
  whether it is meaningful is a separate question, for mathematicians.
- It is **not a reason to believe or disbelieve**: the corpus is open, the tools are free, anyone with 32 GB of
  RAM can check it (15 minutes for the first module, about an hour for a batch of 16 configs on our machine).

## What remains

- 421 of 458 configs were not checked — those are larger closures (up to 6,000 modules) and other disciplines.
- OpenAI's own `review: unchecked` is an invitation to statement review. Until someone closes it,
  "formalized" remains a weaker claim than "verified".

Data, scripts and verdicts are in the `openai-math-audit` repository; it also links five other independent
audits, done earlier and in parallel.
