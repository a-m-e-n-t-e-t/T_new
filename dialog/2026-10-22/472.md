---
date: 2026-10-22
iteration_number: 472
captured_at: 2026-10-22T16:06:37.953089+00:00
---

# Iteration #472

## User Request

/evolution_chains/stirling_engine возможно нужно хранить в архиве

## AI Response

Перенёс evolution_chains из concepts/ в archive как новый registry reg_evolution_chains. Причина: evolution chains ссылаются на component_id в reg_components, логично хранить рядом с другими transactional registries (reg_rti, reg_sub_layout, etc.), а не в concepts/ (non-transactional reference). Изменения: (1) Добавлен reg_evolution_chains в archive.registries (registry_name='evolution_chains', schema_field='evolution_chains', prefix='evo_chain_', count=1, records=[stirling_engine chain с 4 phases: v1_baseline, v2_ASRG_hybrid (comp047 superseded), v3_upgraded_ASRG (comp182 current), v5_future planned]); (2) Перенесён stirling_engine.json из concepts/evolution_chains/ в archive.registries.reg_evolution_chains.records[0] с id='evo_chain_stirling_engine'; (3) Добавлены FK references: comp047.fk_references.evolution_chain_id='evo_chain_stirling_engine', evolution_phase='v2_baseline'; comp182.fk_references.evolution_chain_id='evo_chain_stirling_engine', evolution_phase='v3_upgraded'; (4) Удалён concepts/evolution_chains/stirling_engine.json, заменён на README.md с указанием нового расположения; (5) Total registries: 21→22. Verification: reg_evolution_chains present=True, 1 record, 4 phases; comp047 FK verified; comp182 FK verified. Backup: archive.pre_evolution_chains_registry.bak.json. Archive version: v2.9.7-evolution-chains-registry. Коммит aca2a60 запушен.
