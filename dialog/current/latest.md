---
date: 2026-10-22
iteration_number: 480
captured_at: 2026-10-22T17:09:35.278410+00:00
---

# Iteration #480

## User Request

А что есть в других эволюциях

## AI Response

В архиве 5 типов эволюций (5 registries с evolution-related fields): (1) reg_evolution (167 records, per-model timeline) — version_history 27 versions (v1 РИТЭГ→v25 Финал), 9 technology_replacements (Pu-238 RTG→ASRG Stirling etc.), 12 cross_model_improvements, 5 thermal_stealth_improvements, 6 optical_upgrades, 22 assembly_bottlenecks, has_full_evolution (26 True/141 False), predecessor/successor; (2) reg_evolution_chains (1 record, NEW — component supersession) — stirling_engine chain с 4 phases (v1_baseline historical → v2_ASRG_hybrid superseded+deleted → v3_upgraded_ASRG current → v5_future planned), 1 transition (v2_to_v3 с 17 field-level changes); (3) reg_sub_layout.evolution (167 records, per-model sub-layout) — дублирует reg_evolution version_history + audit_trail + restructuring history (_restructured, _restructure_date, _restructure_from_version, _restructure_to_version — T-800: v1.25→v2.0.0 на 2026-10-21); (4) reg_typ (68 records, type hierarchy) — parent_type, subfunction, status (production/experimental), superseded_by (поле есть, 0 records используют — reserved), component_count + component_ids (links to reg_components); (5) reg_ali (16 records, aliases/orphans) — alias_type (english_alias, variant, character_instance, weapon_system, canonical_standalone, generic_term), canonical_model_id mapping (HK-Aerial→HK-Воздушный, T-900_Heavy→T-900, Cameron→TOK715, Cromartie→T-888), 10/16 с canonical assigned, 6/16 orphans (weapon systems). TOTALS: 5 registries, 519 total records (167+1+167+68+16). RELATIONSHIPS: reg_evolution ↔ reg_sub_layout (both 167 records, version_history duplicates); reg_evolution.v3_stirling_upgrade.component_id ↔ reg_evolution_chains.phases[2].component_id (все 167 моделей ссылаются на comp182); reg_typ.component_ids → reg_components; reg_ali.canonical_model_id → models. Отчёт: concepts/all_evolutions_in_archive_overview.json. Коммит 198e654 запушен.
