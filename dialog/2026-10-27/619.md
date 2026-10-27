---
date: 2026-10-27
iteration_number: 619
captured_at: 2026-10-27T03:42:12.758264+00:00
---

# Iteration #619

## User Request

проверь возможно реестры содержат излишние данные

## AI Response

Анализ 21 реестра выявил 6.89 MB избыточных данных (31% от 22.1 MB). Основные проблемы: reg_evolution (5.45 MB → 109 KB slim), _external_data (1.28 MB дубликат reg_dgp), 730 fix-tracking fields в reg_sub_layout, 501+167 duplicated derived_*_kg в models. Применён cleanup v2.5.4: архив 22.14 MB → 15.46 MB, экономия 6.68 MB (30.2%). Commit e66280d запушен.
