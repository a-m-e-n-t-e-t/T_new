# Scripts — Skynet Archive Manager

## ОСНОВНОЙ СКРИПТ (запускается всегда):

```
python3 scripts/pipeline.py --user "запрос" --response "ответ"
```

`pipeline.py` — **главный оркестратор**, единая точка входа. По умолчанию запускает ПОЛНЫЙ режим.

## Архитектура (v3.1)

```
pipeline.py (ОРКЕСТРАТОР)
    │
    ├── 1. autosync_helper.py --status       ← drift check
    │
    ├── 2. capture_dialog_iteration.py      ← записать итерацию (NNN.md)
    │
    ├── 3. git add/commit/push              ← синхронизировать capture с GitHub
    │
    ├── 4. pipeline_engine.py "<user>"     ← полный pipeline (ПО УМОЛЧАНИЮ ON)
    │       │
    │       ├── Phase 0:  GitHub sync
    │       ├── Phase 1:  Hypothesis creation (AI-38)
    │       ├── Phase 2:  Hypothesis analysis (AI-40..42)
    │       ├── Phase 3:  Web-search
    │       ├── Phase 4:  Schema analysis → v{N+1} FIRST
    │       ├── Phase 5:  Load schema at runtime
    │       ├── Phase 6:  alg_in (archive fill)
    │       ├── Phase 7:  Archive snapshot
    │       ├── Phase 8:  V-rules (dynamic from schema)
    │       ├── Phase 9:  alg_out (article generation)
    │       ├── Phase 10: Dialog update + commit + push
    │       └── Phase 11: Chat report
    │
    └── 5. worklog.md update
```

## Режимы запуска

| Режим | Команда | Что делает |
|-------|---------|------------|
| **Full (по умолчанию)** | `pipeline.py --user "..." --response "..."` | Все фазы + pipeline_engine |
| **Lite** | `pipeline.py --user "..." --response "..." --lite` | Только capture + git (без engine) |
| **Pre-check** | `pipeline.py --pre` | Drift check only |
| **Status** | `pipeline.py --status` | Показать статус |

## Скрипты (v3.1)

### Главные
- `pipeline.py` — **ОРКЕСТРАТОР** (бывший process_message.py) — единая точка входа
- `pipeline_engine.py` — **ENGINE** (бывший pipeline_v3.py) — полный 11-фазный pipeline
- `autosync_helper.py` — drift checker
- `capture_dialog_iteration.py` — диалог capturer (counter-based NNN.md)

### Вспомогательные
- `apply_alice_rtg_formula.py` — Alice v10.1 RTG mass formula
- `fix_passive_subsystems.py` — фикс пассивных подсистем
- `add_scaling_type_field.py` — scaling_type классификация
- `fix_scaling_type_v2.py` — фикс для supplement-placements
- `restore_lost_iterations.py` — восстановление итераций
- `verify_iterations_514_525.py` — проверка реализации
- `convert_dialog_to_counter.py` — конвертация timestamp→counter
- `fix_canon_marking_and_nha10.py` — канон reference_only + NHA-10

### Legacy (НЕ ИСПОЛЬЗОВАТЬ)
- `v1/message_pipeline.py` — v1 (4 шага, deprecated)
- `v2/pipeline_v2.py` — v2 (12+1 шагов, deprecated)
- `v2/pipeline_v3.py` — УДАЛЁН (слит с pipeline_engine.py)
- `legacy/` — historical one-time migrations

## Конфликты имен РЕШЕНЫ (v3.1)

| Было | Стало | Причина |
|------|------|---------|
| `process_message.py` | `pipeline.py` | Сделать основным (orchestrator) |
| `pipeline.py` (бывший pipeline_v3.py) | `pipeline_engine.py` | Избежать конфликта имён с новым pipeline.py |
| `v2/pipeline_v3.py` | УДАЛЁН | Дубликат pipeline_engine.py |
| `--full` flag (опциональный) | По умолчанию ON | Полный режим — стандарт |

## Catalog

See `catalog.json` для полного inventory (main_script=pipeline.py, pipeline_engine=pipeline_engine.py).
See `concepts/algorithm_v3.md` для полного алгоритма.
