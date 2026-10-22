---
version: 2.3
last_updated: 2026-10-22
auto_update: true
source: extracted from prompt v5.0 (initial) + established during conversations (derived)
prompt_snapshot: prompts/current/prompt.md (v5.0, IMMUTABLE — initial concept, stored as history)
initial_principles_count: 28
derived_principles_count: 12
total_principles_count: 40
principle_type: dynamic (all principles can evolve independently of prompt)
last_modification: User proposal detected with keywords: principle, schema-first. Review and apply manually if principle text needs update.
---

# Skynet Archive — Principles (current)

> **ВСЕ принципы хранятся здесь** (initial + derived), могут динамически меняться.
>
> **Промпт** (`prompts/current/prompt.md`) = начальный концепт v5.0 — IMMUTABLE, хранится как ИСТОРИЯ (snapshot of where we started).
>
> Принципы extracted from промпт — это LIVE версия, которая может быть модифицирована независимо от промпта.
>
> Auto-update: `scripts/update_principles.py` (Phase 6 in transactional_update.py)

## Архитектура

```
prompts/current/prompt.md  ← IMMUTABLE INITIAL CONCEPT (v5.0, frozen snapshot)
        ↓ extracted (initial principles)
        ↓
principles/current/principles.md  ← ALL PRINCIPLES (28 initial + 12 derived = 40)
                                    - LIVE version (can be modified)
                                    - Initial principles EVOLVE independently of prompt
                                    - Derived principles also dynamic
```

**Принцип работы:**
- При старте проекта: 28 initial principles extracted из prompt v5.0 → principles/
- В ходе работы: principles могут модифицироваться (initial AND derived)
- Промпт остаётся IMMUTABLE — это snapshot концепта, на котором мы стартовали
- Historical versions of principles: `principles/v{version}/principles.md`

## Initial Principles (28, extracted from prompt v5.0 — LIVE, can be modified)

**Source:** `prompts/current/prompt.md` (IMMUTABLE v5.0 snapshot)
**Note:** These are the LIVE versions of initial rules. They can be MODIFIED as project evolves. The prompt stays unchanged.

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
| 14 | Принцип «Предложение = гипотеза» (v3.3) | AI-38 — user proposal = hypothesis |
| 15 | Первый запуск (strictly from scratch) | Полное исполнение schema при первой инициализации |
| 16 | Источники и контент (принципы вместо списков) | Принципы вместо жестких списков |
| 17 | Доставка | Корректная доставка файлов пользователю |
| 18-19 | (duplicates) | Дубликаты правил 13-14 |
| 20 | NICE | Placeholder/reserved |

### SCHEMA Rules (6) — Schema-Driven Pipeline

| # | Name | Brief |
|---|------|-------|
| 1 | Схема как алгоритм работы ИИ | Schema = source of truth |
| 2 | Иерархия и транзакции | Transactional structure |
| 3 | Идентичность моделей (v3.5) | Model identity preservation check |
| 4 | Контроль сложности (v3.7) | Schema complexity control |
| 5 | Динамичность | V-rules + alg_in/out DYNAMIC from schema |
| 6 | NICE | Reserved |

### ARCHIVE Rules (4) — Archive Structure

| # | Name | Brief |
|---|------|-------|
| 1 | Структура архива | archive/current/ + v{version}/ pattern |
| 2 | Данные | Archive conforms to schema |
| 3 | Инициализация | Initial archive setup |
| 4 | NICE | Reserved |

### ARTICLE Rules (2) — Article Generation

| # | Name | Brief |
|---|------|-------|
| 1 | Рендеринг статьи | Article = rendering of archive data |
| 2 | NICE | Reserved |

## Derived Principles (12, established in conversations)

Эти принципы выведены в ходе применения initial principles + dialog с пользователем.

### Принцип 1: Schema Primacy (главенство схемы)

**Установлен:** 2026-10-22 (восстановлен после потери)
**Extends:** SCHEMA-1 "Схема как алгоритм работы ИИ" + pipeline_v3.py (Фаза 4: schema v{N+1} FIRST)
**Скрипт-исполнитель:** `scripts/enforce_schema_primacy.py`

Schema = SOURCE OF TRUTH. Архив следует схеме, не наоборот.

Workflow (schema-first):
1. Хочешь новое поле/компонент/функцию → СНАЧАЛА обнови схему
2. Добавь поле в `schema/current/schema.json.txt`, bump версию
3. Документируй в `change_rationale` + `changes_from_v{prev}`
4. Обнови `archive.schema_version` reference
5. Теперь добавляй в архив (archive conforms to schema)
6. Commit → pre-commit проверяет `schema_primacy`

### Принцип 2: Weakest-Link Inheritance (цепочечная надёжность)

**Установлен:** 2026-10-22 (v3.7.0 lifetime, v3.9.0 verification, v3.10.0 all fields)
**Скрипты-исполнители:** `apply_weakest_link_lifetime.py`, `apply_weakest_link_verification.py`, `apply_field_inheritance_all.py`

Подсистема живёт столько, сколько её слабейший компонент (series reliability model).

MIN propagation: lifetime, verification_status, confidence_score, reality_status, efficiency, pressure, rpm, specific_power, em_attenuation
SUM propagation: total_mass_kg, total_force_kN, total_power_W, total_flow_L_min
UNION propagation: all_failure_modes, all_mitigations

### Принцип 3: AI-38 (предложение пользователя = гипотеза)

**Установлен:** 2026-10-19 (original), восстановлен 2026-10-22 (v3.12.4)
**Extends:** AI rule 14 "Принцип Предложение = гипотеза" + pipeline_v3.py Фаза 1
**Скрипт-исполнитель:** `scripts/update_proposal_tracking.py` (Phase 5)

Каждый запрос пользователя = потенциальная гипотеза, требующая проверки.

Lifecycle:
1. User sends request → `dialog/{date}/{ts}.md`
2. update_proposal_tracking.py AUTO-CAPTURES → `hypotheses/pending/H{N}_{name}.md`
3. Phase 2-4: Analysis
4. Phase 5+: Execution
5. Final: pending → testing → accepted/rejected

### Принцип 4: Transactional Commits (атомарность)

**Установлен:** 2026-10-22 (v3.11.0)
**Extends:** SCHEMA-2 "Иерархия и транзакции"
**Скрипт-исполнитель:** `scripts/transactional_update.py` + `scripts/pre-commit-hook`

Commit блокируется если ЛЮБОЙ из 3 critical checks fails:
1. `schema_primacy` — все поля архива задекларированы в схеме
2. `scripts_catalog_drift` — каталог скриптов соответствует actual files
3. `fk_integrity` — все FK ссылки resolve (CRITICAL only)

### Принцип 5: Layered Design (слоистая архитектура компонентов)

**Установлен:** 2026-10-22 (v3.1.0 - v3.3.0)
**Скрипты-исполнители:** `apply_deep_hierarchy_mckibben_joints.py`, `apply_layered_design_all_remaining.py`, `apply_layered_design_heavy_actuators_grace.py`

Применено к 66 компонентам: armor, joints, Stirling, McKibben, heavy actuators, HALVE, TCP/TSA, GRACE bio.

### Принцип 6: Field Inheritance (17+ полей)

**Установлен:** 2026-10-22 (v3.10.0)
**Скрипт-исполнитель:** `apply_field_inheritance_all.py`

Расширение Принципа 2. Все inheritable поля propagate UP the hierarchy.

### Принцип 7: Auto-Update on Commit (7 элементов)

**Установлен:** 2026-10-22 (v3.12.0 - v3.12.8)
**Extends:** AI rule 13 (Сохранение диалога) + AI rule 17 (Доставка)
**Скрипт-исполнитель:** `transactional_update.py` Phases 4-7

Каждый commit автоматически обновляет 7 элементов:
1. `README.md` (Phase 4)
2. `dialog/current/latest.md` (Phase 5a)
3. `hypotheses/INDEX.md` (Phase 5c)
4. `improvements/INDEX.md` + `CHANGELOG.md` (Phase 5d)
5. `principles/current/principles.md` + `INDEX.md` + `CHANGELOG.md` (Phase 6)
6. `prompts/current/prompt.md` + `INDEX.md` + `CHANGELOG.md` (Phase 7)
7. First dialog message references attached prompt

### Принцип 8: Dialog Storage Optimization

**Установлен:** 2026-10-22 (v3.12.5)
**Extends:** AI rule 13 (Сохранение диалога)
**Скрипт-исполнитель:** `scripts/optimize_dialog_storage.py`

Каждая итерация = 1 merged .md file. Старше 30 дней → .md.gz.

### Принцип 9: Auto-FK-Drift Repair

**Установлен:** 2026-10-22 (v3.11.0)
**Скрипт-исполнитель:** `transactional_update.py --auto-fix`

Safe automatic repairs для FK drift:
- Alias map from reg_ali
- Russian↔English translation (Скайнет↔Skynet, etc.)
- reg_tre ref_type correction

### Принцип 10: Schema-Driven Pipeline (runtime schema reading)

**Установлен:** 2026-10-20 (pipeline_v3.py)
**Extends:** SCHEMA-5 "Динамичность" + AI-6 "Исполнение алгоритмов схемы"

Pipeline READS schema at runtime:
- V-rules DYNAMIC (schema.verification_execution_map)
- alg_in/alg_out DYNAMIC (schema.algorithms)
- archive_contract ENFORCED
- field_contracts CHECKED

11 pipeline phases (0-11).

### Принцип 11: v5 Flexure Upgrade (Пятиосевая оптимизация)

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

### Принцип 12: Compress Old Data

**Установлен:** 2026-10-22 (v3.12.5)
**Скрипт-исполнитель:** `scripts/optimize_dialog_storage.py`

Исторические данные >30 дней auto-compressed (.md.gz).

## Stats (auto-updated)

- **Initial Principles:** 28 (extracted from prompt v5.0, LIVE version — can be modified)
- **Derived Principles:** 12 (established in conversations)
- **Total:** 40 principles
- **Current version:** 2.1
- **Last update:** 2026-10-22
- **Auto-update:** `scripts/update_principles.py` (Phase 6)
- **Prompt snapshot:** `prompts/current/prompt.md` (v5.0, IMMUTABLE)

## Modification Workflow

ALL principles (initial + derived) can be modified through user proposals:

When user proposal modifies ANY principle:
1. User sends proposal → captured as hypothesis (Принцип 3, AI-38)
2. Hypothesis analyzed (Phase 2-4)
3. If accepted → update `principles/current/principles.md`:
   - Modify principle text (initial OR derived)
   - Bump version (2.1 → 2.2)
   - Add to `principles/CHANGELOG.md`
   - Save historical copy: `principles/v{prev}/principles.md`
4. Update `principles/INDEX.md` with new stats
5. Commit (transactional checks run)

**The prompt file is IMMUTABLE** — it's the frozen snapshot of where we started.
- `prompts/current/prompt.md` is never modified
- New prompt versions (if user provides them) go to `prompts/v{new_version}/prompt.md` as separate immutable snapshots
