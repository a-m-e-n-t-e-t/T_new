# Evolution Chains (moved to archive)

**MOVED**: Evolution chains are now stored in `archive/current/archive.json` as a new registry `reg_evolution_chains`.

## Why moved?
Evolution chains contain references to `component_id` in `reg_components`, so they belong with other transactional registries (reg_rti, reg_sub_layout, etc.) in the archive, not in concepts/ which is non-transactional reference data.

## Where to find them now?
- **Location**: `archive/current/archive.json` → `registries.reg_evolution_chains`
- **Records**: list of evolution chains
- **Schema**: same pattern as other registries (registry_name, schema_field, prefix, count, records)

## Initial chain (migrated 2026-10-22)
- `evo_chain_stirling_engine` — fpse_stirling evolution (v1 → v2 comp047 → v3 comp182 → v5 future)

## FK references in reg_components
- `comp047.fk_references.evolution_chain_id = "evo_chain_stirling_engine"`
- `comp047.fk_references.evolution_phase = "v2_baseline"`
- `comp182.fk_references.evolution_chain_id = "evo_chain_stirling_engine"`
- `comp182.fk_references.evolution_phase = "v3_upgraded"`

## Adding new evolution chains
1. Append to `archive.registries.reg_evolution_chains.records[]`
2. Add FK fields `evolution_chain_id` and `evolution_phase` to relevant components in `reg_components`
3. Mark `is_current_version=true` for current phase, `false` for superseded
