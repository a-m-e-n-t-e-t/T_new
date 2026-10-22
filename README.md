# Skynet Archive Manager

> Автономный AI-управляемый репозиторий канонических моделей машин Скайнет (Terminator franchise) и их современных функциональных аналогов на 2025-2026+.

[![Archive](https://img.shields.io/badge/archive-v3.12.1-blue)]()
[![Schema](https://img.shields.io/badge/schema-v2.0.2-blue)]()
[![Models](https://img.shields.io/badge/models-167-brightgreen)]()
[![Components](https://img.shields.io/badge/components-182-brightgreen)]()
[![Materials](https://img.shields.io/badge/materials-123-brightgreen)]()
[![Scripts](https://img.shields.io/badge/scripts-78-9cf)]()
[![Schema Primacy](https://img.shields.io/badge/schema--primacy-enforced-red)]()
[![Transactional](https://img.shields.io/badge/commits-transactional-critical)]()

## Миссия

Создать наиболее близкие функционально (или более совершенные) аналоги моделей машин Скайнет, используя современные технологии 2025-2026+. Принцип schema-first: схема = источник истины, архив следует схеме.

Канон включает:
- **167 моделей** в реестре (минимум 51 по AI-46 — перевыполнено в 3+ раза)
- **37 гуманоидных T-серии** (T-1, T-70, T-600...T-5000, I-950)
- **12 не-гуманоидных HK-серии** (HK-Aerial, HK-Tank, HK-Drone, Hydrobot, Serpent, Spider tank, Mototerminator, Harvester, Aerostat, Mini-Hunter, Rimbot, T-7T)
- **2 Rev-серии от Legion** (Rev-7, Rev-9)
- **4 GRACE-spectrum модели** (GRACE-L/S/H/X — augmented humans)
- **+ расширяемо** web-верифицируемыми моделями


## Текущее состояние (auto-updated)

| Параметр | Значение |
|----------|----------|
| **Версия архива** | v3.12.1 |
| **Версия схемы** | v2.0.2 |
| **Последнее обновление** | 2026-10-22 |
| **Размер архива** | 17.06 MB |
| **Скриптов в каталоге** | 78 |
| **Моделей** | 167 |
| **Компонентов** | 182 |
| **Материалов** | 123 |
| **Технологий** | 169 |
| **reg_tre узлов** | 640 |
| **reg_dgp записей** | 174 |
| **reg_evolution записей** | 167 |
| **Layered components** | 66/182 |
| **Models with inheritance** | 158/167 |
| **Pre-commit hook** | ✓ installed (transactional) |
| **Schema primacy** | enforced |

## Ключевые возможности (auto-updated)

- ✅ **Layered design**: 66/182 компонентов с sub_assemblies + upgrade_materials
- ✅ **Weakest-link inheritance**: 158/167 моделей с computed_subsystem_inheritance
- ✅ **9 evolution directions** applied to all 167 models (v3 Stirling, thermal stealth, optical, cross-model, etc.)
- ✅ **Schema primacy enforced** — schema is source of truth, archive conforms
- ✅ **Transactional pre-commit hook** — 3 checks: schema_primacy + scripts_drift + fk_integrity
- ✅ **v5 Пятиосевая оптимизация флексур** — 5 methods (ECAP/LSP/USRP/geometry/TiN), ×4.8 multiplier, flexure life 25→120y
- ✅ **reg_dgp merged** — single-file archive (was 2 files before v3.5.0)
- ✅ **Auto-fix FK drift** — Russian↔English model name translation (Скайнет↔Skynet, etc.)
- ✅ **Field inheritance**: 17+ fields (lifetime, confidence, mass, force, power, failure_modes, mitigations)

## Реестры архива (auto-updated)

| Реестр | Описание | Записей |
|--------|----------|---------|
| `materials` | Материалы (Ti-MMC, B4C, SiC, Inconel 625, etc.) | 123 |
| `model_relations` | Model relationships | 71 |
| `models` | Модели Скайнет (канон + современные аналоги) | 167 |
| `reg_ali` | Alias registry (orphan model resolution) | 16 |
| `reg_cfb` | — | 158 |
| `reg_components` | Компоненты (с layered_design + degradation) | 182 |
| `reg_dgp` | Degradation profiles (with computed inheritance) | 174 |
| `reg_err` | — | 12 |
| `reg_evolution` | Evolution history (v1-v25+ + cross-model improvements) | 167 |
| `reg_ext` | External sources | 316 |
| `reg_rti` | RTI records | 423 |
| `reg_sub_layout` | Per-model subsystem layout | 167 |
| `reg_tre` | Subsystem tree (deep hierarchy) | 640 |
| `reg_typ` | Subsystem type taxonomy | 68 |
| `reg_vrd` | — | 30 |
| `reg_vrf` | — | 3 |
| `sao_iterations` | — | 51 |
| `sources` | Verified web sources | 107 |
| `subsystems` | — | 12 |
| `tech_analogues` | Tech analogues (legacy) | 158 |
| `technologies` | Технологии (Akida, FLIR, Stirling, etc.) | 169 |

## Последние изменения (auto-updated)

### Архив (последние 10 версий)

- v3.4.0: Apply 9 evolution directions to all 167 models — v3 Stirling (28 new) + technology_replacements (9 universal + Stirling-specific) + thermal_stealth (5 patterns) + optical (6 patterns) + cross_model (12 patterns) + assembly_bottlenecks (scaled per model)
- v3.5.0: Merge reg_dgp_data.json back into archive.json — external file was only 1.23 MB after v2.5.0 template compression (original 7.3 MB motivation gone). Single-file archive for simpler distribution + referential integrity.
- v3.6.0: Migrate component-specific degradation data from reg_dgp templates to component records (degradation field) — electronics_degradation_solutions → CPU components, endoskeleton lifetime → chassis, power_source lifetime → power components. reg_dgp keeps only per-MODEL data.
- v3.7.0: Apply weakest-link lifetime inheritance — assign degradation.lifetime_years to all 182 components, compute subsystem lifetime = MIN(components), model lifetime = MIN(subsystems). Per-model bottleneck identified.
- v3.8.0: Fix Alice v1-v9 version_history — add missing v5 Пятиосевая оптимизация флексур (5 methods: ECAP/LSP/USRP/geometry/TiN, ×4.8 cumulative, flexures 25y→>120y). Corrected v5 (was 'Am-241 switch' incorrectly — that's actually v7 in Alice's progression).
- v3.8.1: WebSearch verification of 5 v5 flexure methods — 4/5 VERIFIED (ECAP/LSP/USRP/geometric), 1 PARTIALLY VERIFIED (TiN coating requires superlattice variant). Updated mat052.v5_upgrade_path with literature sources + claim assessments.
- v3.9.0: Apply weakest-link verification inheritance — assign verification_status to all 182 components (was 116 unassigned), compute subsystem verification = WEAKEST component, model verification = WEAKEST subsystem. Same principle as lifetime inheritance.
- v3.10.0: Apply weakest-link / aggregation / union inheritance to ALL relevant fields — confidence_score, reality_status, efficiency, pressure, rpm, mass_sum, force_sum, power_sum, failure_modes_union, mitigations_union. Same principle as lifetime/verification but for 17+ fields.
- v3.11.0: Update schema v1.9.0 → v2.0.0 — added 24 new component fields (evolution, degradation, layered_design), 17 new material fields (v5_upgrade_path), 15 new reg_dgp fields (computed_subsystem_inheritance, computed_model_inheritance), 20 new reg_evolution fields, 7 new field_contracts (weakest_link_inheritance, aggregation_sum, union_inheritance, etc.)
- v3.12.1: Cleanup low-count registries — removed 4 empty (reg_mlg/mta/num/ver) + 1 duplicate (errors=reg_err). Schema v2.0.1 → v2.0.2 (subsystems added, reg_vrd documented as in_progress).

### Git commits (последние 10)

```
7320c09 refactor(principles-architecture): prompt=IMMUTABLE history, principles=ALL+dynamic (v3.13.2, principles v2.1)
2ddaff3 refactor(principles): remove duplication — prompt=constant, principles=dynamic (v2.0, archive v3.13.1)
1a08501 feat(principles-evolution): initial principles CAN change via prompt revisions (v3.13.0, principles v1.2)
5d56de6 feat(principles-initial): extract initial principles from prompt v5.0 (v3.12.9)
50d501f feat(prompts): add prompts/ with current/ + first dialog attachment (Phase 7) (v3.12.8)
2e0efb8 feat(principles-full-scan): scan ALL dialog + first message (v3.12.7)
710913c feat(principles): add principles/ with current/ + auto-update (Phase 6) (v3.12.6)
1348f9f perf(dialog-storage): optimize — merge 3 files/iteration → 1 .md + gzip old (v3.12.5)
71209ff fix(hypotheses-ai38): RESTORE user proposal → hypothesis auto-capture (v3.12.4)
5beb31a feat(proposal-tracking-auto): add Phase 5 for dialog/hypotheses/improvements (v3.12.3)
```

## Workflow (schema-first principle)

```
1. Хочешь новое поле/компонент/функцию
2. СНАЧАЛА обнови схему:
   - Добавь поле в schema/current/schema.json.txt
   - Bump версию (2.0.1 → 2.0.2)
   - Документируй в change_rationale + changes_from_v{prev}
3. Обнови archive.schema_version reference
4. Теперь добавляй в архив (archive conforms to schema)
5. git commit → pre-commit hook проверит:
   - schema_primacy (все поля архива в схеме)
   - scripts_catalog_drift (каталог скриптов синхронен)
   - fk_integrity (FK ссылки валидны)
6. Если CRITICAL fails → commit BLOCKED → исправь → re-commit
7. Если WARNINGS only → commit ALLOWED
```

## Команды (auto-transactional)

```bash
# Полная транзакционная проверка (запускается pre-commit автоматически)
python3 scripts/transactional_update.py --hook

# С авто-ременонтом безопасных проблем
python3 scripts/transactional_update.py --auto-fix

# Проверка FK целостности отдельно
python3 scripts/check_fk_integrity.py

# Проверка примата схемы
python3 scripts/enforce_schema_primacy.py

# Проверка drift каталога скриптов
python3 scripts/detect_scripts_drift.py --update  # auto-add new scripts
python3 scripts/detect_scripts_drift.py --cleanup  # remove stale entries

# НЕ использовать (нарушает schema primacy):
# python3 scripts/detect_schema_archive_drift.py --update
# Вместо этого: обнови схему вручную, потом обнови архив
```


## Структура репозитория

```
.
├── schema/                          # Схема = SOURCE OF TRUTH (master)
│   ├── current/schema.json.txt     # Текущая canonical схема (v2.0.2)
│   ├── v1.0.json.txt ... v2.0.2.json.txt  # 14 исторических версий (flat)
│   └── CHANGELOG.md
├── principles/                      # Принципы развития репозитория (auto-updated)
│   ├── current/principles.md        # 12 принципов (canonical, v1.0)
│   ├── INDEX.md                     # Stats + workflow
│   ├── CHANGELOG.md                 # Лог изменений принципов
│   └── v{version}/                 # Historical (when principle modified)
├── prompts/                         # System prompt (user-provided, auto-updated)
│   ├── current/prompt.md            # v5.0, 798 lines (canonical)
│   ├── INDEX.md                     # Stats + workflow
│   ├── CHANGELOG.md                 # Лог изменений prompt
│   └── v{version}/                  # Historical (when prompt revised)
├── archive/                         # Архив = исполнение схемы (conforms to schema)
│   ├── current/archive.json         # Текущая версия (v3.12.1)
│   ├── v1.0-a/ ... v1.55+/archive.json  # 47+ исторических версий
│   └── CHANGELOG.md
├── article/                         # Статья = рендеринг архива
│   ├── current/                     # article.md + article.html + GRACE-*.html
│   └── v1.0-a/ ... v1.55+/
├── dialog/                          # Диалог (merged .md format per iteration)
│   ├── current/latest.md            # Latest conversation (single merged file)
│   ├── {date}/{ts}.md               # Iterations (1 file per iteration)
│   └── CHANGELOG.md
├── hypotheses/                      # AI-38: user proposals → hypotheses
│   ├── INDEX.md                     # Stats + lifecycle
│   ├── pending/ H{N}_*.md           # Auto-captured from dialog
│   ├── accepted/                    # Verified + applied
│   └── rejected/
├── improvements/                    # Improvement tracker
│   ├── INDEX.md + CHANGELOG.md
│   ├── applied/, pending/, rejected/
├── sources/                         # Web-источник истины
│   ├── verified_facts.json
│   └── raw_pages/                   # HTML файлов (сырые страницы)
├── scripts/                         # Python скрипты (catalog: 75 scripts)
│   ├── catalog.json                # Каталог (auto-synced by detect_scripts_drift.py)
│   ├── transactional_update.py     # Master orchestrator (6 phases)
│   ├── enforce_schema_primacy.py   # Schema-first enforcement
│   ├── check_fk_integrity.py       # FK integrity checker
│   ├── detect_scripts_drift.py     # Scripts catalog drift detector
│   ├── update_proposal_tracking.py # dialog/hypotheses/improvements auto-update
│   ├── update_principles.py        # Principles auto-update (Phase 6)
│   ├── update_readme.py            # README auto-update (Phase 4)
│   ├── optimize_dialog_storage.py  # Merge 3-file iterations → 1 .md
│   └── pre-commit-hook             # Pre-commit hook (transactional)
├── .git/hooks/pre-commit           # Установленный pre-commit hook
├── REGISTRY_RELATIONSHIPS.md       # FK связи реестров (Mermaid diagram)
└── README.md                       # Этот файл (auto-updated)
```

**Pattern for updatable elements:**
- `current/` subdir = canonical/latest version (referenced by scripts)
- `v{version}/` subdirs or `v{version}.json.txt` flat files = historical versions
- Schema: `schema/current/schema.json.txt` (latest) + `schema/v{version}.json.txt` (history)
- Principles: `principles/current/principles.md` (latest) + `principles/v{version}/principles.md` (history)
- Archive: `archive/current/archive.json` (latest) + `archive/v{version}/archive.json` (history)
- Dialog: `dialog/current/latest.md` (latest) + `dialog/{date}/{ts}.md` (iterations)

