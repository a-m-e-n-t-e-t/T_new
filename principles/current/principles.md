---
version: 1.0
last_updated: 2026-10-22
auto_update: true
source: extracted from pipeline_v3.py, transactional_update.py, worklog.md
principle_count: 12
---

# Skynet Archive — Principles (current)

> Свод принципов, управляющих развитием репозитория Skynet Archive.
> Принципы извлечены из pipeline_v3.py, transactional_update.py, worklog.md, и установлены в ходе диалога.
> Автообновление: scripts/update_principles.py (Phase 6 в transactional_update.py)

## Принцип 1: Schema Primacy (главенство схемы)

**Установлен:** 2026-10-22 (восстановлен после потери)
**Источник:** pipeline_v3.py (Фаза 4: schema v{N+1} FIRST)
**Скрипт-исполнитель:** `scripts/enforce_schema_primacy.py`

Schema = SOURCE OF TRUTH. Архив следует схеме, не наоборот.

Workflow (schema-first):
1. Хочешь новое поле/компонент/функцию → СНАЧАЛА обнови схему
2. Добавь поле в `schema/current/schema.json.txt`, bump версию
3. Документируй в `change_rationale` + `changes_from_v{prev}`
4. Обнови `archive.schema_version` reference
5. Теперь добавляй в архив (archive conforms to schema)
6. Commit → pre-commit проверяет `schema_primacy`

**Запрещено:** `detect_schema_archive_drift.py --update` (auto-add полей из архива в схему — backwards). Использовать `--force-update` только в крайнем случае.

## Принцип 2: Weakest-Link Inheritance (цепочечная надёжность)

**Установлен:** 2026-10-22 (v3.7.0 lifetime, v3.9.0 verification, v3.10.0 all fields)
**Скрипты-исполнители:** `apply_weakest_link_lifetime.py`, `apply_weakest_link_verification.py`, `apply_field_inheritance_all.py`

Подсистема живёт столько, сколько её слабейший компонент (series reliability model).

MIN propagation:
- `lifetime_years_numeric` (MIN) → bottleneck component
- `verification_status` (MIN by rank) → weakest verification
- `confidence_score` (MIN) → lowest confidence
- `reality_status` (MIN by rank) → most speculative
- `efficiency_pct`, `pressure_MPa`, `rpm_max`, `specific_power_W_kg` (MIN)
- `operating_temp_max_c`, `thermal_limit_c` (MIN — most restrictive)
- `em_attenuation_db`, `impact_absorption_pct` (MIN)

SUM propagation:
- `total_subsystem_mass_kg` = SUM(default_mass_kg_each × count)
- `total_subsystem_peak_force_kN` = SUM(peak_force_kN_full × count)
- `total_subsystem_power_output_W` = SUM(power_output_per_unit_W × count)

UNION propagation:
- `all_failure_modes` = UNION of degradation.failure_modes
- `all_mitigations` = UNION of degradation.mitigations

Computed per-model in `reg_dgp.profile_data.computed_subsystem_inheritance` + `computed_model_inheritance`.

## Принцип 3: AI-38 (предложение пользователя = гипотеза)

**Установлен:** 2026-10-19 (original), восстановлен 2026-10-22 (v3.12.4)
**Источник:** pipeline_v3.py (Фаза 1: ПРЕДЛОЖЕНИЕ ПОЛЬЗОВАТЕЛЯ → ГИПОТЕЗА)
**Скрипт-исполнитель:** `scripts/update_proposal_tracking.py` (Phase 5)

Каждый запрос пользователя = потенциальная гипотеза, требующая проверки, доработки и оптимизации.

Lifecycle:
1. User sends request → `dialog/{date}/{ts}.md` (merged format)
2. update_proposal_tracking.py AUTO-CAPTURES → `hypotheses/pending/H{N}_{name}.md`
3. Phase 2-4: Analysis (contradictions, web-search, schema)
4. Phase 5+: Execution
5. Final: pending → testing → accepted/rejected (file moved between subdirs)

## Принцип 4: Transactional Commits (атомарность)

**Установлен:** 2026-10-22 (v3.11.0)
**Скрипт-исполнитель:** `scripts/transactional_update.py` + `scripts/pre-commit-hook`

Commit блокируется если ЛЮБОЙ из 3 critical checks fails:
1. `schema_primacy` — все поля архива задекларированы в схеме
2. `scripts_catalog_drift` — каталог скриптов соответствует actual files
3. `fk_integrity` — все FK ссылки resolve к existing records (CRITICAL only)

Различие:
- **CRITICAL** — блокирует commit (refs to non-existent records)
- **WARNING** — позволяет commit (known orphans from reg_ali without canonical)

Auto-fix (с `--auto-fix`):
- `used_in_models` aliases (alias map + Russian↔English translation)
- `reg_tre` ref_types (wrong type → correct)
- `model_relations` refs (alias + translation)

## Принцип 5: Layered Design (слоистая архитектура компонентов)

**Установлен:** 2026-10-22 (v3.1.0 - v3.3.0)
**Скрипты-исполнители:** `apply_deep_hierarchy_mckibben_joints.py`, `apply_layered_design_all_remaining.py`, `apply_layered_design_heavy_actuators_grace.py`

Сложные компоненты имеют многослойную структуру с sub-assemblies.

Структура `evolution.layered_design`:
- `sub_assemblies[]` — список подсборок с {name, materials[], function}
- `upgrade_materials[]` — список материалов с {role, material_id, name, ...}
- `performance` — характеристики (lifetime, fatigue, efficiency, etc.)
- `improvements[]` — применённые улучшения (deprecated в v3.5.0 — reverted)

Применено к 66 компонентам: armor (5), joints (2), Stirling (3), McKibben (10), heavy actuators (19), HALVE (11), TCP/TSA (6), GRACE bio (5), subdermal (1), vertebrae (1), heart pumps (2), hands/feet (1).

## Принцип 6: Field Inheritance (17+ полей)

**Установлен:** 2026-10-22 (v3.10.0)
**Скрипт-исполнитель:** `apply_field_inheritance_all.py`

Все inheritable поля propagate UP the hierarchy (component → sub-assembly → subsystem → model) using weakest-link/aggregation/union logic. См. Принцип 2 для деталей.

## Принцип 7: Auto-Update on Commit (5 элементов)

**Установлен:** 2026-10-22 (v3.12.0 - v3.12.3)
**Скрипт-исполнитель:** `transactional_update.py` Phases 4-5

Каждый commit автоматически обновляет:
1. `README.md` (Phase 4) — badges, stats, recent changes, registry table
2. `dialog/current/latest.md` (Phase 5a) — latest conversation
3. `hypotheses/INDEX.md` (Phase 5c) — stats + lifecycle documentation
4. `improvements/INDEX.md` + `CHANGELOG.md` (Phase 5d) — improvement tracking
5. `principles/current/principles.md` (Phase 6 — NEW) — this document

## Принцип 8: Dialog Storage Optimization

**Установлен:** 2026-10-22 (v3.12.5)
**Скрипт-исполнитель:** `scripts/optimize_dialog_storage.py`

- Каждая итерация хранится как **1 merged .md file** (не 3 файла)
- Формат: YAML front-matter + `## User Request` + `## AI Response`
- `dialog/current/latest.md` — single canonical latest
- Итерации старше 30 дней → `.md.gz` (auto-gzip)

## Принцип 9: Auto-FK-Drift Repair

**Установлен:** 2026-10-22 (v3.11.0)
**Скрипт-исполнитель:** `transactional_update.py --auto-fix`

Safe automatic repairs:
- Alias map from `reg_ali` (orphan_model_id → canonical_model_id)
- Russian↔English translation (Скайнет↔Skynet, Миниган↔Minigun, Оружиеs↔Weapons, etc.)
- Special hardcoded translations (M134_Minigun_Skynet, Mimetic_Polyalloy_Weapons, etc.)
- reg_tre ref_type correction (material ↔ technology when ref points to wrong registry)

Known unresolved orphans (WARNING only, not blocking):
- Cameron (T-888 character, no canonical model)
- Skynet_Assault_Cannon (no equivalent model)
- T-825V (variant, no canonical)
- melee (generic, not a model)

## Принцип 10: Schema-Driven Pipeline (runtime schema reading)

**Установлен:** 2026-10-20 (pipeline_v3.py)
**Источник:** pipeline_v3.py

Pipeline READS schema at runtime:
- V-rules are DYNAMIC (read from `schema.verification_execution_map`)
- alg_in/alg_out steps are DYNAMIC (read from `schema.algorithms`)
- `archive_contract` is ENFORCED
- `field_contracts` are CHECKED

Pipeline phases (11):
- Phase 0: GitHub sync
- Phase 1: User proposal → hypothesis (AI-38, Принцип 3)
- Phase 2: Hypothesis analysis
- Phase 3: Web-search
- Phase 4: Schema analysis (schema FIRST, Принцип 1)
- Phase 5: Pipeline reads schema
- Phase 6: alg_in → archive
- Phase 7: Archive data
- Phase 8: V-rules (dynamic)
- Phase 9: alg_out → article
- Phase 10: Dialog + commit + push + auto-update
- Phase 11: Chat report

## Принцип 11: v5 Flexure Upgrade (Пятиосевая оптимизация)

**Установлен:** 2026-10-22 (v3.8.0 - v3.8.1)
**Источник:** Alice v10.1 HTML 1-10.html
**Verification:** WebSearch verified 4/5 methods

5 methods to extend Ti-6Al-4V flexure life from 25y to >120y:
1. **ECAP** (Equal-Channel Angular Pressing) — 250nm grain, +60% fatigue (VERIFIED ✓)
2. **LSP** (Laser Shock Peening) — +35% (VERIFIED ✓, conservative)
3. **USRP** (Ultrasonic Surface Rolling Process) — +7.5% (VERIFIED ✓, conservative)
4. **Geometric optimization** — 8 discs × 0.15mm, 720° spiral, stress ×0.5 (VERIFIED ✓)
5. **TiN coating** — +5-10% (PARTIALLY VERIFIED ⚠ — requires TiN/AlN superlattice, not single-layer)

Cumulative multiplier: ×4.8 (95.8 → ~460 MPa fatigue limit)
Safety factor: 0.44 → 9.2×
Flexure life: 25y → >120y

After v5: bottleneck shifts from flexures → Ta-10W hot head oxidation (mitigated by silicide coating, 1000-1125°C limit per NASA).

## Принцип 12: Compress Old Data

**Установлен:** 2026-10-22 (v3.12.5)
**Скрипт-исполнитель:** `scripts/optimize_dialog_storage.py`

Historical data older than 30 days auto-compressed:
- dialog iterations → `.md.gz` (~50-70% size reduction)
- (future: archive versions, schema versions — same pattern)

## Stats (auto-updated)

- **Total principles:** 12
- **Established:** 2026-10-19 to 2026-10-22
- **Last update:** 2026-10-22
- **Auto-update method:** `scripts/update_principles.py`
- **Storage:** `principles/current/principles.md` (canonical) + `principles/v{version}/principles.md` (historical)

## Modification Workflow

When user proposal modifies a principle:
1. User sends proposal → captured as hypothesis (Принцип 3, AI-38)
2. Hypothesis analyzed (Phase 2-4)
3. If accepted → update `principles/current/principles.md`:
   - Modify principle text
   - Bump version (1.0 → 1.1)
   - Add to `principles/CHANGELOG.md`
   - Save historical copy: `principles/v{prev}/principles.md`
4. Update `principles/INDEX.md` with new stats
5. Commit (transactional checks run)

Auto-detect principle modification keywords:
- "принцип", "principle", "правило", "rule"
- "V-rule", "v_rule"
- "schema-first", "schema primacy"
- "weakest-link", "наследование"
- "layered", "слоист"
