# openai-math-audit

*English version: [README.en.md](README.en.md)*

Независимый статический аудит корпуса [openai/math](https://github.com/openai/math) (снимок 15.12.2026)
и выборочная семантическая перепроверка формализаций через Comparator.

Не заменяет и не повторяет чужие аудиты; наш угол — **карта структуры зависимостей** (где сосредоточена
хрупкость корпуса) плюс массовая партия Comparator-прогонов на Windows-машине.

## Что посчитано (числа)

| Метрика                                              | Значение                         |
| ---------------------------------------------------- | -------------------------------- |
| `.lean`-файлов в `lean/`                             | 212 303                          |
| строк Lean                                           | 37 956 198                       |
| объём исходников                                     | 2,16 ГБ                          |
| семейств / рукописей (CONTENTS.md)                   | 380 / 752                        |
| `main_results` в `lean/formalization.yaml`           | 293 записи в 235 файлах          |
| comparator-конфигов (JSON в `ComparatorChallenges/`) | 458                              |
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

### Comparator: 37 конфигов / 70 теорем

`lake env comparator.exe ComparatorChallenges/<Name>.json` → `Your solution is okay!` (Lean default kernel;
для двух конфигов с `enable_nanoda: true` — ещё и независимое Rust-ядро nanoda v0.4.33).
Полный список вердиктов: `data/verdicts.md`, сырой вывод: `data/batch_results.jsonl`.

Что прошло: AmplitudeDamping, ArtinCAT0, PadicLogarithms, ClassicalABC, ExtendedRiemannHypothesis,
TraceIdealTransportSupport, ArtinParabolicIntersections + 30 малых конфигов (батчи 1–2: от CommonBasesFPRAS
до ForestSpace, см. verdicts.md).

Ограничения: 37 из 458 конфигов; проверялась только связка «challenge-постановка = тип теоремы решения»
(Comparator), а не соответствие постановки классическому утверждению. В манифесте — `review: unchecked`;
из 457 challenge-формулировок (`.lean` в корне `ComparatorChallenges/`) внешний копирайт Formal Conjectures
у 12, у 445 его нет; всего 717 `.lean` (457 в корне + 260 вложенных), внешний копирайт у 267. Формально проверено ≠ понято.

## Приоритетные независимые аудиты

- [yuyauchuncn-dot/openai-math-audit](https://github.com/yuyauchuncn-dot/openai-math-audit) — граф цитирований, покрытие Lean
- [ukbiwin-oss/openai-math-verification](https://github.com/ukbiwin-oss/openai-math-verification) — Comparator-репликации 4 челленджей, второе ядро
- [davegoldblatt/openai-zeta-proof-check](https://github.com/davegoldblatt/openai-zeta-proof-check) — zeta 7/8, два ядра
- [unaltuzun/exponential-time-hypothesis-verify](https://github.com/unaltuzun/exponential-time-hypothesis-verify) — ETH, Comparator
- [erenciracioglu-dotcom/openai-math-9-4-lean-check](https://github.com/erenciracioglu-dotcom/openai-math-9-4-lean-check) — ω ≤ 9/4 на Windows

## Структура

```
README.md / README.en.md   — описание репозитория (RU / EN)
NOTE.md / NOTE.en.md       — черновики заметки (RU / EN)
REPORT.md / REPORT.en.md   — полный отчёт (RU / EN)
REVIEW.md                  — внутренний чек-лист рецензента (RU; не для публикации)
data/graph4_res.json       — fan-in топ-100, размеры замыканий 235 корней, внешние импорты
data/scan_basic.json       — результат статического скана (счётчики маркеров)
data/batch_results.jsonl   — сырые результаты Comparator-батчей
data/verdicts.md           — сводная таблица 37 конфигов / 70 теорем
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

## Лицензия

Текст отчёта и скрипты — MIT (© 2026 KUBIK LAB / ООО «Кубик Лаб»; автор работы — Гера). Корпус openai/math — Apache-2.0 (их); мы его не перепубликуем.
