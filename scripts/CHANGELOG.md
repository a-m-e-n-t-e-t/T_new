# Scripts CHANGELOG

История версий Python скриптов.

## 2026-10-20 — Initial commit

### v2 (current)
- pipeline_v2.py — основной pipeline (12+1 шагов v5.0)
- recovery_pipeline_v2.py — ретроактивная обработка
- sync_full.py — emergency sync
- generate_grace_archive_v2.py — GRACE-спектр v2
- grace_x_alice_style.py — GRACE-X в стиле Alice (87 specs)
- schema_v1.7.0_alice_standards.py — Schema v1.7.0 (Alice standards)
- schema_v1.7.1_russian_requirement.py — Schema v1.7.1 (Russian language)
- phase_4_5_cost_physics_verification.py — Phase 4-5
- phase_6_9_expand_specs.py — Phase 6-9
- phase_10_11_continue_dedup.py — Phase 10-11 (dedup)
- phase_12_uniqify_content.py — Phase 12 (uniqify)
- phase_13_translate_to_russian.py — Phase 13 (Russian translation)
- phase_13b_restore_keys.py — Phase 13b (restore field keys)
- update_readme_full.py — full README update
- motoko_concept_fix.py — Motoko concept fix
- gits_move_to_concepts.py — GitS to concepts

### v1 (legacy)
- build_repo_structure.py — initial repo structure
- generate_grace_spectrum.py — initial GRACE spectrum
- message_pipeline.py — legacy pipeline (4 шага)

## Принципы

- Каждый скрипт самостоятельный (минимум внешних зависимостей)
- Все скрипты должны быть executable (chmod +x)
- Все скрипты должны иметь docstring с описанием
- Все скрипты должны логировать в stdout + файл лога
- Скрипты НЕ должны модифицировать промт v5.0 (внешний файл)
- Скрипты должны сохранять schema compliance (field keys English, values Russian)

## Соглашения об именовании

- pipeline_v2.py — основные pipeline (номер версии)
- phase_N_*.py — фазы миграции (по порядку)
- schema_v{X.Y}_*.py — обновления схемы (по версии)
- generate_*.py — генераторы контента
- update_*.py — обновления существующих файлов
- *_fix.py — исправления конкретных проблем
- recovery_*.py — восстановление
- sync_*.py — синхронизация

Generated: 2026-10-20 (2026-10-20T06:03:52.990123+00:00)
