# Углублённый анализ схем в концепциях — Рекомендации к v1.2.0

## Обзор

- **Текущая схема (v1.1.0):** 8P, 6V, 4U, 4 registries, 3 algorithms, complexity 47
- **Последняя концепция (v1.374, Alice):** 25P, 303V, 126U, 34 registries, SAO+2 algorithms, complexity ~much higher
- **Эволюция:** v1.83 (29V) → v1.220 (135V) → v1.300 (247V) → v1.360 (277V) → v1.373 (303V)
- **Дельта роста:** v1.1.0 → v1.374 = **50× more V-rules, 31× more U-rules, 8.5× more registries**

## Ключевые концептуальные пробелы в текущей v1.1.0

### 1. **Иерархическая структура P→U→V** (отсутствует)
**v1.374:** Принципы (P) содержат U-правила, U-правила содержат V-проверки (P3-v3 «Иерархическая структура»).
**v1.1.0:** Плоский список — P, V, U независимы.
**Рекомендация:** Реструктурировать v1.2.0 — каждый P содержит массив U[], каждый U содержит массив V[].

### 2. **SAO как единственная точка входа** (отсутствует)
**v1.374:** SAO — оркестратор, вызывает Algorithm 1 (alg_in) и Algorithm 2 (alg_out). Параметр `language: Python`, `default_mode: full` (build/render/full).
**v1.1.0:** 3 независимых алгоритма (alg_in, alg_out, sao) — нет единой точки входа.
**Рекомендация:** Сделать SAO единственным entry point, вызывает alg_in (build mode) + alg_out (render mode).

### 3. **Dual execution mode** (отсутствует — P20-v1)
**v1.374:** Три режима:
- `build` — только archive.json (для data-only updates)
- `render` — только article.html (для display-only updates)
- `full` — оба (default)

**v1.1.0:** Конфликтует — OUT-7 save_markdown принудительно сохраняет оба формата всегда.
**Рекомендация:** Добавить параметр `execution_mode` в alg_in/alg_out для оптимизации.

### 4. **Расширенный набор реестров** (только 4 из 34)
**v1.374:** 34 реестра, ключевые для нас:
- `reg_mdl` — models (67 fields) ✅ есть в v1.1.0
- `reg_sub` — subsystems (65 fields) ❌ нет
- `reg_mat` — materials (19 fields) ❌ нет
- `reg_tec` — technologies (14 fields) ❌ нет
- `reg_itr` — model_iterations (17 fields) ❌ нет
- `reg_lin` — source_lines (5 fields) ❌ нет
- `reg_vrf` — verification (10 fields) ❌ нет
- `reg_err` — errors (9 fields) ❌ нет
- `reg_rti` — riss (13 fields) ❌ нет (у нас riss.json, но не как registry)
- `reg_mlg` — maintenance_log (5 fields) ❌ нет
- `reg_its` — sao_iterations (7 fields) ❌ нет

**Рекомендация:** Добавить минимум 5 новых реестров: `subsystems`, `materials`, `technologies`, `errors`, `sao_iterations`.

### 5. **Iterable vs non-iterable fields** (P18-v1 — отсутствует)
**v1.374:** Каждое поле реестра имеет метку `iterable: true|false` — критично для производительности (iterable поля → циклы).
**v1.1.0:** Нет различия — все поля обрабатываются одинаково.
**Рекомендация:** Добавить `iterable` атрибут в field_contracts.

### 6. **Mapping over enumeration** (P19-v1 — отсутствует)
**v1.374:** Использует map (например, `enum_map` с 17 категориями) вместо длинных enum-списков.
**v1.1.0:** Использует inline enum массивы (`type_enum: [...]`).
**Рекомендация:** Вынести все enums в отдельный `enum_map` раздел (сокращает дублирование).

### 7. **Immutable sections + tamper detection** (отсутствует)
**v1.374:** `verification.source_coverage_script` имеет `script_hash_sha256` — любое изменение требует version bump.
**v1.1.0:** Нет защиты от tampering.
**Рекомендация:** Добавить SHA256 hash для verification scripts.

### 8. **Compression contract** (P22-v1 — отсутствует)
**v1.374:** `compression_contract` в alg_in — сокращение дублирующих данных.
**v1.1.0:** Нет — полный archive.json ~225KB с дубликатами.
**Рекомендация:** Добавить `compression_contract` с правилами dedup.

### 9. **Provenance + anti-simulation** (P23-v1 — отсутствует)
**v1.374:** Каждое исполнение имеет provenance chain — предотвращает «симуляцию» (когда AI заявляет о выполнении, но не исполняет).
**v1.1.0:** Только `execution_trace.json` без криптографической проверки.
**Рекомендация:** Добавить `provenance_chain` поле в execution_trace.

### 10. **Verification execution map** (288 items — отсутствует)
**v1.374:** 288 V-checks в `verification_execution_map` с детальным mapping на steps алгоритмов.
**v1.1.0:** 6 V-rules без mapping на конкретные steps.
**Рекомендация:** Добавить `verification_execution_map` — какие V-checks применяются на каких шагах.

## Конкретные улучшения для v1.2.0

### A. Реструктуризация — плоский → иерархический

```json
"principles": [
  {
    "id": "P1",
    "name": "schema_first",
    "u_rules": [
      {
        "id": "U1",
        "name": "versioning",
        "v_rules": [
          {"id": "V1", "description": "..."},
          {"id": "V2", "description": "..."}
        ]
      }
    ]
  }
]
```

### B. SAO как единственная точка входа

```json
"sao": {
  "title": "Self-Analysis & Optimization — единственная точка входа",
  "language": "Python",
  "default_mode": "full",
  "execution_modes": {
    "build": {"steps": ["sao.1","sao.2","sao.4"], "output": ["archive.json"]},
    "render": {"steps": ["sao.1","sao.3","sao.4"], "output": ["article.html"]},
    "full": {"steps": ["sao.1","sao.2","sao.3","sao.4"], "output": ["archive.json","article.html"]}
  }
}
```

### C. Новые реестры (минимум 5)

1. **`reg_sub` (subsystems)** — для состава каждой модели (endoskeleton+armor+actuators+power+cpu+sensors как subsystems)
2. **`reg_mat` (materials)** — B4C, Ti-6Al-4V, Ta-10W, UHMWPE, W-Ni-Fe, CFRP T1100G и др. (28 материалов в архиве)
3. **`reg_tec` (technologies)** — Akida, GR801, HALVE, FPSE, McKibben, ASRG, ASLC и др. (32 технологии)
4. **`reg_err` (errors)** — E1, E2, E10, E11, E12, E13, E14, E15, E16 + Alice's historical errors
5. **`reg_its` (sao_iterations)** — v1.0-a, v1.0-b, ..., v1.0-f.19 — уже 22 итерации в execution_trace

### D. Enum_map (вместо inline)

```json
"enum_map": {
  "model_category": {"humanoid": "...", "ground_hk": "...", "aerial_hk": "...", ...},
  "relation_type": {"successor_of": "...", "variation_of": "...", ...},
  "authority_tier": {"1": "Wikipedia", "2": "Fandom", "3": "...", ...},
  "severity": {"BLOCKING": "...", "WARN": "...", "INFO": "..."}
}
```

### E. Verification execution map

```json
"verification_execution_map": [
  {"step": "alg_in.3", "v_checks": ["V_SOURCES_MIN2", "V_IDENTITY_PRESERVED"]},
  {"step": "alg_in.6", "v_checks": ["V_NO_EMPTY_FIELDS"]},
  {"step": "alg_out.2", "v_checks": ["V_MODEL_FACTS_SEPARATION"]},
  {"step": "sao.4", "v_checks": ["V_COVERAGE", "V_HK_COVERAGE"]}
]
```

### F. Immutable verification script

```json
"verification": {
  "source_coverage_script": {
    "script_content": "...",
    "script_hash_sha256": "<hash>",
    "hash_algorithm": "SHA-256",
    "immutable": true,
    "modification_requires": "external edit + hash recompute + version bump"
  }
}
```

## Приоритеты внедрения (по сложности)

| Приоритет | Улучшение | Сложность | Польза |
|-----------|----------|-----------|--------|
| 1 (низкая сложность, высокая польза) | Enum_map вместо inline | Низкая | Высокая |
| 2 | Iterable vs non-iterable поля | Низкая | Высокая |
| 3 | Новые 5 реестров (subsystems/materials/technologies/errors/iterations) | Средняя | Очень высокая |
| 4 | Verification_execution_map | Средняя | Высокая |
| 5 | Иерархическая P→U→V структура | Средняя | Средняя |
| 6 | Dual execution mode (build/render/full) | Средняя | Средняя |
| 7 | SAO как единственная точка входа | Высокая | Высокая |
| 8 | Compression contract (dedup) | Высокая | Средняя |
| 9 | Provenance chain + anti-simulation | Высокая | Высокая |
| 10 | Immutable sections (SHA256) | Низкая | Низкая |

## Предупреждение о перетяжелении

**Alice's v1.374 имеет 303 V-rules** — это перебор для нашего проекта:
- Требует massive verification infrastructure
- Каждая V-rule = overhead на каждой итерации
- ~50% V-rules могут оказаться неиспользуемыми (orphan V-rules)

**Рекомендация:** Добавить максимум **15-20 V-rules** (сейчас 6), а не 303. Покрыть ключевые проверки:
1. V_COVERAGE (✅ есть)
2. V_HK_COVERAGE (✅ есть)
3. V_MODEL_FACTS_SEPARATION (✅ есть)
4. V_SOURCES_MIN2 (✅ есть)
5. V_IDENTITY_PRESERVED (✅ есть)
6. V_NO_EMPTY_FIELDS (✅ есть)
7. **V_NHA_CANONICAL** (new — проверка каноничности NHA-10 и др.)
8. **V_CANONICAL_SOURCE_PER_MODEL** (new — каждая модель имеет ≥1 канонический source)
9. **V_PHYSICS_VERIFICATION** (new — cost/speed/armor верифицированы физикой)
10. **V_COST_TOLERANCE** (new — calculated cost в ±10% от claimed)
11. **V_SUBSYSTEM_MASS_BALANCE** (new — сумма компонентов = total mass)
12. **V_ISOTOPE_POWER_PLAUSIBLE** (new — изотоп mass→W conversion проверен)
13. **V_RELATIONS_BIDIRECTIONAL** (new — если A→B, то B→A в model_relations)
14. **V_HTML_MD_SYNC** (new — article.html синхронизирован с article.md)
15. **V_RISS_TRACKED** (new — каждое расхождение в riss.json)
16. **V_FACTS_DUPLICATES_NONE** (new — нет дубликатов в verified_facts)
17. **V_GIT_SYNC** (new — local HEAD = remote HEAD после push)
18. **V_NHA_SERIES_COMPLETE** (new — все 5 NHA Tier units присутствуют)

## План внедрения v1.2.0

**Phase 1 (low-hanging fruit, ~1 iteration):**
- Добавить `enum_map` (6-7 enums из field_contracts)
- Добавить `iterable` атрибут в field_contracts
- Добавить 3-5 новых V-rules (NHA_CANONICAL, CANONICAL_SOURCE_PER_MODEL, PHYSICS_VERIFICATION, COST_TOLERANCE, GIT_SYNC)

**Phase 2 (structural, ~2 iterations):**
- Реструктурировать principles → hierarchical P→U→V
- Добавить 5 новых реестров (subsystems, materials, technologies, errors, sao_iterations)
- Добавить `verification_execution_map` (~15-20 mappings)

**Phase 3 (orchestration, ~3 iterations):**
- Сделать SAO единственной точкой входа
- Добавить `execution_modes` (build/render/full)
- Добавить `compression_contract` для dedup
- Добавить `provenance_chain` в execution_trace

**Phase 4 (security, optional):**
- Immutable sections с SHA256 hash
- Tamper detection для verification scripts

## Итог анализа

Текущая v1.1.0 — **функциональна, но примитивна** по сравнению с v1.374. Концепции Alice содержат ценные архитектурные идеи:
1. SAO как оркестратор (не 3 независимых алгоритма)
2. Hierarchical P→U→V (плоский → иерархический)
3. Iterable vs non-iterable поля (оптимизация)
4. Enum_map (dedup enums)
5. Verification_execution_map (детальный mapping)
6. Dual execution mode (build/render/full)
7. Provenance/anti-simulation (криптографическая проверка)

**Рекомендация:** Внедрять поэтапно, начать с low-hanging fruit (enum_map, iterable, 5 новых V-rules), затем structural (hierarchy, registries), затем orchestration (SAO, dual mode).

**Предупреждение:** Не копировать 303 V-rules — это overengineering для нашего проекта. Целевое значение: 15-20 V-rules, 10-15 U-rules, 10 principles, 8-10 registries.
