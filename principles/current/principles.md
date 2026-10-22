---
version: 1.2
last_updated: 2026-10-22
auto_update: true
source: extracted from prompt v5.0 + pipeline_v3.py + transactional_update.py + worklog.md
initial_principles_source: prompts/current/prompt.md (v5.0, 798 lines)
initial_principles_version: 5.0
initial_principles_count: 28
derived_principles_count: 12
total_principles_count: 40
revision_history: 
- version: 1.2
date: 2026-10-22
initial_source: prompt v5.0
changes: "Added revision history + tracking for initial principles changes via prompt revisions"
---

# Skynet Archive — Principles (current)

> Свод принципов, управляющих развитием репозитория Skynet Archive.
>
> **Два уровня принципов:**
> 1. **Initial Principles (from prompt v5.0)** — foundational rules defined by user in system prompt
>    - Source: `prompts/current/prompt.md` (latest version)
>    - **CAN change via prompt revisions (v5.0 → v5.1 → v5.2 ...)**
>    - Each revision: re-extract initial principles → bump principles version
>    - Per AI-N12: agent proposes meta-hypotheses for manual application
> 2. **Derived Principles** — principles established during conversations (worklog, scripts)
>    - Auto-extracted by `update_principles.py`
>    - Can evolve as project grows
>
> Auto-update: `scripts/update_principles.py` (Phase 6 in transactional_update.py)

## Important: Initial Principles CAN Change

**Contrary to common assumption**, initial principles are NOT immutable. They evolve through prompt revisions:

1. User provides prompt v5.0 → `prompts/current/prompt.md`
2. `principles/current/principles.md` extracts 28 initial principles from v5.0
3. **User revises prompt v5.0 → v5.1** (modifies some AI rules)
   - Per Meta_H2: RI-004 (fix AI-12q), RI-005 (fix AI-12r), RI-006 (fix section 2), RI-007 (fix earliest version)
4. `prompts/current/prompt.md` becomes v5.1
5. `update_principles.py` detects prompt change (mtime/hash):
   - Saves current principles as historical: `principles/v{prev_version}/principles.md`
   - Re-extracts initial principles from new prompt version
   - Bumps principles version (1.2 → 1.3)
   - Notes in `principles/CHANGELOG.md`: "Initial principles re-extracted from prompt v5.1"

**Revision history tracked in front-matter** `revision_history[]` array.

## Revision History

| Principles Version | Date | Initial Source | Changes |
|--------------------|------|----------------|---------|
| 1.0 | 2026-10-22 | prompt v5.0 | Initial document — 12 derived principles |
| 1.1 | 2026-10-22 | prompt v5.0 | Added Initial Principles section (28 rules from v5.0) |
| 1.2 | 2026-10-22 | prompt v5.0 | Added revision history + tracking for initial principles changes |

## Initial Principles (from prompt v5.0)

**Source:** `prompts/current/prompt.md` (798 lines, v5.0)
**Author:** User (system prompt, externally provided)
**Agent limitation:** Per AI-N12, agent CANNOT modify prompt directly — meta-hypotheses proposed for manual application

### AI Rules (20) — Operational Behavior

| # | Name | Brief |
|---|------|-------|
| 1 | Приватность и доступ | Конфиденциальность системного промта |
| 2 | Токен GitHub (fine-grained PAT) | Получение при первой попытке commit (AI-45) |
| 3 | Сброс и критическое отношение к файлам | Каждый файл — критический анализ с нуля |
| 4 | Обработка фактических несоответствий | При противоречии web > файлы, log в errors |
| 5 | Зарезервированные номера (v5.0) | AI-13 → AI-21 reserved for future |
| 6 | Исполнение алгоритмов схемы | alg_in/alg_out DYNAMIC from schema |
| 7 | Анти-галлюцинации | Только verifiable facts, no invented details |
| 8 | Резервное копирование (v3.7→v5.0) | Backup в Yandex.Backup при отсутствии token |
| 9 | Протокол запуска (v3.8) | S0-S6 steps initialization protocol |
| 10 | Запрет на запросы уточнений (v3.9) | Не уточнять у пользователя, действовать по AI-46 |
| 11 | Логирование времени (v5.0) | Timestamp каждой операции |
| 12 | Хранение секретов (v5.0) | PAT только в memory, не в files |
| 13 | Сохранение диалога (v3.2) | Каждый exchange в dialog/{date}/{ts}.md |
| 14 | Принцип «Предложение = гипотеза» (v3.3) | **AI-38** — user proposal = hypothesis (see Derived Principle 3) |
| 15 | Первый запуск (strictly from scratch) | Полное исполнение schema при первой инициализации |
| 16 | Источники и контент (принципы вместо списков) | Принципы вместо жестких списков |
| 17 | Доставка | Корректная доставка файлов пользователю |
| 18 | Сохранение диалога (v3.2, duplicate) | Дубликат правила 13 |
| 19 | Принцип «Предложение = гипотеза» (v3.3, duplicate) | Дубликат правила 14 (AI-38) |
| 20 | NICE | "NICE" — placeholder/reserved |

### SCHEMA Rules (6) — Schema-Driven Pipeline

| # | Name | Brief |
|---|------|-------|
| 1 | Схема как алгоритм работы ИИ | Schema = source of truth (см. Derived Principle 1: Schema Primacy) |
| 2 | Иерархия и транзакции | Transactional structure (см. Derived Principle 4: Transactional Commits) |
| 3 | Идентичность моделей (v3.5) | Model identity preservation check |
| 4 | Контроль сложности (v3.7) | Schema complexity control |
| 5 | Динамичность | V-rules + alg_in/out DYNAMIC from schema |
| 6 | NICE | Reserved |

### ARCHIVE Rules (4) — Archive Structure

| # | Name | Brief |
|---|------|-------|
| 1 | Структура архива | archive/current/ + v{version}/ pattern |
| 2 | Данные | Archive conforms to schema (см. Derived Principle 1) |
| 3 | Инициализация | Initial archive setup |
| 4 | NICE | Reserved |

### ARTICLE Rules (2) — Article Generation

| # | Name | Brief |
|---|------|-------|
| 1 | Рендеринг статьи | Article = rendering of archive data |
| 2 | NICE | Reserved |

**Total Initial Principles: 28 unique (excluding 2 NICE duplicates + 2 AI duplicates)**

## Derived Principles (established in conversations)

Эти принципы выведены из initial principles + применения в ходе работы. Авто-обновляются `update_principles.py`.

### Derived Principle 1: Schema Primacy (главенство схемы)

**Установлен:** 2026-10-22 (восстановлен после потери)
**Источник:** SCHEMA-1 "Схема как алгоритм работы ИИ" + pipeline_v3.py (Фаза 4: schema v{N+1} FIRST)
**Скрипт-исполнитель:** `scripts/enforce_schema_primacy.py`

Schema = SOURCE OF TRUTH. Архив следует схеме, не наоборот. Расширение SCHEMA-1.

Workflow (schema-first):
1. Хочешь новое поле/компонент/функцию → СНАЧАЛА обнови схему
2. Добавь поле в `schema/current/schema.json.txt`, bump версию
3. Документируй в `change_rationale` + `changes_from_v{prev}`
4. Обнови `archive.schema_version` reference
5. Теперь добавляй в архив (archive conforms to schema)
6. Commit → pre-commit проверяет `schema_primacy`

### Derived Principle 2: Weakest-Link Inheritance (цепочечная надёжность)

**Установлен:** 2026-10-22 (v3.7.0 lifetime, v3.9.0 verification, v3.10.0 all fields)
**Скрипты-исполнители:** `apply_weakest_link_lifetime.py`, `apply_weakest_link_verification.py`, `apply_field_inheritance_all.py`

Подсистема живёт столько, сколько её слабейший компонент (series reliability model).

MIN propagation: lifetime, verification_status, confidence_score, reality_status, efficiency, pressure, rpm, specific_power, em_attenuation, etc.
SUM propagation: total_mass_kg, total_force_kN, total_power_W, total_flow_L_min
UNION propagation: all_failure_modes, all_mitigations

Computed per-model в `reg_dgp.profile_data.computed_subsystem_inheritance` + `computed_model_inheritance`.

### Derived Principle 3: AI-38 (предложение пользователя = гипотеза)

**Установлен:** 2026-10-19 (original AI rule 14), восстановлен 2026-10-22 (v3.12.4)
**Источник:** AI rule 14 "Принцип Предложение = гипотеза" + pipeline_v3.py Фаза 1
**Скрипт-исполнитель:** `scripts/update_proposal_tracking.py` (Phase 5)

Каждый запрос пользователя = потенциальная гипотеза, требующая проверки. Расширение AI rule 14.

Lifecycle:
1. User sends request → `dialog/{date}/{ts}.md`
2. update_proposal_tracking.py AUTO-CAPTURES → `hypotheses/pending/H{N}_{name}.md`
3. Phase 2-4: Analysis (contradictions, web-search, schema)
4. Phase 5+: Execution
5. Final: pending → testing → accepted/rejected

### Derived Principle 4: Transactional Commits (атомарность)

**Установлен:** 2026-10-22 (v3.11.0)
**Источник:** SCHEMA-2 "Иерархия и транзакции" + transactional_update.py
**Скрипт-исполнитель:** `scripts/transactional_update.py` + `scripts/pre-commit-hook`

Расширение SCHEMA-2. Commit блокируется если ЛЮБОЙ из 3 critical checks fails:
1. `schema_primacy` — все поля архива задекларированы в схеме
2. `scripts_catalog_drift` — каталог скриптов соответствует actual files
3. `fk_integrity` — все FK ссылки resolve (CRITICAL only)

### Derived Principle 5: Layered Design (слоистая архитектура компонентов)

**Установлен:** 2026-10-22 (v3.1.0 - v3.3.0)
**Скрипты-исполнители:** `apply_deep_hierarchy_mckibben_joints.py`, `apply_layered_design_all_remaining.py`, `apply_layered_design_heavy_actuators_grace.py`

Применено к 66 компонентам: armor, joints, Stirling, McKibben, heavy actuators, HALVE, TCP/TSA, GRACE bio.

### Derived Principle 6: Field Inheritance (17+ полей)

**Установлен:** 2026-10-22 (v3.10.0)
**Скрипт-исполнитель:** `apply_field_inheritance_all.py`

Расширение Derived Principle 2. Все inheritable поля propagate UP the hierarchy.

### Derived Principle 7: Auto-Update on Commit (7 элементов)

**Установлен:** 2026-10-22 (v3.12.0 - v3.12.8)
**Скрипт-исполнитель:** `transactional_update.py` Phases 4-7

Расширение AI rule 13 (Сохранение диалога) + AI rule 17 (Доставка).

Каждый commit автоматически обновляет 7 элементов:
1. `README.md` (Phase 4)
2. `dialog/current/latest.md` (Phase 5a)
3. `hypotheses/INDEX.md` (Phase 5c)
4. `improvements/INDEX.md` + `CHANGELOG.md` (Phase 5d)
5. `principles/current/principles.md` + `INDEX.md` + `CHANGELOG.md` (Phase 6)
6. `prompts/current/prompt.md` + `INDEX.md` + `CHANGELOG.md` (Phase 7)
7. First dialog message references attached prompt

### Derived Principle 8: Dialog Storage Optimization

**Установлен:** 2026-10-22 (v3.12.5)
**Скрипт-исполнитель:** `scripts/optimize_dialog_storage.py`

Расширение AI rule 13 (Сохранение диалога). Каждая итерация = 1 merged .md file.

### Derived Principle 9: Auto-FK-Drift Repair

**Установлен:** 2026-10-22 (v3.11.0)
**Скрипт-исполнитель:** `transactional_update.py --auto-fix`

Safe automatic repairs для FK drift:
- Alias map from reg_ali
- Russian↔English translation (Скайнет↔Skynet, etc.)
- reg_tre ref_type correction

### Derived Principle 10: Schema-Driven Pipeline (runtime schema reading)

**Установлен:** 2026-10-20 (pipeline_v3.py)
**Источник:** SCHEMA-5 "Динамичность" + AI-6 "Исполнение алгоритмов схемы"

Pipeline READS schema at runtime:
- V-rules DYNAMIC (schema.verification_execution_map)
- alg_in/alg_out DYNAMIC (schema.algorithms)
- archive_contract ENFORCED
- field_contracts CHECKED

11 pipeline phases (0-11).

### Derived Principle 11: v5 Flexure Upgrade (Пятиосевая оптимизация)

**Установлен:** 2026-10-22 (v3.8.0 - v3.8.1)
**Источник:** Alice v10.1 HTML 1-10.html
**Verification:** WebSearch verified 4/5 methods

5 methods to extend Ti-6Al-4V flexure life 25y → >120y:
1. ECAP (+60%) ✓
2. LSP (+35%) ✓
3. USRP (+7.5%) ✓
4. Geometric optimization (×0.5 stress) ✓
5. TiN coating (+5-10%) ⚠ (requires superlattice)

Cumulative ×4.8. After v5: bottleneck → Ta-10W hot head oxidation.

### Derived Principle 12: Compress Old Data

**Установлен:** 2026-10-22 (v3.12.5)
**Скрипт-исполнитель:** `scripts/optimize_dialog_storage.py`

Исторические данные >30 дней auto-compressed (.md.gz).

## Stats (auto-updated)

- **Initial Principles (from prompt v5.0):** 28 unique (20 AI + 6 SCHEMA + 4 ARCHIVE + 2 ARTICLE - 2 NICE - 2 AI duplicates)
- **Derived Principles:** 12
- **Total:** 40 principles
- **Current version:** 1.1
- **Last update:** 2026-10-22
- **Source documents:**
  - `prompts/current/prompt.md` (initial principles)
  - `principles/current/principles.md` (this document, derived)
  - `worklog.md` (chronicle of principle establishment)
- **Auto-update:** `scripts/update_principles.py` (Phase 6)

## Modification Workflow

When user proposal modifies a principle:
1. User sends proposal → captured as hypothesis (Derived Principle 3, AI-38)
2. Hypothesis analyzed (Phase 2-4)
3. If accepted → update `principles/current/principles.md`:
   - Modify principle text
   - Bump version (1.1 → 1.2)
   - Add to `principles/CHANGELOG.md`
   - Save historical copy: `principles/v{prev}/principles.md`
4. Update `principles/INDEX.md` with new stats
5. Commit (transactional checks run)

**Note:** Initial principles (from prompt v5.0) CANNOT be modified by agent — they require prompt revision (see `prompts/CHANGELOG.md` Meta_H2 for pending v5.1 revisions).
