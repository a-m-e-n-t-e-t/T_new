# Skynet Archive — Статья vv2.12 (synchronized)

**Дата генерации:** 2026-10-26 (synchronized with archive)
**Версия архива:** vv2.12
**Schema:** 2.0.2 (with implementation_references to algorithm_v3.md)
**Pipeline:** v3.1 (pipeline.py orchestrator + pipeline_engine.py engine)

## Текущее состояние

### Метрики
- Schema: v2.0.2
- Archive: vv2.12
- Registries: 21
- Models: 167
- Components: 336 (с scaling_type: 255/255)
- Materials: 137
- Technologies: 205
- Subsystem layouts: 6450

### scaling_type классификация компонентов
- QUANTITATIVE: 187
- QUALITATIVE: 50
- UNUSED: 18

### Alice v10.1 RTG mass formula
- Applied to: 42 comp183 placements (power-requirement-driven)
- Formula: rtg_mass = consumed_W / (0.56 × 0.37) × 6
- Source: iteration 513 (2026-10-23) — Alice v10.1 approach

### Канон-методология (v3.1)
- Layouts с _total_mass_canon_reference_only: 167/167
- Layouts с derived_mass_kg: 167/167
- Принцип: канон (films/wiki) = reference only, derived = engineering truth

### Implementation references (in schema)
- concepts/algorithm_v3.md — architecture documentation
- scripts/pipeline.py — MAIN orchestrator (бывший process_message.py)
- scripts/pipeline_engine.py — ENGINE (бывший pipeline_v3.py)
- scripts/capture_dialog_iteration.py — dialog iteration capture
- scripts/autosync_helper.py — drift checker

### Algorithm v3.1 — это часть схемы?
- **schema.algorithms** = спецификация алгоритма (alg_in steps 1-7, alg_out steps, SAO)
  - Описывает ЧТО делать (заполнение архива по схеме)
  - 3 секции: alg_in, alg_out, SAO
- **concepts/algorithm_v3.md** = документация реализации (pipeline.py + pipeline_engine.py)
  - Описывает КАК скрипты это делают (11 фаз pipeline_engine)
  - Включает: Phase 0-11, counter-based формат, overlap analysis
- **Связь:** schema.implementation_references связывает эти два уровня
  - schema.algorithms = SPEC (что)
  - algorithm_v3.md = IMPL (как)
  - pipeline_engine.py = CODE (выполнение)

## Скрипты (v3.1)

### Главные (4)
- `pipeline.py` — ОРКЕСТРАТОР (бывший process_message.py)
- `pipeline_engine.py` — ENGINE (бывший pipeline_v3.py, 11 фаз)
- `autosync_helper.py` — drift checker
- `capture_dialog_iteration.py` — dialog capturer (counter-based NNN.md)

### Активные утилиты (23)
- `apply_alice_rtg_formula.py` — Alice v10.1 RTG formula
- `fix_passive_subsystems.py` — passive subsystems power=0
- `add_scaling_type_field.py` — scaling_type classification
- `fix_scaling_type_v2.py` — supplement-placements fix
- `restore_lost_iterations.py` — restore lost dialog iterations
- `verify_iterations_514_525.py` — verify iterations implementation
- `convert_dialog_to_counter.py` — timestamp→counter conversion
- `fix_canon_marking_and_nha10.py` — canon reference_only + NHA-10 typo
- `recalculate_params_v3.py` — параметры models (REPLACE+SUPPLEMENT)
- `render_article.py` — alg_out Phase 9
- ... (и другие)

### Активные чекеры (19)
- `check_fk_integrity.py`, `audit_scripts_optimization.py`, `detect_scripts_drift.py`, etc.

### META (1)
- `should_i_create_new_script.py` — engineering meta (не вызывается автоматически)

### Deprecated (45)
- v1/ (3), v2/ (19), legacy/ (23) — НЕ использовать

## История версий

- **v1** (2026-10-19): message_pipeline.py — legacy 4-шаговый pipeline
- **v2** (2026-10-20): pipeline_v2.py — 12+1 шагов
- **v3.0** (2026-10-22): pipeline_v3.py + process_message.py orchestrator
- **v3.1** (2026-10-24): переименование — pipeline.py (orchestrator) + pipeline_engine.py (engine),
  full mode по умолчанию, counter-based во всех фазах, implementation_references в schema


## Синхронизация (2026-10-26)

- Schema: 2.0.2 (21 registries defined)
- Archive: v2.12 (21 registries)
- Article: synchronized with archive
- Scripts: 102 Python scripts in /scripts/

### Актуальные метрики
- Registries: 21
- Models: 167
- Components: 336
- Materials: 137
- Technologies: 205
- Subsystem types: 13
- Subsystem instances: 1550
- reg_sub_layout variants: 6450
