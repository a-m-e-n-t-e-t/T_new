# Python Scripts — Skynet Archive Manager v5.0

Все Python скрипты для управления архивом Скайнет. По версии на GitHub (по запросу пользователя).

## Структура

```
scripts/
├── v1/                    # Версия 1 (legacy)
│   ├── build_repo_structure.py
│   ├── generate_grace_spectrum.py
│   └── message_pipeline.py (legacy pipeline)
├── v2/                    # Версия 2 (текущая)
│   ├── pipeline_v2.py (основной pipeline, 12+1 шагов v5.0)
│   ├── recovery_pipeline_v2.py
│   ├── sync_full.py
│   ├── generate_grace_archive_v2.py
│   ├── grace_x_alice_style.py
│   ├── schema_v1.7.0_alice_standards.py
│   ├── schema_v1.7.1_russian_requirement.py
│   ├── phase_4_5_cost_physics_verification.py
│   ├── phase_6_9_expand_specs.py
│   ├── phase_10_11_continue_dedup.py
│   ├── phase_12_uniqify_content.py
│   ├── phase_13_translate_to_russian.py
│   ├── phase_13b_restore_keys.py
│   ├── update_readme_full.py
│   ├── motoko_concept_fix.py
│   └── gits_move_to_concepts.py
├── README.md (этот файл)
└── CHANGELOG.md
```

## Категории скриптов

### Main Pipeline (Основной цикл обработки)
- **pipeline_v2.py** (v2, 1500+ строк) — основной pipeline (12+1 шагов v5.0)
- **message_pipeline.py** (v1, 510 строк, legacy) — старая версия pipeline

### Recovery (Восстановление и синхронизация)
- **recovery_pipeline_v2.py** — ретроактивная обработка прошлых запросов
- **sync_full.py** — emergency sync tool для исправления desync

### Initial Setup (Первоначальная настройка)
- **build_repo_structure.py** — генератор структуры репозитория

### GRACE-spectrum (Генерация GRACE-досье)
- **generate_grace_spectrum.py** (v1, legacy) — первоначальный генератор
- **generate_grace_archive_v2.py** (v2) — исправленный канон
- **grace_x_alice_style.py** — переработка GRACE-X в стиле Alice

### Schema Upgrade (Обновление схемы)
- **schema_v1.7.0_alice_standards.py** — Schema v1.7.0 с стандартами Alice
- **schema_v1.7.1_russian_requirement.py** — Schema v1.7.1 (русский язык)

### Migration (Миграция данных)
- **phase_4_5_cost_physics_verification.py** — Phase 4-5: cost + physics + V-rules
- **phase_6_9_expand_specs.py** — Phase 6-9: расширение specs до ≥50
- **phase_10_11_continue_dedup.py** — Phase 10-11: dedup check
- **phase_12_uniqify_content.py** — Phase 12: уникализация содержимого
- **phase_13_translate_to_russian.py** — Phase 13: перевод на русский
- **phase_13b_restore_keys.py** — Phase 13b: восстановление field keys

### Canon Fix (Исправление канона)
- **motoko_concept_fix.py** — Motoko помечена как концепция
- **gits_move_to_concepts.py** — GitS полностью перемещён в концепции

### Docs (Документация)
- **update_readme_full.py** — полное обновление README

## Использование

### Основной pipeline (для каждого запроса пользователя)
```bash
python3 scripts/v2/pipeline_v2.py "<user request>"
```

### Полное обновление README
```bash
python3 scripts/v2/update_readme_full.py
```

### Emergency sync (для desync fixes)
```bash
python3 scripts/v2/sync_full.py
```

### Migration (для апгрейда архива)
```bash
python3 scripts/v2/phase_4_5_cost_physics_verification.py
python3 scripts/v2/phase_6_9_expand_specs.py
python3 scripts/v2/phase_10_11_continue_dedup.py
python3 scripts/v2/phase_12_uniqify_content.py
python3 scripts/v2/phase_13_translate_to_russian.py
python3 scripts/v2/phase_13b_restore_keys.py
```

### Schema upgrade
```bash
python3 scripts/v2/schema_v1.7.0_alice_standards.py
python3 scripts/v2/schema_v1.7.1_russian_requirement.py
```

## Зависимости

- Python 3.9+
- Библиотеки: `os`, `json`, `subprocess`, `urllib`, `re`, `hashlib`, `zipfile`, `io`, `shutil`, `datetime`, `collections`
- Доступ к GitHub API (token в /tmp/github_token, mode 600)
- Доступ к Яндекс.Диску Public API (для скачивания Token.docx)

## Текущая версия скриптов

- **Pipeline v2**: основной (12+1 шагов v5.0-compliant)
- **Schema**: v1.7.1 (Russian language requirement)
- **Phases 1-13**: завершены

Generated: 2026-10-20 (2026-10-20T06:03:52.990123+00:00)
