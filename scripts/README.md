# Scripts — Skynet Archive Manager

## ОСНОВНОЙ СКРИПТ (запускается первым всегда):

```
python3 scripts/process_message.py --user "запрос" --response "ответ"
python3 scripts/process_message.py --user "..." --response "..." --full
python3 scripts/process_message.py --status
```

`process_message.py` — **главный оркестратор**, единая точка входа для обработки сообщений.
Он вызывает другие скрипты по цепочке:

```
process_message.py (ОРКЕСТРАТОР)
    │
    ├── 1. autosync_helper.py        ← проверка drift (расхождений)
    │
    ├── 2. capture_dialog_iteration.py  ← запись текущей итерации (counter-based NNN.md)
    │
    ├── 3. pipeline.py (при --full)    ← полный pipeline (11 фаз, schema-driven)
    │      │
    │      ├── Phase 0: GitHub sync
    │      ├── Phase 1: Создание гипотезы
    │      ├── Phase 2: Анализ (противоречия, дубли)
    │      ├── Phase 3: Web-поиск
    │      ├── Phase 4: Schema analysis
    │      ├── Phase 5: Load schema at runtime
    │      ├── Phase 6: alg_in (заполнение архива)
    │      ├── Phase 7: Archive snapshot
    │      ├── Phase 8: V-rules (dynamic from schema)
    │      ├── Phase 9: alg_out (генерация статьи)
    │      ├── Phase 10: Dialog + commit + push
    │      └── Phase 11: Отчёт в чате
    │
    └── 4. git add/commit/push       ← синхронизация с GitHub
```

## Активные вспомогательные скрипты (scripts/ root):

- `pipeline.py` — полный pipeline engine (11 фаз) — вызывается process_message.py при --full
- `autosync_helper.py` — проверка drift между файлами и контекстом
- `capture_dialog_iteration.py` — захват итераций диалога (counter-based NNN.md)
- `apply_alice_rtg_formula.py` — Alice v10.1 RTG mass formula
- `fix_passive_subsystems.py` — фикс пассивных подсистем (chassis/armor)
- `add_scaling_type_field.py` — scaling_type классификация
- `fix_scaling_type_v2.py` — фикс для supplement-placements
- `restore_lost_iterations.py` — восстановление потерянных итераций
- `verify_iterations_514_525.py` — проверка реализации итераций
- `convert_dialog_to_counter.py` — конвертация timestamp→counter
- `fix_canon_marking_and_nha10.py` — канон reference_only + NHA-10 фикс

## Legacy скрипты (НЕ ИСПОЛЬЗОВАТЬ):

- `v1/` — Legacy v1 скрипты (4-step pipeline) — см. `v1_legacy/README.md`
- `v2/` — Legacy v2 скрипты (12+1 step pipeline) — см. `v2_legacy/README.md`
- `legacy/` — Исторические скрипты (одноразовые миграции)

## Конфликты имен РЕШЕНЫ:

| Было (конфликт) | Стало | Статус |
|---|---|---|
| v1/message_pipeline.py | DEPRECATED | Legacy v1 (4 шага) |
| v2/pipeline_v2.py | DEPRECATED | Legacy v2 (12+1 шагов) |
| v2/pipeline_v3.py | scripts/pipeline.py | ОСНОВНОЙ pipeline engine |
| scripts/process_message.py (без main_script пометки) | CANONICAL main_script | ГЛАВНЫЙ ОРКЕСТРАТОР |

## Каталог:

See `catalog.json` для полного inventory скриптов с категориями и зависимостями.
