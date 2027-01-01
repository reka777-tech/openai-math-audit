# Покрытие Comparator: учёт без двойного счёта (снимок корпуса `d8a83e95`, 458 конфигов)

Источники (все — из данных этого репозитория и публичных страниц):

- **MathVet** — pre-referee fidelity-ревью на снимке `4eaee875` (29.10.2026): 419 челленджей, `machine_check`
  pass у 417 (401 `comparator-sandboxed-pass` + 16 `comparator-pass`); сшивка с нашими 458 именами —
  `mathvet_join.json` (417 точных + 1 вложенный + 1 переименованный).
- **Наши прогоны** — 65 конфигов: 37 (`data/verdicts.md`) + 28 (`data/uncovered_results.jsonl`).
- **Andrew Sutherland (MIT)** — `math.mit.edu/~drew/`: 27 из 38 конфигов, остававшихся непокрытыми после MathVet
  и наших первых 37 (458 − (417 + 37 − 34) = 38).
- **Papex Labs** — 27.11.2026, `Sunflower`: Comparator 57567492 с конфигом OpenAI (снимок `3344da59`) + nanoda;
  statement match и axioms pass, Lean kernel accepts, nanoda accepts (unlimited stack).
  Запись: https://github.com/papexlabs/checks/blob/main/audit-oai-math-2026-11-24/RECORD.md ,
  страница: https://papex.org/PXC-627 .

## Свод

| слагаемое | число |
| --- | --- |
| MathVet pass | 417 |
| наши, которых нет у MathVet (65 − 34) | 31 |
| Sutherland сверх MathVet и наших (27 − 20) | 7 |
| Papex сверх всех (Sunflower) | 1 |
| **итого покрыто** | **456 из 458** |
| не покрыто | 2: ArithmeticHierarchy, HodgeConjectureCMAbelianVarieties/main |

## 31 наш конфиг вне MathVet

AlgebraicIndependenceEPi, AlgebraicIndependenceExpPi, Beal, ClassicalABC, ComplexLogarithms,
CurvePeriodApproximation, CurvePeriodSubspace, EffectiveABC, EffectiveVojta, ExponentialPowers,
ExtendedRiemannHypothesis, FermatLastTheorem, HeckeArtin, Hirsch, HoffmanBasis, LinearProgramming,
MinimalFourTermException, MultitapeWeakETH, NearSquareRootMultiplication, PadicLogarithms,
PiPolynomialApproximation, RiemannZetaValues, SharpHigherABC, SmoothPoincareClearing, SubexponentialSAT,
TranscendentalExpExp, TruncatedVojta, UnboundedVojta, VPVNP, YamabeFamily, ZagierMZV.

## 7 конфигов Sutherland сверх MathVet и наших

ComplexFourExponentials, EffectiveZilberPink, FourExponentials, PadicSchanuel, Schanuel,
SchanuelDiscrepancies, SmoothPoincare.

## Papex (1)

Sunflower — 27.11.2026 (см. выше).

## Что осталось непокрытым и почему

- **ArithmeticHierarchy** — Papex 02.12.2026: statement match и axioms pass (nanoda), но ни одно ядро не
  ответило: Lean kernel — машину вернули через 4,3 ч после 10 ч 47 мин сборки; nanoda — stack overflow /
  машина отозвана. Мы свою сборку начинали — на нашем ПК слишком медленно (0,26 модуля/мин → ~месяц).
- **HodgeConjectureCMAbelianVarieties/main** — 33 170 модулей; сборка замыкания у нас идёт, проверок ни у кого
  из известных нам аудитов нет.
