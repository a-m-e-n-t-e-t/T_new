---
date: 2026-10-22
iteration_number: 481
captured_at: 2026-10-22T17:18:07.121704+00:00
---

# Iteration #481

## User Request

Возможно для этих эволюций тоже необходимо создать записи того же формата как и для эволюции стирлингов

## AI Response

Применено! Формат transitions[] (как в reg_evolution_chains для stirling) применён ко всем 5 эволюционным registries. (1) reg_evolution (per-model timeline): 164 models processed, 791 transitions созданы (каждая пара version_history → 1 transition). Каждый transition: transition_id, transition_name, applied_date, from_version, from_name, to_version, to_name, description, source, reconstruction_possible. T-808 v1_to_v2 (РИТЭГ→ASRG) augmented с 1 detailed change из technology_replacements. Sample T-800: v1_to_v2 РИТЭГ→ASRG, v2_to_v3 ASRG→Кастум, v3_to_v4 и т.д. (2) reg_sub_layout (per-model sub-layout): 167 records с restructuring transitions, 958 total transitions (restructuring + version_history). Каждый имеет _restructured+_restructure_from_version+_restructure_to_version → transition с transition_type='restructuring'. (3) reg_typ (68 records): marked with transitions_format_supported=true, transitions=[] empty (reserved for future). (4) reg_ali (16 records): 7 records с alias resolution transitions (from_entity_id orphan → to_entity_id canonical), 9 unresolved orphans. Каждый alias transition имеет transition_id, transition_type='alias_resolution'. (5) reg_evolution_chains (1 record, existing stirling_engine) — уже в transitions format. TOTAL transitions в архиве: reg_evolution 791 + reg_sub_layout 958 + reg_typ 0 + reg_ali 7 + reg_evolution_chains 1 = ~1757 transitions. Format consistency: все transitions имеют одинаковую структуру (transition_id, transition_name, applied_date, from_X/to_X, description, source, reconstruction_possible, optional changes[]). Backup: archive.pre_transitions_format.bak.json. Archive version: v2.9.12-transitions-format-applied. Коммит 80e94f5 запушен.
