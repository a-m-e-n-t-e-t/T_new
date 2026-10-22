# Repository Folder Relationships & Transactional Update Map

> Comprehensive map of ALL repository folders, their relationships, and transactional update status.
> Auto-generated: 2026-10-22

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  CONCEPTS (NON-TRANSACTIONAL — historical/reference only)      │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ concepts/                                                 │ │
│  │   ├── prompt_v5.0.md (IMMUTABLE initial concept)          │ │
│  │   ├── alice_*.json/md (Alice v10.1 analysis)             │ │
│  │   ├── schema_concepts/ (143 schema files from Yandex)   │ │
│  │   ├── html_concepts/ (44 HTML concept files)             │ │
│  │   └── *.json/md (various analysis docs)                  │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ↓ (initial concept extracted)
┌─────────────────────────────────────────────────────────────────┐
│  TRANSACTIONAL (auto-updated on every commit)                   │
│                                                                  │
│  ┌──────────┐    schema defines    ┌──────────┐                 │
│  │ schema/  │ ──────────────────→ │ archive/ │                 │
│  │ (master) │    archive conforms  │ (executes)│                │
│  └──────────┘                     └────┬─────┘                 │
│       ↑                                 │ renders                │
│       │ schema_primacy                  ↓                        │
│       │ check                           ┌──────────┐            │
│  ┌────┴─────┐                           │ article/ │            │
│  │scripts/  │                           │ (rendered)│           │
│  │(catalog) │                           └──────────┘            │
│  └──────────┘                                                    │
│                                                                  │
│  ┌──────────┐  captures    ┌──────────┐  tracks    ┌──────────┐  │
│  │ dialog/  │ ←───────── │ (user)   │ ────────→ │hypotheses/│  │
│  │(history) │             │ requests │           │ (AI-38)  │  │
│  └──────────┘             └──────────┘           └──────────┘  │
│       │                              ↓            │              │
│       ↓                              ↓            ↓              │
│  ┌──────────┐  auto-update   ┌──────────┐  ┌──────────┐         │
│  │improvements│ ───────────→ │principles/│  │ README.md│        │
│  │(tracker) │               │ (dynamic)│  │ (auto)   │         │
│  └──────────┘               └──────────┘  └──────────┘         │
│                                                                  │
│  ┌──────────┐  verify         ┌──────────┐  verify  ┌──────────┐│
│  │ sources/ │ ←────────────── │ archive/ │ ───────→ │3d_models/││
│  │ (web)    │   FK to sources │          │  match   │ (visual) ││
│  └──────────┘                 └──────────┘          └──────────┘│
│                                                                  │
│  ┌──────────┐                                                    │
│  │registries/│ (flat-file view of archive registries)           │
│  └──────────┘                                                    │
└─────────────────────────────────────────────────────────────────┘
```

## Folder Status Table

| Folder | Transactional? | Phase | Auto-update Script | Description |
|--------|---------------|-------|-------------------|-------------|
| `schema/` | ✅ YES | Phase 1 (check) | `enforce_schema_primacy.py` | Source of truth — archive conforms |
| `archive/` | ✅ YES | Phase 1 (check) | `check_fk_integrity.py` | Execution of schema |
| `scripts/` | ✅ YES | Phase 1 (check) | `detect_scripts_drift.py` | Scripts catalog auto-sync |
| `README.md` | ✅ YES | Phase 4 | `update_readme.py` | Auto-generated from current state |
| `dialog/` | ✅ YES | Phase 5a | `update_proposal_tracking.py` | Latest conversation in current/ |
| `hypotheses/` | ✅ YES | Phase 5c | `update_proposal_tracking.py` | AI-38: user proposals → hypotheses |
| `improvements/` | ✅ YES | Phase 5d | `update_proposal_tracking.py` | Improvement tracker |
| `principles/` | ✅ YES | Phase 6 | `update_principles.py` | Dynamic principles (all 40) |
| `article/` | ⚠ NEEDS | Phase 8 (TODO) | (not yet created) | Should auto-render from archive |
| `sources/` | ⚠ NEEDS | Phase 9 (TODO) | (not yet created) | Should verify source FKs |
| `3d_models/` | ⚠ NEEDS | Phase 10 (TODO) | (not yet created) | Should verify model-component match |
| `registries/` | ⚠ NEEDS | Phase 11 (TODO) | (not yet created) | Should sync with archive registries |
| `concepts/` | ❌ NO | — | — | NON-TRANSACTIONAL (historical/reference only) |

## Folder Relationships (FK chain)

### Schema → Archive (conformance)
- `schema/current/schema.json.txt` defines all fields
- `archive/current/archive.json` must conform to schema (checked by `enforce_schema_primacy.py`)
- Schema changes FIRST → archive follows (Schema Primacy principle)

### Archive → Article (rendering)
- `article/current/article.md` renders archive data into human-readable form
- Should auto-regenerate when archive changes (currently manual)
- `article/current/*.html` = HTML rendering of article

### Archive → 3D Models (visual representation)
- `3d_models/{model}_{layer}.{glb,stl}` = 3D visualization of archive components
- 162 models × 5 layers × 2 formats = 1,784 files
- Should verify model files match archive component list (currently manual)

### Archive → Registries (flat-file view)
- `registries/*.json` = flat-file per-registry view of archive data
- 9 files: models.json, materials.json, technologies.json, etc.
- Should sync with archive registries (currently manual)

### Archive → Sources (FK verification)
- `archive/current/archive.json` → reg_ext → sources (FK)
- `sources/verified_facts.json` = 25 verified facts with source_url
- `sources/raw_pages/` = 43 HTML files (raw web pages)
- Should verify source FKs resolve (partially done by check_fk_integrity.py)

### Dialog → Hypotheses (AI-38 principle)
- `dialog/{date}/{ts}.md` = user request + AI response
- `update_proposal_tracking.py` auto-captures → `hypotheses/pending/H{N}_*.md`
- Lifecycle: pending → testing → accepted/rejected

### Hypotheses → Improvements (accepted proposals)
- Accepted hypotheses that propose improvements → `improvements/applied/`
- `improvements/INDEX.md` + `CHANGELOG.md` auto-updated

### Principles → All (governing rules)
- `principles/current/principles.md` = 40 principles (28 initial + 12 derived)
- All scripts follow principles (schema primacy, weakest-link, AI-38, etc.)
- `concepts/prompt_v5.0.md` = immutable initial concept (source of initial principles)

### Scripts → All (automation)
- `scripts/transactional_update.py` = master orchestrator (6 phases)
- `scripts/pre-commit-hook` = blocks commit on critical failures
- `scripts/catalog.json` = auto-synced script catalog

## Transactional Update Pipeline (6 phases + 5 TODO)

```
Phase 1: Pre-checks (CRITICAL — blocks commit if fails)
  ├── schema_primacy (enforce_schema_primacy.py)
  ├── scripts_catalog_drift (detect_scripts_drift.py)
  └── fk_integrity (check_fk_integrity.py)

Phase 2: Auto-fix (safe repairs, if --auto-fix)
  ├── used_in_models aliases + Russian↔English translation
  ├── reg_tre ref_types correction
  └── model_relations refs correction

Phase 3: Post-fix verification (re-run Phase 1 checks)

Phase 4: Auto-update README.md
  └── update_readme.py (badges, stats, recent changes, registry table)

Phase 5: Auto-update proposal tracking
  ├── 5a: dialog/current/latest.md
  ├── 5b: hypotheses/ auto-capture from dialog (AI-38)
  ├── 5c: hypotheses/INDEX.md
  └── 5d: improvements/INDEX.md + CHANGELOG.md

Phase 6: Auto-update principles
  ├── 6a: detect prompt file changes (concepts/prompt_v5.0.md)
  ├── 6b: detect principle modification in dialog
  ├── 6c: scan ALL dialog for principle keywords
  └── 6d: update INDEX.md + CHANGELOG.md

Phase 7: REMOVED (prompts moved to concepts/, non-transactional)

Phase 8: TODO — Auto-render article/ from archive
Phase 9: TODO — Verify sources/ FKs
Phase 10: TODO — Verify 3d_models/ match archive components
Phase 11: TODO — Sync registries/ with archive registries
```

## concepts/ — NON-TRANSACTIONAL (historical/reference)

`concepts/` is the ONLY folder that is NOT transactionally auto-updated.

Contents:
- `prompt_v5.0.md` — IMMUTABLE initial concept (system prompt v5.0, 798 lines)
- `prompt_INDEX.md` — prompt stats + workflow
- `prompt_CHANGELOG.md` — prompt modification log
- `alice_*.json/md` — Alice v10.1 analysis files (reference)
- `schema_concepts/` — 143 schema files from Yandex (reference)
- `html_concepts/` — 44 HTML concept files (reference)
- Various analysis docs (comparative_analysis_T-800.md, etc.)

Rule: `concepts/` is read-only reference. No scripts auto-update it.
If user provides new prompt version → `concepts/prompt_v{new}.md` (manual).
If user provides new concept files → manual placement.
