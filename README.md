# openai-math-audit

*English version: [README.en.md](README.en.md)*

Независимый статический аудит корпуса [openai/math](https://github.com/openai/math) (снимок 15.12.2026),
выборочная семантическая перепроверка формализаций через Comparator и аудит формулировок (разбор всех 631 постановки,
сверка с текстом 120 рукописей) — «карта доверия к корпусу из 212 тысяч файлов Lean».

Не заменяет и не повторяет чужие аудиты; наш угол — **карта структуры зависимостей** (где сосредоточена
хрупкость корпуса), массовая партия Comparator-прогонов на Windows-машине и слой «что именно записано в постановках».

## Что посчитано (числа)

| Метрика                                              | Значение                         |
| ---------------------------------------------------- | -------------------------------- |
| `.lean`-файлов в `lean/`                             | 212 303                          |
| строк Lean                                           | 37 956 198                       |
| объём исходников                                     | 2,16 ГБ                          |
| семейств / рукописей (CONTENTS.md)                   | 380 / 752                        |
| `main_results` в `lean/formalization.yaml`           | 293 записи в 235 файлах          |
| comparator-конфигов (JSON в `ComparatorChallenges/`) | 458                              |
| Comparator: наши прогоны                             | 65 конфигов / 129 теорем         |
| Comparator: покрытие (наши ∪ MathVet ∪ Sutherland ∪ Papex) | 456 из 458 (99,6 %)        |
| `review:` в манифесте                                | `unchecked`, `automation: agent` |
| модулей в графе импортов (OAI + Comparator)          | 212 301                          |
| рёбер графа импортов                                 | 501 112                          |
| модулей в замыкании хотя бы одного main_result       | 119 635 (56 %)                   |
| медиана / максимум размера замыкания                 | 103 / 33 170 модулей             |

458 конфигов = 457 JSON в корне `ComparatorChallenges/` + 1 вложенный (`HodgeConjectureCMAbelianVarieties/main.json`);
в `main_results` упомянут 231 конфиг (230 из корня + вложенный).

### Доверие (статический скан всего корпуса)

- `native_decide` / `native_monotonic` / `Lean.ofReduceBool` — **0**
- `implemented_by`, `extern`, `unsafe def` — **0**
- объявленных аксиом — **0** (8 совпадений — слово в комментариях)
- `sorry`: 463 файла — но в `OAI/` это только слово в комментариях; настоящие `sorry` — в
  `ComparatorChallenges/*.lean` (statement-файлы, так и задумано)
- `admit`: в `OAI/` — слово в комментариях и одна лемма с именем `admit`, не тактика
- `partial def`: 75 файлов — метапрограммирование (тактики/реификация), на ядро не влияет

### Общее ядро (главная находка)

Максимальный fan-in: **25 результатов из 235 (10,6 %)** зависят от одних и тех же модулей.
Ядро для них — 131 модуль, из них **109 в поддереве `OAI.NumberTheory.Transcendence.Tensor.*`**
(157 файлов, 47 192 строки; «арифметическая геометрия тензоров»), остальные — `Transcendence.Shared.*`,
`Arith.Place/Geometry`. Доля ядра в замыкании результата — от 1,2 % до 43 % (у p-адических логарифмов);
ABC ~23 %, e+π ~16 %, ERH ~11 %, Шанюэль ~2,4 %.

В списке зависимых — ABC (2), ERH (2), Шанюэль (2), Бил, ВТФ, Загир, пад-Шанюэль, e+π, Войта (4) и др.
См. `data/graph4_res.json` (`fanin_top`, `closure_sizes`).

### Comparator: 65 конфигов / 129 теорем (наши прогоны)

`lake env comparator.exe ComparatorChallenges/<Name>.json` → `Your solution is okay!` (ядро Lean; для двух
конфигов с `enable_nanoda: true` — ещё и независимое Rust-ядро nanoda v0.4.33).

Три партии:

- **37 конфигов / 70 теорем** — AmplitudeDamping, ArtinCAT0, PadicLogarithms, ClassicalABC,
  ExtendedRiemannHypothesis, TraceIdealTransportSupport, ArtinParabolicIntersections + 30 малых конфигов
  (батчи 1–2: от CommonBasesFPRAS до ForestSpace). Таблица: `data/verdicts.md`, сырьё: `data/batch_results.jsonl`.
- **27 конфигов / 58 теорем** (добор яруса 1–2): Hirsch, EffectiveABC, HoffmanBasis, RiemannZetaValues,
  ZagierMZV, AlgebraicIndependenceEPi, AlgebraicIndependenceExpPi, ExponentialPowers, TranscendentalExpExp,
  MinimalFourTermException, ComplexLogarithms, SharpHigherABC, Beal, FermatLastTheorem,
  CurvePeriodApproximation, CurvePeriodSubspace, PiPolynomialApproximation, HeckeArtin, UnboundedVojta,
  TruncatedVojta, EffectiveVojta, VPVNP, YamabeFamily, MultitapeWeakETH, NearSquareRootMultiplication,
  SubexponentialSAT, LinearProgramming. Таблица: `data/verdicts_extra.md`, сырьё: `data/uncovered_results.jsonl`.
- **1 конфиг / 1 теорема** — `SmoothPoincareClearing` (`OAI.Geometry.SmoothPoincareClearing.smooth_dimension_four_false`):
  Comparator шёл 12,4 ч (Lean 4.34.1, mathlib `d13f23b7`, comparator v4.34.0, lean4export v4.34.0; корпус `d8a83e95`),
  ядро Lean приняло (лог — `data/spc_comparator.log`). Первая известная нам проверка этого
  solution-модуля (утверждение то же, что у `SmoothPoincare`, который проверяли Sutherland и Toledo; сборка
  замыкания — 3637 модулей).

**Покрытие Comparator (наши 65 ∪ MathVet 417 ∪ Sutherland 27 ∪ Papex Labs 1) — 456 из 458 конфигов (99,6 %).**
Счёт без двойного учёта: 417 + 31 наших вне MathVet (34 из 65 у MathVet уже есть) + 7 Sutherland
(из его 27 — 20 уже наши) + 1 Papex (`Sunflower`: 27.11.2026, Comparator с конфигом OpenAI + nanoda; Lean-ядро
и nanoda приняли; снимок `3344da59`) = 456. Это про пары «постановка ↔ доказательство», а не про правильность
самих постановок. Списки конфигов по слагаемым — `data/coverage_accounting.md`.
Не покрыто 2: **ArithmeticHierarchy** (Papex 02.12.2026: statement и аксиомы pass, но ни одно ядро не ответило —
машину отозвали, nanoda stack overflow) и **вложенный Hodge** (33 170 модулей; сборка замыкания в работе).

Ограничения: проверялась только связка «challenge-постановка = тип теоремы решения» (Comparator), а не
соответствие постановки классическому утверждению. В манифесте — `review: unchecked`; из 457
challenge-формулировок (`.lean` в корне `ComparatorChallenges/`) внешний копирайт Formal Conjectures у 12,
у 445 его нет; всего 717 `.lean` (457 в корне + 260 вложенных), внешний копирайт у 267. Формально проверено ≠ понято.

### Аудит формулировок (20.12.2026)

Разобраны все 458 конфигов / 631 теорема; подробно — в `NOTE.md`, раздел «Что такое «постановка»: аудит формулировок».

- 432/458 конфигов вводят локальные `def`/`abbrev` (10 258 `def`, 1 760 `Prop`); 524/631 типов ссылаются на
  локальный `def`, 363 — на локальный `Prop`; средняя длина типа 163 → 500 знаков.
- `lean/docs/*.md` (253 файла) — 510 строк «Comparator links»; покрытие 454/457 конфигов и 227/227 вне `main_results`.
- компиляция: 457/457 корневых постановок + вложенный Hodge — exit 0; 5 проб на тривиальность — ни одна не закрылась.
- сверка с текстами: 120 статей из 752 — 108 соответствуют, 12 слабее (10,0 %), расхождений нет
  (`data/manuscripts_verdicts.json`: 115 вердиктов + 5 ручных по PDF; пул 183 однопапочных docs, seed
  20261220/21/22/23; доля 12/120 — по этой выборке, не оценка по всем 752).
- слой 1 (30 формулировок, seed 20261219; после слепой перепроверки вторым разметчиком): 15 соответствуют,
  7 с оговоркой, 5 ослаблено, 3 не оценивались.
- сверка с MathVet: 75 рукописей и 24/30 формулировок слоя 1 — конфликтов нет (MathVet pre-referee, снимок `4eaee875`).
- 12 корневых конфигов с заголовком Formal Conjectures; 8/12 — точное подмножество формулировок FC-снимка.
- `main_results`: 293 записи → 231 конфиг; 227 конфигов вне него; `sources` — 200 статей (схема поля связь не задаёт).
- «соответствует» = «расхождений не найдено одним аудитором», не доказательство эквивалентности.

## Приоритетные независимые аудиты

- [yuyauchuncn-dot/openai-math-audit](https://github.com/yuyauchuncn-dot/openai-math-audit) — граф цитирований, покрытие Lean
- [A. Sutherland (MIT)](https://math.mit.edu/~drew/) — независимые проверки (lean4export, несколько ядер: Lean default, nanoda, lean4lean, con-leche, con-ron, paranoid): 27 из 38, остававшихся непокрытыми после MathVet и наших первых 37 конфигов — pass; семейство BSD (386) — 48/48
- [V. Podoliako — outside reading of the BSD statement files](https://www.alphaxiv.org/abs/2612.outside-reading-openai-bsd-statement-files.pdf) — чтение statement-файлов семейства 386, 11 Lean-проб; high/medium замечаний нет
- [ukbiwin-oss/openai-math-verification](https://github.com/ukbiwin-oss/openai-math-verification) — Comparator-репликации 4 челленджей, второе ядро
- [davegoldblatt/openai-zeta-proof-check](https://github.com/davegoldblatt/openai-zeta-proof-check) — zeta 7/8, два ядра
- [unaltuzun/exponential-time-hypothesis-verify](https://github.com/unaltuzun/exponential-time-hypothesis-verify) — ETH, Comparator
- [erenciracioglu-dotcom/openai-math-9-4-lean-check](https://github.com/erenciracioglu-dotcom/openai-math-9-4-lean-check) — ω ≤ 9/4 на Windows
- [Papex Labs](https://papex.org/blog/what-is-lean-what-checked-in-lean-covers) — 55 заявлений, Comparator по 31 (конфиги OpenAI, снимок `3344da59`; [RECORD](https://github.com/papexlabs/checks/blob/main/audit-oai-math-2026-11-24/RECORD.md)): Sunflower — pass (27.11, [PXC-627](https://papex.org/PXC-627)), ArithmeticHierarchy — statement/аксиомы pass, ядра не ответили (02.12, [PXC-623](https://papex.org/PXC-623))
- [erdosproblemaday.com (P. White)](https://www.erdosproblemaday.com/day/20-openai-sunflower-lean-replayed-and-535-follows) — пересборка и свежий kernel replay Sunflower (7315 модулей), мост к Formal Conjectures #20
- [C. Toledo, cert-machine](https://carlostoledo.co/reports/smooth-poincare.html) — Comparator-реплей SmoothPoincare (Lean + nanoda), 38 мин на арендованной машине
- [MathVet](https://math.vet/openai-math) — fidelity-таблица по 373 семействам (41% «as stated» / 25% narrower / 34% без Lean), Comparator на 417 из 419 челленджей своего снимка (401 sandboxed + 16)
- [HumanLean](https://humanlean.ai) — proof-faithfulness (расхождения в формулировках и аргументах; Navier–Stokes, Quasi-Riemann, 3 статьи openai/math, 29 PapersWithLean)
- [Xena Project / K. Buzzard](https://xenaproject.wordpress.com/2026/11/12/and-the-proof-is-checked-in-lean/) — 4 шага проверки; 38 из ~290 Lean-файлов не формулируют главную теорему
- [mrubinst.github.io/openai-erh-lean-check](https://mrubinst.github.io/openai-erh-lean-check) — независимая проверка ERH (1083 модуля, пять чекеров)

## Структура

```
README.md / README.en.md   — описание репозитория (RU / EN)
NOTE.md / NOTE.en.md       — черновики заметки (RU / EN)
REPORT.md / REPORT.en.md   — полный отчёт (RU / EN)
data/graph4_res.json       — fan-in топ-100, размеры замыканий 235 корней, внешние импорты
data/scan_basic.json       — результат статического скана (счётчики маркеров)
data/batch_results.jsonl   — сырые результаты Comparator-батчей
data/verdicts.md           — сводная таблица 37 конфигов / 70 теорем (партия 1)
data/verdicts_extra.md     — 28 конфигов / 59 теорем (добор)
data/uncovered_results.jsonl — сырые результаты добора (Comparator)
data/spc_comparator.log    — лог Comparator-прогона SmoothPoincareClearing (12,4 ч)
data/coverage_accounting.md — учёт покрытия 456/458 без двойного счёта (списки конфигов)
data/manuscripts_verdicts.json — 120 вердиктов «рукопись ↔ постановка» (108/12)
scripts/graph4.py          — граф импортов (все формы import: public/private/meta/all) и fan-in
scripts/tensor_share.py    — доля Tensor-ядра в замыкании каждого результата
scripts/scan_basic.py      — статический trust-скан корпуса
scripts/preflight.py       — статическая проверка замыкания перед сборкой
scripts/copy_closure_real.py — копирование замыкания по фактическим импортам
scripts/batch_compare.py   — конвейер: preflight → lake build → Comparator → jsonl
scripts/ready_roots.py     — какие корни уже собраны / что осталось
```

## Как воспроизвести

1. Скачать корпус: `git clone --filter=blob:none --sparse --depth 1 https://github.com/openai/math.git` → `git sparse-checkout set lean`.
2. Lean 4.34.1 (Windows: распаковать `lean-4.34.1-windows.zip`), mathlib `d13f23b7` + зависимости по пинам из `lean/lake-manifest.json`; `lake exe cache get` (8908 файлов oleans).
3. Скрипты берут пути из переменных окружения: `MATH_RESEARCH` (рабочая папка), `MATH_CORPUS` (путь к `lean/` клона), `LEAN_PROJECT` (проект с mathlib/olean), `COMPARATOR_EXE`, `LEAN4EXPORT`, `LAKE`.
4. Comparator: старый `leanprover/comparator` v4.34.0 (master требует Lean 4.35 и объявлен устаревшим) — на Windows без `landrun`: в `Main.lean` заменить `buildLandrunArgs`-обёртки на прямой запуск (подробности — в `REPORT.md`, §9, и в скилле «lean-proof-verification»).
5. Проверка компиляции постановок: `lake build ComparatorChallenges` на Windows частично падает на чтении `.olean` — пересобрать по одному `lake env lean`; итог 457/457 корневых + вложенный Hodge — exit 0 (предупреждения только `declaration uses sorry`). Версии: Lean 4.34.1, mathlib `d13f23b7`, comparator v4.34.0, lean4export v4.34.0, nanoda 0.4.33.

## Лицензия

Текст отчёта и скрипты — MIT (© 2026 KUBIK LAB / ООО «Кубик Лаб»; автор работы — Гера). Корпус openai/math — Apache-2.0 (их); мы его не перепубликуем.
