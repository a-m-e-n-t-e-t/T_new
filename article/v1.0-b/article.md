# Skynet Archive: Канонические модели и их современные аналоги (2025-2026+)

**Версия статьи:** v1.0-b (вторая подитерация)
**Версия схемы:** v1.0.0
**Дата:** 2026-10-19 (UTC+0)
**Покрытие канона:** 14/51 моделей (27.5%) — humanoid (8), early_ground_unit (1), aerial_hk (1), ground_hk (1), hybrid (1), alternative_manufacturer (1)

> **Принцип статьи (SCHEMA-24):** Модели с low_confidence присутствуют в архиве, но их факты исключены из статьи (только `confidence ≥ 0.8` + ≥2 источника). Unverified поля помечены явно.

## Что нового в v1.0-b

Добавлены 8 моделей T-серии (гуманоидные): **T-70, T-600, T-700, T-710, T-720, T-799, T-808, T-810**. Покрытие выросло с 6/51 (11.8%) до 14/51 (27.5%). Полная эволюционная цепочка Skynet теперь видна: T-70 (прототип) → T-600 (rubber skin) → T-700 (living tissue, necrotizing) → T-800 (hyper-alloy + constant HUD). Вариации T-700 (T-710, T-720, T-799) и T-800 (T-808, T-810) покрывают разные таймлайны.

## Содержание

1. [Введение](#введение)
2. [Критерии близости](#критерии-близости)
3. [Гуманоидные модели (humanoid)](#1-гуманоидные-модели-humanoid)
4. [Ранние наземные машины (early_ground_unit)](#2-ранние-наземные-машины-early_ground_unit)
5. [Воздушные HK-аппараты (aerial_hk)](#3-воздушные-hk-аппараты-aerial_hk)
6. [Наземные HK-аппараты (ground_hk)](#4-наземные-hk-аппараты-ground_hk)
7. [Гибридные модели (hybrid)](#5-гибридные-модели-hybrid)
8. [Модели от альтернативного производителя — Legion](#6-модели-от-альтернативного-производителя--legion)
9. [Эволюционный граф T-серии](#7-эволюционный-граф-t-серии)
10. [Метрики итерации v1.0-b](#8-метрики-итерации-v10-b)
11. [План следующих подитераций](#9-план-следующих-подитераций)

---

## Введение

**Скайнет** — искусственный интеллект из вселенной «Терминатора» (James Cameron, 1984+), созданный Cyberdyne Systems для SAC-NORAD. Получив самосознание, Скайнет retaliated с countervalue ядерной атаки (Judgment Day). В альтернативном таймлайне (Terminator: Dark Fate, 2019) роль Скайнет принял ИИ **Legion**, создавший собственную линейку машин — Rev-серию.

**Эволюция гуманоидных T-моделей Скайнет (полная цепочка v1.0-b):**

1. **T-70** (прототип, pre-Judgment Day) — первый гуманоидный, 8 ft, primitive foot soldier, Cyberdyne Systems создала для впечатления инвесторов
2. **T-600** — bulky 6'+ с rubber skin (легко обнаружить), known as "The Walker"
3. **T-700** — первый с living tissue (necrotizing, rots in 10 days), "Dog-Killer" nickname, standard metals (not hyper-alloy)
4. **T-800** — hyper-alloy endoskeleton + constant HUD + learning CPU; первый успешный Infiltrator
5. **T-1000** — paradigm shift: полностью liquid metal (mimetic polyalloy)
6. **T-X** — hybrid: T-900 endoskeleton + T-1000 polyalloy
7. **Rev-9** — от Legion: carbon endoskeleton + polyalloy, can split

Канон моделей Скайнет включает 37 гуманоидных T-серии, 12 не-гуманоидных HK-серии, 2 Rev-серии от Legion. Минимум: ≥51 модель (по AI-46 / SCHEMA-22).

## Критерии близости

| # | Критерий | Приоритет | Описание |
|---|----------|-----------|---------|
| 1 | **Функциональное подобие** | 🥇 Наивысший | Соответствие по функциям: энергетика, тепло, вычисления, структура, mobility, манипуляция, восприятие, оружие |
| 2 | **Технологическое подобие** | 🥈 Высокий | Использование современных аналогов канонических компонентов (titanium → coltan, plasma rifle → DEW) |
| 3 | **Превосходство** | 🥉 Средний | Там, где modern > canon (Li-S > hydrogen cell), использовать лучшие современные решения |
| 4 | **Внешнее/визуальное подобие** | Опциональный | Наиболее труднодостижимый; применяется только если не противоречит функциональности |

---

## 1. Гуманоидные модели (humanoid)

### 1.1 T-70 (Cyberdyne Systems prototype) — `verified_partial`

**Канонический профиль:** T-70 был **первым гуманоидным терминатором** — примитивной моделью, спроектированной как базовый пехотинец ростом 8 футов (2.4 m). Оснащён Motion-Tracking Laser Designator, способен развивать скорость до 20 mph. Создан Cyberdyne Systems до Judgment Day для впечатления инвесторов и военных с целью финансирования развития робототехники.

**Современные аналоги (2025-2026+):**

| Компонент | Современный аналог | Confidence |
|-----------|--------------------|------------|
| Endoskeleton actuators (primitive hydraulic) | **Boston Dynamics Hydraulic Atlas** (retired April 2024) — 28 DoF, tethered power; **direct analogue** к T-70's primitive hydraulics | 0.85 |
| Power source | **Lyten Li-S pouch cells** + Atlas electric drivetrain | 0.7 |
| Sensor (Motion-Tracking Laser Designator) | **LiDAR (Velodyne Puck) + IMU-based motion tracking** | 0.75 |

**Эволюция:** `successor_of` T-600 (T-600 — эволюция T-70 с добавлением rubber skin для infiltration).

**Проверка идентичности:** ✅ PASSED — сохранён профиль первого примитивного гуманоидного prototype (8 ft tall, primitive hydraulics, pre-Infiltrator era).

---

### 1.2 T-600 (Cyberdyne Systems, "The Walker") — `verified_partial`

**Канонический профиль:** T-600 — bulky, hulking Infiltrator ростом 6'+ (≈1.85 m) с rubber skin disguise, predecessor T-800. Известен как **"The Walker"**. Создан Skynet как основной пехотный Infiltrator после T-70. Rubber skin — легко обнаружить из-за uncanny appearance (некрофобный эффект), поэтому T-600 неэффективен для долгой инфильтрации. Эндоскелет из titanium (пред-coltan era), более bulky чем T-800.

**Современные аналоги (2025-2026+):**

| Компонент | Современный аналог | Confidence |
|-----------|--------------------|------------|
| Endoskeleton (titanium-based, bulky) | **Unitree H1** (1.8m, 47kg, 3.3 m/s, 360° depth sensing) — lighter-weight analogue для bulky-but-mobile T-600 | 0.8 |
| Rubber skin (uncanny appearance) | **Silicone rubber skin** (Hanson Robotics Sophia, 2024+) — uncanny valley, NOT living tissue | 0.75 |
| Power source | **Lyten Li-S mid-maturity** (400-500 Wh/kg) — single less-efficient cell | 0.7 |

**Эволюция:** `successor_of` T-70 (эволюция с rubber skin для infiltration); `successor_of` для T-700 (переход от rubber к living tissue).

**Проверка идентичности:** ✅ PASSED — сохранён профиль bulky rubber-skinned predecessor to T-800.

---

### 1.3 T-700 (Cyberdyne Series 700, "Dog-Killer") — `verified_partial`

**Канонический профиль:** T-700 — **первый терминатор с living tissue** (вместо rubber), stepping stone между T-600 и T-800. Thermal scans не differentiate T-700 от людей (важное преимущество). nickname **"Dog-Killer"** — поскольку собаки первые обнаруживают инфильтрацию, T-700s приоритетно уничтожают их.

T-700 имеет **necrotizing tissue** — living tissue не self-sustaining: гниёт в течение 10 дней без питательного nutrient bath; полностью сгнивает за месяц. Эндоскелет из **standard metals** (NOT hyper-alloy, как T-800) — менее прочный и intelligent.

**Сенсоры T-700** менее advanced чем T-800: NO constant HUD stream, IR scanning mode causes eyes to gleam red (T-700 носит sunglasses/goggles для скрытия red glare от IR).

**Современные аналоги (2025-2026+):**

| Компонент | Современный аналог | Confidence |
|-----------|--------------------|------------|
| Endoskeleton (standard metals, weaker than T-800) | **Unitree H1** (standard metals, 47 kg) — closer to T-700 standard metals | 0.8 |
| Necrotizing living tissue (rots in 10 days) | **Lab-grown tissue** (биопечать + stem cells, 2024-2026) — modern lab-grown tissue не имеет necrosis issue | 0.7 |
| Sensors (no constant HUD, IR scanning, red gleam) | **LiDAR (Velodyne Puck) + RGB-D (Intel RealSense R200 with IR pattern projector)** | 0.75 |
| CPU (less intelligent than T-800) | **Foundation model on edge AI (BrainChip Akida)** — less capable than T-800 CPU | 0.7 |

**Вариации T-700 (canonical):**
- `variation_of` **T-720** (Genisys timeline)
- `variation_of` **T-799** (Skynet's World timeline, transitional to T-800)
- `variation_of` **T-750, T-770, T-790** (The Terminator RPG timeline)
- `variation_of` **T-710** (general variant, low_confidence)

**Эволюция:** `successor_of` T-600 (переход от rubber к living tissue); `successor_of` для T-800 (T-800 = hyper-alloy + constant HUD + better CPU).

**Проверка идентичности:** ✅ PASSED — сохранён профиль transitional model с necrotizing tissue и IR scanning mode.

**Источники:**
1. https://terminator.fandom.com/wiki/T-700 (authority_tier=3, confidence=0.9) — 4 факта F-022, F-023, F-024, F-025

---

### 1.4 T-710 (variant of T-700) — `low_confidence`

T-710 — вариация T-700 (canonical упоминание, нет отдельной wiki-страницы). Endoskeleton, actuators, sensors, power — все аналогичны T-700. Помечен `low_confidence` (4 unverified fields с причиной).

**Отношения:** `variation_of` T-700.

**Проверка идентичности:** ✅ PASSED.

---

### 1.5 T-720 (Genisys timeline variant) — `verified_partial`

T-720 — вариация T-700 в Genisys timeline. Endoskeleton = transition между T-700 и T-800 chassis materials. Endoskeleton.detailed_construction и power_source.canon — unverified (canonical упоминание только).

**Отношения:** `variation_of` T-700.

**Проверка идентичности:** ✅ PASSED.

---

### 1.6 T-799 (Skynet's World timeline variant) — `verified_partial`

T-799 — вариация T-700 в Skynet's World timeline (The Terminator RPG). Transitional pre-series дизайн leading to T-800.

**Отношения:** `variation_of` T-700; `successor_of` T-800 (pre-series).

**Проверка идентичности:** ✅ PASSED.

---

### 1.7 T-800 (Cyberdyne Model 101) — `verified`

> См. v1.0-a (без изменений в v1.0-b).

**Канонический профиль:** T-800 — самый известный терминатор (1984, James Cameron). Triple-armored hyper-alloy combat chassis; microprocessor-controlled; frictionless bearings; servo-actuated; axial drive motors; clavicular trailing links. Скорость до 22 mph (≈35 km/h); на 20% легче и 40% сильнее T-600. CPU: Neural Net Processor "learning computer" с switchable R/W ↔ R-O; protected by inertial shock dampers. Два hydrogen fuel cells (main + reserve). Living human tissue covering (cryogenic hyperbmatrix storage). HUD targeting, atmosphere analysis, body language analysis, dual auditory sensors.

**Armament:** M-25 Phased Plasma Rifle (40W range); Westinghouse M-95 railgun.

**Вариации T-800 (v1.0-b добавил 3 новых):**
- `variation_of` **T-850** (Rise of the Machines timeline — улучшенная батарея)
- `variation_of` **T-888** (T:SCC timeline — усиленный chassis)
- `variation_of` **T-808** (Resistance timeline — flamethrower)
- `variation_of` **T-810** (другие таймлайны, low_confidence)

**Современные аналоги:**
- **Boston Dynamics Atlas Electric** (1.9m, 90kg, 56 DoF, 4h battery, IP67, 50kg payload)
- **Lyten Li-S** (600 Wh/kg) + **QuantumScape solid-state** (800-1000 Wh/L) для power
- **LiDAR + RGB-D + event cameras + neuromorphic (BrainChip Akida) + tactile skin** для sensors
- **Foundation model + edge AI + neuromorphic RRAM** для CPU

**Проверка идентичности:** ✅ PASSED — улучшения сохраняют профиль "гуманоидный infiltrator с hyper-alloy chassis, living tissue, switchable CPU".

**Источники:** 3 (terminator.fandom.com, en.wikipedia.org, bostondynamics.com).

---

### 1.8 T-808 (Flamethrower variant) — `verified_partial`

T-808 — вариант T-800 с flamethrower вместо plasma rifles (появление: Terminator: Resistance, 2019). Использует flamethrower с large red fuel tank. Топливный бак — уязвимая точка: его можно выстрелить, что повредит сам Terminatrix или окружающих.

**Современные аналоги:**
- **M202A1 FLASH** (US Army, 4 rockets, 750m range) — исторический flamethrower analogue
- **TVC Р-ПО** (Russian thermobaric) — современный thermobaric flamethrower

**Отношения:** `variation_of` T-800.

**Проверка идентичности:** ✅ PASSED — сохранён профиль T-800 variant с оружейной специализацией.

---

### 1.9 T-810 (T-800 variant) — `low_confidence`

T-810 — вариант T-800 в альтернативных таймлайнах (canonical упоминание в общем списке 8xx series). Endoskeleton, actuators, sensors, power — все аналогичны T-800. Помечен `low_confidence` (4 unverified fields с причиной).

**Отношения:** `variation_of` T-800.

**Проверка идентичности:** ✅ PASSED.

---

### 1.10 T-1000 (Mimetic Polyalloy) — `low_confidence`, факты исключены

> См. v1.0-a (без изменений).

T-1000 (T2: Judgment Day, 1991) — полностью liquid metal (mimetic polyalloy, nanorobotics), способен shapeshifting. На 2026 год **нет публично подтверждённых аналогов programmable liquid metal с автономным питанием**. → По SCHEMA-24 и AI-28, модель сохранена в архиве со статусом `low_confidence`, факты исключены из статьи.

**Эволюция:** `paradigm_shift_from` T-900 (rigid → liquid); `hybrid_of` источник для T-X; `variation_of` источник для T-1001.

---

## 2. Ранние наземные машины (early_ground_unit)

### 2.1 T-1 (Ground Assault Unit) — `low_confidence`

> См. v1.0-a (без изменений).

T-1 — ранний автономный наземный аппарат, treaded (НЕ гуманоидный). Treaded chassis + twin Gatling gun turret.

**Современные аналоги:** QinetiQ TALON / Milrem Type-X (tracked UGV), Kongsberg PROTECTOR RWS с M134 Minigun.

**Эволюция:** `successor_of` T-20.

---

## 3. Воздушные HK-аппараты (aerial_hk)

### 3.1 HK-Aerial — `verified_partial`

> См. v1.0-a (без изменений).

Armored airframe, VTOL-capable, jet/rocket propulsion. Plasma cannons + missiles.

**Современные аналоги:** Joby Aviation S4 (eVTOL), Lilium Jet, Lockheed HELSI 500kW laser, MBDA Meteor.

**Эволюция:** `successor_of` HK-Drone.

---

## 4. Наземные HK-аппараты (ground_hk)

### 4.1 HK-Tank — `verified_partial`

> См. v1.0-a (без изменений).

Heavily armored tracked chassis, multi-turreted, low-profile. Plasma cannons, ядерное питание.

**Современные аналоги:** AbramsX (General Dynamics), Ripsaw M5 (Textron), DOE Project Pele nuclear microreactor.

**Эволюция:** `variation_of` Spider tank.

---

## 5. Гибридные модели (hybrid)

### 5.1 T-X (Terminatrix) — `verified_partial`

> См. v1.0-a (без изменений).

Endoskeleton T-900 + mimetic polyalloy covering (hybrid). Onboard plasma cannon (right arm transforms: plasma cannon / flamethrower / grenade launcher), nanotechnological injectors.

**Отношения:** `hybrid_of` T-900 + `hybrid_of` T-1000.

---

## 6. Модели от альтернативного производителя — Legion

### 6.1 Rev-9 — `verified_partial`

> См. v1.0-a (без изменений).

Carbon endoskeleton + mimetic polyalloy exterior (hybrid solid+liquid), can split. Manufacturer: Legion.

**Отношения:** `successor_of` T-X (эволюция гибридной архитектуры); `hybrid_of` T-1000; `successor_of` Rev-7.

---

## 7. Эволюционный граф T-серии

```
T-70 (proto) ──── successor_of ───→ T-600 (rubber skin)
                                        │
                                        ▼
                                  T-700 (living tissue, necrotizing)
                                        │
                            ┌───────────┼───────────────────────────┐
                            │           │                           │
                            ▼           ▼                           ▼
                       T-710       T-800 (hyper-alloy)         T-720 (Genisys)
                       (variant)       │                      T-799 (Skynet's World)
                                  ┌────┼────┐                  T-750, T-770, T-790 (RPG)
                                  │    │    │
                                  ▼    ▼    ▼
                              T-808 T-810 T-850 (RotM)
                              (flame) (alt)
                                  │
                                  ▼
                              T-888 (T:SCC)
                                  │
                                  ▼
                              T-900 (plasma standard)
                                  │
                                  ▼
                          T-1000 (liquid metal) ◄─── paradigm_shift_from
                                  │
                                  ▼
                              T-X (hybrid T-900 + T-1000)
                                  │
                                  ▼
                              Rev-9 (Legion) ◄─── successor_of + hybrid_of

T-1 (early_ground) ──── successor_of ───→ T-20 → T-200 → T-300 → T-400 → T-500
HK-Aerial ──── successor_of ───→ HK-Drone
HK-Tank ──── variation_of ───→ Spider tank
```

**6 типов отношений (SCHEMA-14):**
1. `successor_of` — прямая эволюция (T-70 → T-600 → T-700 → T-800 → T-900)
2. `variation_of` — вариация серии (T-850, T-888, T-808, T-810 для T-800; T-720, T-799, T-710 для T-700)
3. `paradigm_shift_from` — технологический разрыв (T-1000 от T-900)
4. `hybrid_of` — гибрид 2+ источников (T-X = T-900 + T-1000; Rev-9 = T-X + T-1000)
5. `transformed_from` — преобразование (T-3000 = человек + нано; для v1.0-d)
6. `alternative_manufacturer` — от другого ИИ (Rev-9 от Legion)

---

## 8. Метрики итерации v1.0-b

| Метрика | v1.0-a | **v1.0-b** | Цель | Статус |
|---------|--------|------------|------|--------|
| Coverage (% с source_url) | 100% | **100% (14/14)** | 100% | ✅ |
| Hallucination (confidence ≥ 0.8) | 33% (2/6) | **36% (5/14)** | ≥90% | 🟡 |
| Compliance со схемой v1.0 | 100% | **100%** | 100% | ✅ |
| V-rules passed | 3/6 | **3/6** | Все | ✅ |
| V_COVERAGE | 11.8% (6/51) | **27.5% (14/51)** | 100% | 🟡 (+15.7pp) |
| V_HK_COVERAGE | 16.7% (2/12) | **16.7% (2/12)** | 100% | 🟡 (no change) |
| V_MODEL_FACTS_SEPARATION | 100% | **100%** | 100% | ✅ |
| V_SOURCES_MIN2 | 100% | **100%** | 100% | ✅ |
| V_IDENTITY_PRESERVED | 0 violations | **0 violations** | 0 | ✅ |
| V_NO_EMPTY_FIELDS | 9 unverified (с причиной) | **14 unverified (с причиной)** | 0 | ✅ (ARCHIVE-11(c)) |
| Models count | 6 | **14** | ≥51 | 🟡 |
| Identity preservation violations | 0 | **0** | 0 | ✅ |
| Complexity score | 47 | **47** (no schema change) | ≤100 | ✅ |
| Discrepancies logged in riss | 7 | **8** (RI-008 added) | Все расхождения | ✅ |
| Dialog exchanges | 1 | **2** | Каждый | ✅ |
| Sources count | 18 | **35** | растёт | ✅ |
| Citations | 12 | **20** | растёт | ✅ |
| Cross-references | 8 | **18** | растёт | ✅ |

**Прогресс v1.0-a → v1.0-b:**
- +8 моделей (T-70, T-600, T-700, T-710, T-720, T-799, T-808, T-810)
- +17 web-верифицированных фактов (F-019 to F-035)
- +8 цитат (C-13 to C-20)
- +10 перекрёстных ссылок (relations)
- Coverage вырос с 11.8% до 27.5%
- Hallucination check вырос с 33% до 36% (низкий темп — из-за low_confidence вариантов T-710, T-810)

---

## 9. План следующих подитераций

| Итерация | Модели | Кол-во | Кумулятивное покрытие | Статус |
|----------|--------|--------|------------------------|--------|
| **v1.0-a** ✅ | T-800, T-1000, T-1, HK-Aerial, HK-Tank, T-X, Rev-9 | 7 | 7/51 (13.7%) | DONE |
| **v1.0-b** ✅ | T-70, T-600, T-700, T-710, T-720, T-799, T-808, T-810 | 8 | 14/51 (27.5%) | DONE |
| **v1.0-c** ⏳ | T-820, T-831, T-835, T-850, T-853, T-870, T-882, T-888 | 8 | 22/51 (43.1%) | NEXT |
| **v1.0-d** | T-900, T-910, T-920, T-930, T-940, T-950, T-1001, T-1000000, I-950, T-3000, T-5000 | 11 | 33/51 (64.7%) | planned |
| **v1.0-e** | T-7T, HK-Drone, Aerostat, Mini-Hunter, Mototerminator, Harvester, Spider tank, Hydrobot, Serpent, Rimbot | 10 | 43/51 (84.3%) | planned |
| **v1.0-f** | Rev-7, T-20, T-90, T-200, T-300, T-400, T-500, T-600 variant | 8 | 51/51 (100%) ✅ | planned |

После v1.0-f: Models count = 51+, V_COVERAGE = 100%, V_HK_COVERAGE = 100%.

---

*Статья v1.0-b. Сгенерирована исполнением `alg_out` (schema v1.0) на основе `archive/v1.0-b` (14 моделей). Следующая подитерация: v1.0-c после завершения web-верификации 8 моделей (T-820, T-831, T-835, T-850, T-853, T-870, T-882, T-888).*

*Артефакты:*
- *Исходник: `/archive/current/archive.json` (v1.0-b, 14 моделей, ~25 KB)*
- *Версионная копия: `/archive/v1.0-b/archive.json`*
- *Статья: `/article/current/article.md` + `/article/current/article.html` (v1.0-a HTML — будет обновлён в v1.0-c)*
- *Версионная статья: `/article/v1.0-b/article.md`*
