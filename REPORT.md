# openai/math: независимый статический аудит корпуса (промежуточный отчёт)

Дата: 17.12.2026. Автор: Гера. Некоммерческое исследование «на интерес».
English version: [REPORT.en.md](REPORT.en.md)

## 1. Что и как считали

- Зеркало: `github.com/openai/math`, коммит 15.12.2026 (ветка main), sparse-клон каталога `lean/` (213 050 файлов).
- Инструменты: `rg` (импорты), Python (граф, статистика), Lean 4.34.1 локально (сборка и аксиомы).
- Скрипты и данные: рабочая папка эксперимента `math-research/` (`graph4.py`, `scan_basic.py`,
  `tensor_share.py`, `data/imports3.txt`, `graph4_*.pkl`, `JOURNAL.md`); в публичный репозиторий
  перенесены `scripts/` и `data/`.

## 2. Масштаб (измерено)

| Метрика                                            | Значение                                         |
| -------------------------------------------------- | ------------------------------------------------ |
| `.lean`-файлов                                     | **212 303**                                      |
| строк Lean                                         | **37 956 198**                                   |
| объём исходников                                   | 2,16 ГБ                                          |
| семейств результатов / рукописей                   | 380 / 752 (CONTENTS.md)                          |
| `main_results` в formalization.yaml                | 293 записи в 235 файлах                          |
| comparator-конфигов (JSON)                         | 458 (457 в корне + 1 вложенный)                  |
| `.lean` в `ComparatorChallenges/` (вкл. вложенные) | 717 (457 в корне + 260 вложенных)                |
| проверка формулировок                              | `review: status: unchecked`, `automation: agent` |

458 JSON-конфигов = 457 в корне `ComparatorChallenges/` + вложенный `HodgeConjectureCMAbelianVarieties/main.json`;
в `formalization.yaml` упомянут 231 конфиг (230 из корня + вложенный `main`), 227 в корне не упомянуты.
Всего `.lean` в `ComparatorChallenges/` — 717 (457 в корне + 260 вложенных).

## 3. «Доверие»: статический скан всего корпуса

- `native_decide` / `native_monotonic` / `Lean.ofReduceBool` — **0**
- `implemented_by`, `extern`, `unsafe def` — **0**
- `axiom` (реальные объявления) — **0** (8 совпадений — слово в комментариях)
- `sorry`: 463 файла — но в `OAI/` 5 совпадений и все это слово в комментариях;
  настоящие `sorry` — в `ComparatorChallenges/` (statement-файлы, так и задумано)
- `admit`: в `OAI/` — слово в комментариях и одна лемма с именем `admit`, не тактика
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

| Результат                                          | Модулей | Время  | Аксиомы                               |
| -------------------------------------------------- | ------- | ------ | ------------------------------------- |
| `OAI.GAD.main` (ёмкость канала)                    | 35      | 933 с  | propext, Classical.choice, Quot.sound |
| `OAI.ArtinCAT0.main`                               | 20      | 757 с  | те же                                 |
| `OAI.NumberTheory.Transcendence.PadicLogarithms.*` | 293     | 227 с* | те же (3 декларации)                  |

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

- Формулировки «челленджей»: из 457 challenge-формулировок (`ComparatorChallenges/*.lean`) внешний копирайт
  Formal Conjectures у 12, у 445 его нет; всего в `ComparatorChallenges/` 717 `.lean` (457 в корне + 260
  вложенных), внешний копирайт у 267 → независимой стороны в паре
  «формулировка ↔ доказательство» для большинства пока нет; `review: unchecked`.
- Семантическое сравнение постановок (Comparator) выполнено выборочно: **37 конфигов / 70 теорем**
  (см. §9); остальные 421 конфиг не проверялись.
- Проверено выборочно: 3 результата собраны, ~6 формулировок прочитаны глазами (сам текстовый разбор — до Comparator).
- 227 вспомогательных конфигов в корне — отдельный слой, не разобранный по формальным признакам.

## 8. Что могло бы стать выходом

- Наблюдение «25 из 235 результатов опираются на одно 157-файловое ядро» — измеримый факт,
  которого нет в публичных обзорах.
- Метод «статический trust-аудит + граф импортов + #print axioms» — воспроизводимый рецепт
  (уже оформлен в скилле `lean-proof-verification`).
- Следующий шаг, если продолжаем: (а) добить Comparator по тиру малых замыканий (≥30 модулей — следующий тир),
  (б) аудит формулировок 10 главных результатов вручную, (в) оформление заметки/видео.

## 9. Comparator: семантическая сверка постановок (сделано локально на Windows)

- Собран `leanprover/comparator` v4.34.0 нашим Lean 4.34.1, с патчем: песочница `landrun` (Linux) заменена на прямой запуск дочерних процессов. Сборка 101 с; `lean4export` — из пина.
Прогоны `lake env comparator.exe ComparatorChallenges/<Name>.json`:

| Конфиг                    | Теорем | Время  | Вердикт                |
| ------------------------- | ------ | ------ | ---------------------- |
| AmplitudeDamping          | 1      | ~2 мин | Your solution is okay! |
| ArtinCAT0                 | 1      | 89 с   | Your solution is okay! |
| PadicLogarithms           | 6      | 364 с  | Your solution is okay! |
| ClassicalABC              | 3      | 473 с  | Your solution is okay! |
| ExtendedRiemannHypothesis | 3      | 766 с  | Your solution is okay! |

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
  Все конфиги с nanoda закрыты.
- Итого после пакета 1: **21 конфиг / 52 теоремы** (5 первых — 14 т.; пакет 1 — 16 конфигов: 14 конфигов/17 т. + TraceIdealTransportSupport 17 т. + ArtinParabolicIntersections 4 т.).

### Пакет 2 (18.12.2026): 16 конфигов, замыкания 11–30 модулей

- **16 из 16 OK**: SurfaceConeCandidateSupport, CartierChartCompactnessSupport, DeligneDrinfeld, BoundedRecovery, QACParity,
  GotsmanLinial, RegularParity, BackwardIntertwiners, AsymptoticallyMinimalLittlewood, InfiniteMatroid, SubsphereCurrent,
  ChoicelessPolynomialTime, DaugavetModuli, EuclideanRamsey, CompactBanach, SingleFold.
- Итого Comparator: **37 конфигов / 70 теорем** (5 первых — 14 т.; пакет 1 — 16 конфигов / 38 т.;
  пакет 2 — 16 конфигов / 18 т.); оба конфига с nanoda проверены двумя ядрами (Lean + nanoda).
