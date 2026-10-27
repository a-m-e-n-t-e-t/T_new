---
date: 2026-10-27
iteration_number: 624
captured_at: 2026-10-27T04:46:14.838955+00:00
---

# Iteration #624

## User Request

под оригинальными технологиями имелось ввиду реально используемые

## AI Response

Исправлено v2.5.9: original_material_ids теперь содержит только РЕАЛЬНО используемые материалы (прямо упомянутые в default_material_str), improved_material_ids — улучшенные альтернативы (НЕ в default_material_str). Пример comp061: BEFORE original=[mat002, mat029, mat053] (mat002 был лишний), AFTER original=[mat029, mat053] (только Ti-6Al-4V+3%Ta и Kevlar из str). 105 компонентов обновлены. Commit 7981388 запушен.
