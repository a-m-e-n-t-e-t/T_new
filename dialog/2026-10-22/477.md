---
date: 2026-10-22
iteration_number: 477
captured_at: 2026-10-22T16:39:56.978267+00:00
---

# Iteration #477

## User Request

Но также эволюция должна применятся к компоненту 182 или нет

## AI Response

Применено к comp182! Проблема: comp047 (v2 baseline, SUPERSEDED) имел v5_upgrade_available, comp182 (v3 upgraded, CURRENT) имел ПУСТОЙ v5_upgrade_available ({}). НО v5.applies_after='v3 (MarM-247 hot head upgrade) + v4' — значит v5 применяется ПОСЛЕ v3 (=comp182), значит v5_upgrade_available логически должен быть в comp182 (current), не в comp047 (superseded). Исправление: (1) Скопирован v5_upgrade_available из comp047 в comp182 с полями applies_to_current_version=true, applies_to_component=comp182, applies_to_evolution_phase=v3_upgraded, active_upgrade_path=true, moved_from=comp047; (2) В comp047 v5 помечен как historical_reference: applies_to_current_version=false, added historical_reference_note ('v5 was originally in comp047 but moved to comp182 because v5 applies AFTER v3=comp182, retained here as historical reference only'), moved_to=comp182; (3) reg_evolution_chains[stirling_engine].phases[v5_future] обновлён: applies_to_component=comp182, applies_to_evolution_phase=v3_upgraded, v5_upgrade_path_now_in=comp182.evolution.layered_design.v5_upgrade_available, historical_reference_in=comp047. Verification: comp047 v5 — applies_to_current_version=False, historical_reference_note present, moved_to=comp182; comp182 v5 — present=True, applies_to_current_version=True, applies_to_component=comp182, active_upgrade_path=True, cumulative_multiplier=×5.745. ЛОГИКА: v5 = UPGRADE LAYER applied AFTER v3 (comp182) + v4 (endoskeleton flexures), поэтому v5_upgrade_available должен быть в comp182 (current), а в comp047 сохранён как historical reference. Backup: archive.pre_v5_move_to_comp182.bak.json. Archive version: v2.9.9-v5-moved-to-comp182. Коммит 1e204ae запушен.
