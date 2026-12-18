# openai/math: независимый статический аудит корпуса (промежуточный отчёт)

Дата: 17.12.2026. Автор: Гера. Некоммерческое исследование «на интерес».

## 1. Что и как считали

- Зеркало: `github.com/openai/math`, коммит 15.12.2026 (ветка main), sparse-клон каталога `lean/` (213 050 файлов).
- Инструменты: `rg` (импорты), Python (граф, статистика), Lean 4.34.1 локально (сборка и аксиомы).
- Скрипты и данные: `C:\Users\MAG\Hermes_projects\math-research\` (`graph4.py`, `scan_basic.py`,
  `tensor_share.py`, `data/imports3.txt`, `graph4_*.pkl`, `JOURNAL.md`).

## 2. Масштаб (измерено)

| Метрика | Значение |
|---|---|
| `.lean`-файлов | **212 303** |
| строк Lean | **37 956 198** |
| объём исходников | 2,16 ГБ |
| семейств результатов / рукописей | 380 / 752 (CONTENTS.md) |
| `main_results` в formalization.yaml | 293 записи в 235 файлах |
| comparator-конфигов | 457 (231 упомянут в main_results + 227 вспомогательных…) |
| `ComparatorChallenges/*.lean` | 717 |
| проверка формулировок | `review: status: unchecked`, `automation: agent` |

## 3. «Доверие»: статический скан всего корпуса

- `native_decide` / `native_monotonic` / `Lean.ofReduceBool` — **0**
- `implemented_by`, `extern`, `unsafe def` — **0**
- `axiom` (реальные объявления) — **0** (8 совпадений — слово в комментариях)
- `sorry`: 463 файла — но в `OAI/` 5 совпадений и все это слово в комментариях;
  настоящие `sorry` — в `ComparatorChallenges/` (statement-файлы, так и задумано)
- `partial def`: 75 файлов — метапрограммирование (тактики/реификация), на ядро не влияет

## 4. Граф импортов и общее ядро

- 212 301 модуль, 501 112 рёбер (после починки: в Lean 4.34 есть `meta import` —
  60 строк, первый скан их пропустил).
- В замыкании хотя бы одного из 235 main_results — **119 635 модулей (56%)**.
- Замыкания: медиана **103** модуля, максимум **33 170** (Hodge CM abelian varieties
  Solution), далее Hierarchy.Strict 21 408, ZilberPink.EffectiveTheorems 13 517.
- Максимальный fan-in — **25 результатов из 235 (10,6%)**.
  Ядро для этих 25: 131 модуль, из них 109 — поддерево `OAI.NumberTheory.Transcendence.Tensor.*`
  (157 файлов, 47 192 строки), остальные — `Transcendence.Shared.*`, `Arith.Place/Geometry`.
- Доля Tensor-ядра в замыкании результатов: от 1,2% (ZilberPink) до **43%** (p-адические логарифмы),
  у ABC ~23%, у e+π ~16%, у расширенной RH ~11%, у Schanuel ~2,4% (при его 5983 модулях это всё равно 146).
- Хрупкость: одна ошибка в этих 157 файлах потенциально затрагивает 25 заявленных результатов,
  включая ABC, ERH, Шанюэля, Бил, ВТФ, Загира.

## 5. Локальные сборки (Lean 4.34.1, mathlib @ d13f23b7, Windows 10)

| Результат | Модулей | Время | Аксиомы |
|---|---|---|---|
| `OAI.GAD.main` (ёмкость канала) | 35 | 933 с | propext, Classical.choice, Quot.sound |
| `OAI.ArtinCAT0.main` | 20 | 757 с | те же |
| `OAI.NumberTheory.Transcendence.PadicLogarithms.*` | 293 | 227 с* | те же (3 декларации) |

\* после того как ранее собрались др. модули; включает ядро Tensor.*.

## 6. История корпуса: признанные ошибки

- 07.10.2026: отозваны **3 рукописи** (sign error в аргументе stabilization-trace),
  исправлено **14** рукописей, обновлено 13 ссылок; formalized 300/719 ≈ 42%.
- 29.10.2026: исправление формализации (расхождение namespace в Comparator challenge/solution).
- 26.10: формализация Hodge CM, local smoothing, ETH false.
- 23.11: VP ≠ VNP. 24.11: 9 рукописей (в т.ч. matrix mult exponent 9/4, strongly poly LP).
- 04.12: 6 рукописей о экзотических S⁴ (smooth Poincaré).
- 12.12: 12 рукописей (Transcendence ×8, Diophantine ×3, ERH ×1).
- 14.12: 4 рукописи (Beal, ERM, adelic comparison, heights).

## 7. Риски и открытые вопросы

- Формулировки «челленджей»: **705 из 717** написаны внутри репозитория OpenAI
  (копирайт внешнего Formal Conjectures лишь в 12) → независимой стороны в паре
  «формулировка ↔ доказательство» пока нет; `review: unchecked`.
- Семантическое сравнение постановок (Comparator) не выполнено: нужен Linux/landrun
  (в Lean ≥4.35 Comparator в ядре: `lake comparator`/`lake check`, но проект на 4.34.1).
- Проверено выборочно: 3 результата собраны, ~6 формулировок прочитаны глазами.
- 227 вспомогательных конфигов — отдельный слой, не разобранный по формальным признакам.

## 8. Что могло бы стать выходом

- Наблюдение «25 из 235 результатов опираются на одно 157-файловое ядро» — измеримый факт,
  которого нет в публичных обзорах.
- Метод «статический trust-аудит + граф импортов + #print axioms» — воспроизводимый рецепт
  (уже оформлен в скилле `lean-proof-verification`).
- Следующий шаг, если продолжаем: (а) Comparator через Docker (семантическая сверка постановок),
  (б) аудит формулировок 10 главных результатов вручную, (в) оформление заметки/видео.

## 9. Comparator: семантическая сверка постановок (сделано локально на Windows)

- Собран `leanprover/comparator` v4.34.0 нашим Lean 4.34.1, с патчем: песочница `landrun` (Linux) заменена на прямой запуск дочерних процессов. Сборка 101 с; `lean4export` — из пина.
- Прогоны `lake env comparator.exe ComparatorChallenges/<Name>.json`:
  | Конфиг | Теорем | Результат | Время |
  |---|---|---|---|
  | AmplitudeDamping | 1 (`OAI.GAD.main`) | Your solution is okay! | ~2 мин |
  | ArtinCAT0 | 1 (`OAI.ArtinCAT0.main`) | Your solution is okay! | 89 с |
  | PadicLogarithms | 6 (`algebraicIndependent_logarithms`, `logarithmRelationIdeal`, `logarithmMeasure`, `fourExponentials`, `leopoldt`, `grossKuzmin_localNormLog`) | Your solution is okay! | 364 с |
  | ClassicalABC | 3 (`abc`, `abc.variants.lt_constant_mul`, `abc.variants.quality`) | Your solution is okay! | 473 с (сборка решения 507 модулей — 413 с) |
  | ExtendedRiemannHypothesis | 3 (`riemannHypothesis`, `GRH.generalized_riemann_hypothesis`, `ERH.extended_riemann_hypothesis`) | Your solution is okay! | 766 с (решение 1081 модуль, сборка 477 с) |
- Значит: challenge-формулировки (statement-файлы из `ComparatorChallenges/`) совпадают с типами теорем решений, аксиомы в пределах permitted, ядро Lean приняло экспорт. Это уже не «собралось», а семантическая проверка постановки — то, что в формализациях самое узкое место.

### Пакет 1 (18.12.2026): 16 конфигов малых замыканий

`batch_compare.py batch1.txt`: preflight по фактическим импортам → одна сборка 30 целей → Comparator по каждому конфигу.
- **14 конфигов OK** («Your solution is okay!»), 17 теорем: CommonBasesFPRAS, LogBrunnMinkowski, IndependentProducts (4 т.),
  PlaneColoring, MidpointLenses, DoublingHilbert, AbhyankarSathaye, CHObstruction, OneWayLiveness, MatchingEntropy,
  GrahamSpherical, TwoWayComplementation, ConjugatePoints, ForestSpace.
- 1 конфиг (TraceIdealTransportSupport): сначала Lean kernel принял, но `enable_nanoda: true` требовал второго ядра.
  Поставлен nanoda: готовый v0.2.0 не подошёл (старый конфиг), собран `nanoda_lib` master (v0.4.33) из исходников
  (Rust 1.100.1 gnu) → прогон: «nanoda kernel accepts the solution» + «Lean default kernel accepts the solution» +
  «Your solution is okay!» (17 теорем).
- Второй (и последний) конфиг с `enable_nanoda: true` — ArtinParabolicIntersections (4 теоремы, решение — 782 модуля):
  собрано (после 3 попыток — I/O-флейк при 20 параллельных lean на тяжёлых модулях), затем оба ядра приняли.
  **Итого Comparator: 37 конфигов / 70 теорем**; все конфиги с nanoda закрыты.
- Итого Comparator: **19 конфигов / 31 теорема** (5 вчера + 14 сегодня).

### Пакет 2 (18.12.2026): 16 конфигов, замыкания 11–30 модулей

- **16 из 16 OK**: SurfaceConeCandidateSupport, CartierChartCompactnessSupport, DeligneDrinfeld, BoundedRecovery, QACParity,
  GotsmanLinial, RegularParity, BackwardIntertwiners, AsymptoticallyMinimalLittlewood, InfiniteMatroid, SubsphereCurrent,
  ChoicelessPolynomialTime, DaugavetModuli, EuclideanRamsey, CompactBanach, SingleFold.
- Итого Comparator: **35 конфигов успешно** (плюс 1 конфиг с требованием nanoda), **49 теорем семантически сверено**
  (5 вчера: 14 т. + батч1: 14 конфигов/17 т. + батч2: 16 конфигов/18 т.).
