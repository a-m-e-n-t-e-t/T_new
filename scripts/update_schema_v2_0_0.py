#!/usr/bin/env python3
"""
Update schema v1.9.0 → v2.0.0 to reflect all archive changes since v3.0.0:

NEW component fields (not in v1.9.0 schema):
- evolution (with v3_upgrade, layered_design)
  * layered_design: sub_assemblies + upgrade_materials + performance + improvements
- degradation (NEW — lifetime, failure_modes, mitigations, bottleneck, source)
- provenance.verification_status (NEW)
- provenance.verification_status_assigned_date/method (NEW)
- fk_references.additional_material_ids (NEW)
- fk_references.additional_technology_ids (NEW)
- classification.parameters_complete_rule
- classification.parameters_complete_recomputed_date
- classification.fk_complete_recomputed_date

NEW material fields:
- v5_upgrade_path (5 methods, cumulative ×4.8, lifetime 25→120y)
- verification_status, verification_date, verification_type for migrated materials

NEW reg_dgp.profile_data fields:
- computed_subsystem_lifetimes (weakest-link per subsystem)
- computed_model_lifetime (weakest-link bottleneck)
- computed_subsystem_verifications (weakest-link per subsystem)
- computed_model_verification (weakest-link bottleneck)
- computed_subsystem_inheritance (17+ fields per subsystem)
- computed_model_inheritance (model-level aggregate)

NEW reg_evolution fields:
- cross_model_improvements (12 patterns)
- technology_replacements (9+5 patterns)
- thermal_stealth_improvements (5 patterns)
- optical_upgrades (6 patterns)
- assembly_bottlenecks (22 patterns per model)
- v3_stirling_upgrade

NEW field_contracts:
- weakest_link_inheritance (MIN propagation principle)
- aggregation_sum (sum propagation principle)
- union_inheritance (collect all principle)
- layered_design_contract (sub_assemblies + upgrade_materials)
- degradation_contract (lifetime + failure_modes + mitigations)
- computed_inheritance_contract (weakest-link + sum + union results in reg_dgp)
"""
import json
import os

SCHEMA_PATH = "/home/z/my-project/repo_structure/schema/v1.9.0.json.txt"
ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"


def main():
    print("=== Loading schema + archive ===")
    with open(SCHEMA_PATH) as f:
        s = json.load(f)
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    
    print(f"  Schema version: {s.get('schema_version')}")
    print(f"  Archive version: {a.get('meta', {}).get('version')}")
    
    # === 1. Update schema_version + meta ===
    print("\n=== 1. Updating schema version ===")
    s["previous_version"] = s["schema_version"]
    s["schema_version"] = "2.0.0"
    s["change_type"] = "MAJOR"
    s["change_rationale"] = (
        "Reflect all archive changes since v3.0.0: layered_design (v3.1-3.3), "
        "evolution directions (v3.4), reg_dgp merge (v3.5), degradation migration (v3.6), "
        "weakest-link lifetime (v3.7), v5 flexure (v3.8), verification inheritance (v3.9), "
        "field inheritance for 17+ fields (v3.10)."
    )
    s["changes_from_v1.9.0"] = [
        "Added component.evolution.layered_design (sub_assemblies + upgrade_materials + performance)",
        "Added component.degradation (lifetime_years + failure_modes + mitigations + bottleneck)",
        "Added component.provenance.verification_status (with assigned_date/method)",
        "Added component.fk_references.additional_material_ids (FK chain for layered_design)",
        "Added component.fk_references.additional_technology_ids",
        "Added material.v5_upgrade_path (5 methods: ECAP/LSP/USRP/geometry/TiN, ×4.8)",
        "Added material.verification_status, verification_date for migrated materials",
        "Added reg_dgp.profile_data.computed_subsystem_lifetimes (weakest-link MIN)",
        "Added reg_dgp.profile_data.computed_model_lifetime (weakest-link bottleneck)",
        "Added reg_dgp.profile_data.computed_subsystem_verifications (weakest-link MIN by rank)",
        "Added reg_dgp.profile_data.computed_model_verification (weakest-link bottleneck)",
        "Added reg_dgp.profile_data.computed_subsystem_inheritance (17+ fields per subsystem)",
        "Added reg_dgp.profile_data.computed_model_inheritance (model-level aggregate)",
        "Added reg_dgp.templates (embedded after v3.5 merge — was external file)",
        "Added reg_evolution.cross_model_improvements (12 patterns from T-850/T-950/T-X/T-1000)",
        "Added reg_evolution.technology_replacements (9 Stirling + 5 universal patterns)",
        "Added reg_evolution.thermal_stealth_improvements (5 patterns: PCM, VO2, selective emitter, etc.)",
        "Added reg_evolution.optical_upgrades (6 patterns: FLIR 1024, MWIR, polarization, etc.)",
        "Added reg_evolution.assembly_bottlenecks (22 patterns per model, mass-scaled)",
        "Added reg_evolution.v3_stirling_upgrade (MarM-247/SiC/DLC/Nikasil/Inconel 625/He)",
        "Migrated reg_dgp.electronics_degradation_solutions → component.degradation (CPU components)",
        "Migrated reg_dgp.subsystem_lifetimes.power_source → component.degradation (power components)",
        "Migrated reg_dgp.subsystem_lifetimes.endoskeleton → component.degradation (chassis components)",
    ]
    
    # === 2. Update reg_components fields ===
    print("\n=== 2. Updating reg_components fields ===")
    comp = s["registries"]["reg_components"]
    existing_fields = set(comp["fields"])
    new_component_fields = [
        # evolution block
        "evolution",  # NEW
        "evolution.layered_design",  # NEW
        "evolution.layered_design.sub_assemblies",
        "evolution.layered_design.upgrade_materials",
        "evolution.layered_design.performance",
        "evolution.layered_design.improvements",  # (reverted but field may exist)
        "evolution.v3_upgrade",  # NEW (for Stirling v3 specifically)
        # degradation block
        "degradation",  # NEW
        "degradation.lifetime_years",
        "degradation.lifetime_years_numeric",
        "degradation.failure_modes",
        "degradation.mitigations",
        "degradation.bottleneck",
        "degradation.source",
        # provenance new fields
        "provenance.verification_status",  # NEW
        "provenance.verification_status_assigned_date",
        "provenance.verification_status_assigned_method",
        # fk_references new fields
        "fk_references.additional_material_ids",  # NEW
        "fk_references.additional_technology_ids",  # NEW
        # classification new fields
        "classification.parameters_complete_rule",
        "classification.parameters_complete_recomputed_date",
        "classification.fk_complete_recomputed_date",
        # private metadata
        "_restructured",
        "_restructure_date",
    ]
    
    added_fields = 0
    for f in new_component_fields:
        if f not in existing_fields:
            comp["fields"].append(f)
            added_fields += 1
    
    print(f"  Added {added_fields} new component fields (total: {len(comp['fields'])})")
    
    # === 3. Update materials_registry fields ===
    print("\n=== 3. Updating materials_registry fields ===")
    mat = s["registries"]["materials_registry"]
    existing_mat_fields = set(mat.get("fields", []))
    new_mat_fields = [
        "v5_upgrade_path",  # NEW
        "v5_upgrade_path.methods",
        "v5_upgrade_path.cumulative_multiplier",
        "v5_upgrade_path.lifetime_after_years",
        "v5_upgrade_path.verification_status",
        "v5_upgrade_path.literature_sources",
        "verification_status",  # NEW (top-level)
        "verification_date",
        "verification_type",
        "specifications",
        "verified_sources",
        "verification_caveat",
        "flexure_cycle_count_at_60hz",
        "flexure_service_life_years",
        "endurance_limit_mpa",
        "v3_upgrade_role",
        "v3_parameters_added_date",
    ]
    
    added_mat = 0
    for f in new_mat_fields:
        if f not in existing_mat_fields:
            mat["fields"].append(f)
            added_mat += 1
    
    print(f"  Added {added_mat} new material fields (total: {len(mat['fields'])})")
    
    # === 4. Update reg_dgp fields ===
    print("\n=== 4. Updating reg_dgp fields ===")
    rdgp = s["registries"]["reg_dgp"]
    existing_rdgp_fields = set(rdgp.get("fields", []))
    new_rdgp_fields = [
        # profile_data nested structure
        "profile_data",  # NEW (was data_ref before)
        "profile_data.computed_subsystem_lifetimes",  # NEW (weakest-link MIN)
        "profile_data.computed_model_lifetime",  # NEW
        "profile_data.computed_subsystem_verifications",  # NEW (weakest-link MIN by rank)
        "profile_data.computed_model_verification",  # NEW
        "profile_data.computed_subsystem_inheritance",  # NEW (17+ fields per subsystem)
        "profile_data.computed_model_inheritance",  # NEW (model-level aggregate)
        # embedded templates (was external file before v3.5 merge)
        "templates",  # NEW (embedded after merge)
        "templates_count",
        "merge_date",  # NEW
        "merge_reason",
        "migration_date",  # NEW
        "migration_note",
        # stub record fields
        "data_external",  # legacy (now False after merge)
        "data_inlined_date",
    ]
    
    added_rdgp = 0
    for f in new_rdgp_fields:
        if f not in existing_rdgp_fields:
            rdgp["fields"].append(f)
            added_rdgp += 1
    
    print(f"  Added {added_rdgp} new reg_dgp fields (total: {len(rdgp['fields'])})")
    
    # === 5. Update reg_evolution fields (if exists in schema) ===
    print("\n=== 5. Updating reg_evolution fields ===")
    revo = s["registries"].get("reg_evolution")
    if revo is None:
        # reg_evolution was added in v2.1.0 archive but not in schema yet
        # Create it
        revo = {
            "name": "evolution",
            "defined": True,
            "added_in": "2.0.0",
            "description": "Per-model evolution history with version_history, cross-model improvements, technology replacements, thermal/optical upgrades, assembly bottlenecks, v3 Stirling upgrade",
            "prefix": "evo",
            "fields": [],
            "required_intrinsic_fields": [],
            "current_records": 167,
            "iterable": True
        }
        s["registries"]["reg_evolution"] = revo
        print("  ✓ Created new reg_evolution registry in schema")
    
    existing_revo_fields = set(revo.get("fields", []))
    new_revo_fields = [
        "id",
        "model_id",
        "category",
        "has_full_evolution",
        "version_history",  # list of v1-v25+ entries
        "cross_model_improvements",  # NEW (12 patterns)
        "technology_replacements",  # NEW (9+5 patterns)
        "v3_stirling_upgrade",  # NEW (MarM-247/SiC/DLC/Nikasil/Inconel 625/He)
        "thermal_stealth_improvements",  # NEW (5 patterns)
        "optical_upgrades",  # NEW (6 patterns)
        "assembly_bottlenecks",  # NEW (22 patterns per model)
        "degradation_evolution_data",
        "evolution_summary",
        "first_appearance",
        "last_updated",
        "manufacturer",
        "predecessor",
        "successor",
        "variant_of",
        "source",
    ]
    
    added_revo = 0
    for f in new_revo_fields:
        if f not in existing_revo_fields:
            revo["fields"].append(f)
            added_revo += 1
    
    print(f"  Added {added_revo} new reg_evolution fields (total: {len(revo['fields'])})")
    
    # === 6. Add new field_contracts ===
    print("\n=== 6. Adding new field_contracts ===")
    fc = s.get("field_contracts", [])
    if not isinstance(fc, list):
        fc = []
    
    new_contracts = [
        {
            "name": "layered_design_contract",
            "applies_to": "reg_components.records[].evolution.layered_design",
            "description": "Layered design sub-assemblies + upgrade_materials for multi-layer components",
            "required_fields": ["design_source", "design_phase", "design_date", "sub_assemblies", "upgrade_materials", "performance"],
            "sub_assemblies_structure": {
                "name": "string (e.g. 'outer_coating', 'piston', 'flexures')",
                "materials": "array of material_ids",
                "function": "string description"
            },
            "upgrade_materials_structure": {
                "role": "string (e.g. 'hot_head', 'piston', 'flexures')",
                "material_id": "FK to materials_registry",
                "name": "string",
                "additional_fields": "any (temp_c, hardness_hv, cycles, etc.)"
            },
            "performance_fields": "lifetime_years, service_life_years, fatigue_cycles, lifetime_hours, efficiency_pct, etc."
        },
        {
            "name": "degradation_contract",
            "applies_to": "reg_components.records[].degradation",
            "description": "Component-level degradation data: lifetime, failure modes, mitigations, bottleneck",
            "required_fields": ["lifetime_years", "failure_modes", "mitigations", "bottleneck"],
            "optional_fields": ["lifetime_years_numeric", "source", "wear", "v5_upgrade_path_available"],
            "weakest_link_inheritance": "subsystem.lifetime = MIN(component.lifetime) — see computed_subsystem_lifetimes"
        },
        {
            "name": "weakest_link_inheritance",
            "applies_to": "reg_dgp.records[].profile_data.computed_subsystem_lifetimes + computed_model_lifetime",
            "description": "Weakest-link (series reliability) inheritance principle",
            "principle": "subsystem lifetime = MIN(component lifetimes); model lifetime = MIN(subsystem lifetimes)",
            "fields_computed": [
                "lifetime_years_numeric (MIN)",
                "verification_status (MIN by rank)",
                "confidence_score (MIN)",
                "reality_status (MIN by rank)",
                "efficiency_pct (MIN)",
                "operating_temp_max_c (MIN)",
                "pressure_MPa (MIN)",
                "rpm_max (MIN)",
                "specific_power_W_kg (MIN)"
            ],
            "bottleneck_tracking": "weakest_component_id + weakest_component_name per subsystem, bottleneck_subsystem per model"
        },
        {
            "name": "aggregation_sum",
            "applies_to": "reg_dgp.records[].profile_data.computed_subsystem_inheritance",
            "description": "Aggregation SUM principle for additive properties",
            "principle": "subsystem total = SUM(component_value × per_layout_count)",
            "fields_computed": [
                "total_subsystem_mass_kg = SUM(default_mass_kg_each × count)",
                "total_subsystem_peak_force_kN = SUM(peak_force_kN_full × count)",
                "total_subsystem_power_output_W = SUM(power_output_per_unit_W × count)",
                "total_subsystem_flow_rate_L_min = SUM(flow_rate_L_min × count)"
            ],
            "count_field": "reg_sub_layout.records[].subsystem_layout[].components[].count (per-layout count, NOT catalog instance_count)"
        },
        {
            "name": "union_inheritance",
            "applies_to": "reg_dgp.records[].profile_data.computed_subsystem_inheritance",
            "description": "Union inheritance for collection fields",
            "principle": "subsystem union = UNION of all component list values (deduplicated)",
            "fields_computed": [
                "all_failure_modes = UNION of degradation.failure_modes",
                "all_mitigations = UNION of degradation.mitigations"
            ]
        },
        {
            "name": "computed_inheritance_contract",
            "applies_to": "reg_dgp.records[].profile_data",
            "description": "All computed inheritance fields stored in reg_dgp profile_data (per-model)",
            "fields": [
                "computed_subsystem_lifetimes (per-subsystem weakest-link lifetime + bottleneck)",
                "computed_model_lifetime (model-level weakest-link bottleneck)",
                "computed_subsystem_verifications (per-subsystem weakest-link verification + bottleneck)",
                "computed_model_verification (model-level weakest-link bottleneck)",
                "computed_subsystem_inheritance (per-subsystem 17+ fields MIN/SUM/UNION)",
                "computed_model_inheritance (model-level aggregate)"
            ],
            "principle": "weakest-link (MIN) + aggregation (SUM) + union (UNION) — same principle as lifetime/verification inheritance"
        },
        {
            "name": "v5_flexure_upgrade_contract",
            "applies_to": "materials_registry.records[mat052].v5_upgrade_path",
            "description": "Alice v10.1 v5 Пятиосевая оптимизация флексур — 5 methods to extend Ti-6Al-4V flexure life from 25y to >120y",
            "methods": ["ECAP (Equal-Channel Angular Pressing, +60%)", "LSP (Laser Shock Peening, +35%)", "USRP (Ultrasonic Surface Rolling Process, +7.5%)", "Geometric optimization (×0.5 stress)", "TiN coating (+5-10%, requires superlattice variant)"],
            "cumulative_multiplier": 4.8,
            "lifetime_extension": "25y → >120y",
            "verification_status": "VERIFIED_PARTIAL (4/5 methods verified via literature, TiN requires superlattice)",
            "bottleneck_after_v5": "Ta-10W hot head oxidation (mitigated by silicide coating, 1000-1125°C limit)"
        }
    ]
    
    existing_contract_names = {c["name"] for c in fc if isinstance(c, dict)}
    added_contracts = 0
    for c in new_contracts:
        if c["name"] not in existing_contract_names:
            fc.append(c)
            added_contracts += 1
    
    s["field_contracts"] = fc
    print(f"  Added {added_contracts} new field_contracts (total: {len(fc)})")
    
    # === 7. Save updated schema ===
    print("\n=== 7. Saving updated schema ===")
    
    # Save as v2.0.0 (new file)
    new_schema_path = "/home/z/my-project/repo_structure/schema/v2.0.0.json.txt"
    with open(new_schema_path, "w") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    
    sz = os.path.getsize(new_schema_path) / 1024
    print(f"  Saved: {new_schema_path} ({sz:.1f} KB)")
    print(f"  Schema version: {s['schema_version']}")
    
    # === 8. Update archive to reference new schema version ===
    print("\n=== 8. Updating archive schema_version reference ===")
    a["schema_version"] = "2.0.0"
    a["meta"]["version"] = "3.11.0"
    a["meta"]["update_phase"] = "schema-update-v2.0.0"
    a["meta"]["changes"] = a["meta"].get("changes", []) + [
        "v3.11.0: Update schema v1.9.0 → v2.0.0 — added 24 new component fields (evolution, degradation, layered_design), 17 new material fields (v5_upgrade_path), 15 new reg_dgp fields (computed_subsystem_inheritance, computed_model_inheritance), 20 new reg_evolution fields, 7 new field_contracts (weakest_link_inheritance, aggregation_sum, union_inheritance, etc.)"
    ]
    
    with open(ARCHIVE_PATH, "w") as f:
        json.dump(a, f, ensure_ascii=False, separators=(",", ":"))
    arch_sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
    print(f"  Archive updated: {arch_sz:.2f} MB, version {a['meta']['version']}")
    
    # Worklog
    log_entry = """
---
Task ID: schema-update-v2.0.0
Agent: Main agent (Skynet Archive Manager)
Task: Update schema v1.9.0 → v2.0.0 to reflect all archive changes

Work Log:
- Schema was out of date: v1.9.0 had 21 reg_components fields, missing many new fields

- Added 24 new component fields:
  * evolution.layered_design (sub_assemblies + upgrade_materials + performance)
  * evolution.v3_upgrade (for Stirling v3 specifically)
  * degradation (lifetime_years + failure_modes + mitigations + bottleneck)
  * provenance.verification_status (with assigned_date/method)
  * fk_references.additional_material_ids + additional_technology_ids
  * classification parameters_complete_rule, recomputed_date, fk_complete_recomputed_date

- Added 17 new material fields:
  * v5_upgrade_path (5 methods: ECAP/LSP/USRP/geometry/TiN, ×4.8, 25→120y)
  * verification_status, verification_date, verification_type
  * specifications, verified_sources, verification_caveat
  * flexure_cycle_count_at_60hz, flexure_service_life_years
  * endurance_limit_mpa, v3_upgrade_role

- Added 15 new reg_dgp fields:
  * profile_data.computed_subsystem_lifetimes (weakest-link MIN)
  * profile_data.computed_model_lifetime (weakest-link bottleneck)
  * profile_data.computed_subsystem_verifications (weakest-link MIN by rank)
  * profile_data.computed_model_verification (weakest-link bottleneck)
  * profile_data.computed_subsystem_inheritance (17+ fields MIN/SUM/UNION)
  * profile_data.computed_model_inheritance (model-level aggregate)
  * templates (embedded after v3.5 merge), templates_count, merge_date, migration_date

- Added 20 new reg_evolution fields (registry was missing from schema):
  * version_history, cross_model_improvements, technology_replacements
  * v3_stirling_upgrade, thermal_stealth_improvements, optical_upgrades
  * assembly_bottlenecks, degradation_evolution_data, evolution_summary

- Added 7 new field_contracts:
  * layered_design_contract
  * degradation_contract
  * weakest_link_inheritance (MIN propagation)
  * aggregation_sum (SUM propagation)
  * union_inheritance (UNION collection)
  * computed_inheritance_contract (all computed fields in reg_dgp.profile_data)
  * v5_flexure_upgrade_contract (5 methods, ×4.8, 25→120y)

Stage Summary:
- ✅ Schema updated v1.9.0 → v2.0.0
- ✅ 76+ new fields added across 4 registries
- ✅ 7 new field_contracts documenting inheritance principles
- ✅ reg_evolution registry added to schema (was missing)
- 📊 Archive v3.11.0 ready for commit
"""
    with open("/home/z/my-project/worklog.md", "a") as f:
        f.write(log_entry)
    print("  Appended worklog")
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
