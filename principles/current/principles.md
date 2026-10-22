---
version: 2.0
last_updated: 2026-10-22
auto_update: true
source: established during conversations (worklog.md, scripts, transactions)
initial_rules_source: prompts/current/prompt.md (constant, v5.0)
derived_principles_count: 12
principle_type: dynamic (evolves through conversations)
---

# Skynet Archive — Principles (current)

> **Принципы = динамические данные**, установленные в ходе работы.
>
> **Начальные правила** (AI/SCHEMA/ARCHIVE/ARTICLE) хранятся в `prompts/current/prompt.md` — это КОНСТАНТНЫЕ начальные данные.
>
> Принципы НЕ дублируют содержимое промпта — они ссылаются на него и расширяют.
>
> Auto-update: `scripts/update_principles.py` (Phase 6 in transactional_update.py)

## Архитектура

```
prompts/current/prompt.md  ← КОНСТАНТНЫЕ начальные правила (AI-1..AI-20, SCHEMA-1..6, ARCHIVE-1..4, ARTICLE-1..2)
        ↑ reference
        |
principles/current/principles.md  ← ДИНАМИЧЕСКИЕ принципы (12 derived)
                                    - established in conversations
                                    - extend/specialize initial rules
                                    - auto-updated by update_principles.py
```

**Разделение ответственности:**
- `prompts/` — авторские начальные правила (user-provided)
- `principles/` — динамические принципы, выведенные из применения initial rules + conversations

## Reference to Initial Rules

Начальные правила определены в **`prompts/current/prompt.md`** (v5.0, 798 строк, 28 правил в 4 категориях):

- **AI Rules (20)** — operational behavior (Приватность, PAT, AI-38 hypothesis, etc.)
- **SCHEMA Rules (6)** — schema-driven pipeline (Schema=source of truth, transactions, etc.)
- **ARCHIVE Rules (4)** — archive structure
- **ARTICLE Rules (2)** — article generation

See `prompts/current/prompt.md` for full text. See `prompts/INDEX.md` for stats.

При изменении промпта (v5.0 → v5.1) `update_principles.py` просто отмечает это в CHANGELOG (без re-extraction, поскольку принципы не дублируют содержимое промпта).

## Динамические принципы (12)

Эти принципы установлены в ходе работы. Каждый ссылается на соответствующее начальное правило (если есть).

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

- **Derived Principles:** 12 (динамические, эволюционируют)
- **Initial Rules:** 28 (in `prompts/current/prompt.md`, constant)
- **Total:** 40 rules + principles
- **Current version:** 2.0
- **Last update:** 2026-10-22
- **Auto-update:** `scripts/update_principles.py` (Phase 6)
- **Initial rules source:** `prompts/current/prompt.md` (v5.0)

## Modification Workflow

When user proposal modifies a principle:
1. User sends proposal → captured as hypothesis (Принцип 3, AI-38)
2. Hypothesis analyzed (Phase 2-4)
3. If accepted → update `principles/current/principles.md`:
   - Modify principle text
   - Bump version (2.0 → 2.1)
   - Add to `principles/CHANGELOG.md`
   - Save historical copy: `principles/v{prev}/principles.md`
4. Update `principles/INDEX.md` with new stats
5. Commit (transactional checks run)

When prompt is revised (v5.0 → v5.1):
1. `prompts/current/prompt.md` updated (user manually applies revisions)
2. `update_prompts.py` detects change (Phase 7)
3. Notes in `prompts/CHANGELOG.md`
4. `update_principles.py` notes "Initial rules source updated" in `principles/CHANGELOG.md` (NO re-extraction needed — principles don't duplicate prompt content)
