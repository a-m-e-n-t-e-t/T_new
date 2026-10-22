---
date: 2026-10-22
iteration_number: 488
captured_at: 2026-10-22T18:11:39.440291+00:00
---

# Iteration #488

## User Request

Почему большинство моделей не имеют компонентов

## AI Response

Ключевое открытие: модели ИМЕЮТ компоненты, но в другом месте! Архитектура: (1) reg_components (181 records) = shared library of canonical templates, НО только 14 parent моделей имеют first_seen_in (T-800=85, GRACE-X=20, various non-humanoid=19, GRACE-S=19, GRACE-H=15, GRACE-L=10, T-1=3, T-X=3, T-900 family=2, HK-Tank=1, HK-Воздушный=1, M-95=1, T-800 Alice v3=1, T-800 with minigun=1); (2) reg_sub_layout (167/167 records) = per-model subsystem layout — ВСЕ 167 моделей имеют его! Каждая модель имеет 10 subsystems (chassis, armor, weapons, etc.), каждый subsystem имеет components[] embedded array с name+mass (без comp_id). Components встроены как embedded refs, не уникальные IDs в library. (3) reg_evolution (167/167) = per-model timeline, каждая модель имеет 27-version history. ПОЧЕМУ КАЖЕТСЯ что нет компонентов: reg_components.first_seen_in только 14 baseline моделей; 13 variant моделей inherit from baseline (T-800: 6 variants — T-808, T-810, T-820, T-831, T-835, T-870, T-882; T-900: 5 variants — T-910, T-920, T-930, T-940, T-950; T-700: 1 — T-710; T-850: 1 — T-853); 154 standalone models имеют embedded components в sub_layout но не в reg_components library. Пример T-810 (variant of T-800): reg_sub_layout[T-810].subsystem_layout[0] (chassis): subsystem=chassis, verified=True, components count=11 (spine, spinal_rod, ribcage, ... embedded names без comp_id) — та же структура что у T-800 baseline. РЕКОМЕНДАЦИИ: (1) Option 1: добавить inherited_from field к variant моделям (T-808.inherited_from=T-800); (2) Option 2: register components для standalone моделей в reg_components library с first_seen_in=model_id; (3) Option 3: verify модели через sub_layout.components[] (если any verified — model inherits); (4) Option 4: mark some models with insufficient canon data as 'unverifiable'. Отчёт: concepts/why_models_have_no_components_analysis.json. Коммит ae79687 запушен.
