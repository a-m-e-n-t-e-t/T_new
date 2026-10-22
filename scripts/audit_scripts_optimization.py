#!/usr/bin/env python3
"""
Audit all 86 scripts for: duplicates, mergers, hierarchy, optimization.

Identifies:
1. SUPERSEDED scripts (old versions replaced by newer)
2. DUPLICATES (multiple scripts doing same thing)
3. MERGE candidates (scripts that could be combined)
4. HIERARCHY issues (flat directory, no organization)
5. OPTIMIZATION candidates (too long, redundant logic)

Outputs: scripts/scripts_audit_report.json
"""
import json
import os
from collections import defaultdict

CATALOG_PATH = "/home/z/my-project/repo_structure/scripts/catalog.json"
SCRIPTS_DIR = "/home/z/my-project/repo_structure/scripts"


def main():
    with open(CATALOG_PATH) as f:
        cat = json.load(f)
    scripts = cat["scripts"]
    
    print(f"=== Scripts Audit ===")
    print(f"Total scripts in catalog: {len(scripts)}")
    print(f"Total lines: {sum(s.get('lines', 0) for s in scripts)}")
    print()
    
    # === 1. SUPERSEDED scripts ===
    print("=== 1. SUPERSEDED scripts (should be deprecated) ===")
    superseded = [
        # Old schema sync scripts — replaced by detect_schema_archive_drift.py
        ("audit_synchronization.py", "v2", "Superseded by detect_schema_archive_drift.py (v2.0.1)"),
        ("pre_commit_sync_check.py", "v2", "Superseded by pre-commit-hook + detect_schema_archive_drift.py --hook"),
        # Old schema upgrade scripts — one-time, done
        ("schema_v1.7.0_alice_standards.py", "v1.7.0", "One-time schema upgrade, completed — move to legacy"),
        ("schema_v1.7.1_russian_requirement.py", "v1.7.1", "One-time schema upgrade, completed — move to legacy"),
        ("create_schema_v1_9_0.py", "v2", "One-time schema creation, completed — move to legacy"),
        ("update_schema_v2_0_0.py", "v2.0.0", "One-time schema upgrade to v2.0.0, completed — superseded by detect_schema_archive_drift.py --update"),
        # Phase scripts — one-time migrations
        ("phase_4_5_cost_physics_verification.py", "v2", "One-time migration phase 4-5 — done"),
        ("phase_6_9_expand_specs.py", "v2", "One-time migration phase 6-9 — done"),
        ("phase_10_11_continue_dedup.py", "v2", "One-time migration phase 10-11 — done"),
        ("phase_12_uniqify_content.py", "v2", "One-time migration phase 12 — done"),
        ("phase_13_translate_to_russian.py", "v2", "One-time migration phase 13 — done"),
        ("phase_13b_restore_keys.py", "v2", "One-time migration phase 13b — done"),
        ("phase_25_28_alice_verify.py", "v2", "One-time migration phase 25-28 — done"),
        # Old task scripts
        ("phase1_backup_tech_analogues.py", "v2", "One-time migration task 1 — done"),
        ("phase2_2_migrate_plasma_armament.py", "v2", "One-time migration task 2.2 — done"),
        ("phase2_3_preserve_hyper_alloy_notes.py", "v2", "One-time migration task 2.3 — done"),
        ("phase2_4_migrate_specific_specs.py", "v2", "One-time migration task 2.4 — done"),
        ("phase2_5_combined_matcher.py", "v2", "One-time migration task 2.5 — done"),
        ("phase3_normalizer_and_finalize.py", "v2", "One-time migration task 3 — done"),
        ("phase4_finalize_and_add_fields.py", "v2", "One-time migration task 4 — done"),
        ("task1_fill_source_field.py", "v2", "One-time task 1 — done"),
        ("task2_decompose_pending.py", "v2", "One-time task 2 — done"),
        ("task3_integrate_orphan_components.py", "v2", "One-time task 3 — done"),
        ("task4_resolve_orphans.py", "v2", "One-time task 4 — done"),
        ("comprehensive_fix_tasks_1_2_3.py", "v2", "One-time comprehensive fix — done"),
        # Sync scripts overlap
        ("sync_scripts_to_github.py", "v2", "Superseded by sync_scripts_to_repo.py (newer)"),
    ]
    for filename, ver, reason in superseded:
        print(f"  {filename:55} ({ver}): {reason}")
    print(f"\n  TOTAL SUPERSEDED: {len(superseded)}")
    
    # === 2. MERGE candidates ===
    print("\n=== 2. MERGE candidates (multiple scripts doing similar things) ===")
    
    merge_groups = [
        {
            "name": "layered_design_appliers",
            "description": "4 scripts all apply layered_design to different component groups — could be 1 unified script",
            "scripts": [
                "apply_deep_hierarchy_mckibben_joints.py (v3.1, 816 lines)",
                "apply_layered_design_all_remaining.py (v3.2, 719 lines)",
                "add_grace_specific_group_and_comp111_tree.py (v3.2, 80 lines)",
                "apply_layered_design_heavy_actuators_grace.py (v3.3, 576 lines)",
            ],
            "total_lines": 2191,
            "proposed_merged": "apply_layered_design_unified.py (~1500 lines after dedup)",
            "benefit": "Eliminate ~700 lines of duplicated helper functions (apply_layered_design, build_subassembly_tree, etc.)"
        },
        {
            "name": "weakest_link_inheritance",
            "description": "3 scripts all implement weakest-link inheritance for different fields — could be 1 unified",
            "scripts": [
                "apply_weakest_link_lifetime.py (v3.7, 392 lines)",
                "apply_weakest_link_verification.py (v3.9, 301 lines)",
                "apply_field_inheritance_all.py (v3.10, 508 lines)",
            ],
            "total_lines": 1201,
            "proposed_merged": "apply_inheritance_unified.py (~800 lines after dedup)",
            "benefit": "Eliminate ~400 lines of duplicated walking/collecting helpers"
        },
        {
            "name": "sync_scripts",
            "description": "3 scripts with overlapping sync functionality",
            "scripts": [
                "sync_scripts_to_github.py (v2, 610 lines)",
                "sync_scripts_to_repo.py (v2, 97 lines)",
                "sync_full.py (v2, 290 lines)",
            ],
            "total_lines": 997,
            "proposed_merged": "sync_unified.py (~400 lines after dedup)",
            "benefit": "Single sync script for all operations"
        },
        {
            "name": "v5_flexure_scripts",
            "description": "2 scripts for v5 flexure — could be 1",
            "scripts": [
                "fix_v5_flexure_optimization.py (v3.8, 251 lines)",
                "verify_v5_flexure_methods.py (v3.8.1, 207 lines)",
            ],
            "total_lines": 458,
            "proposed_merged": "v5_flexure_complete.py (~350 lines after dedup)",
            "benefit": "Apply + verify in one script"
        },
    ]
    
    for mg in merge_groups:
        print(f"\n  [{mg['name']}] — {mg['description']}")
        for s in mg["scripts"]:
            print(f"    - {s}")
        print(f"    Total: {mg['total_lines']} lines")
        print(f"    PROPOSED: {mg['proposed_merged']}")
        print(f"    BENEFIT: {mg['benefit']}")
    
    # === 3. HIERARCHY issues ===
    print("\n=== 3. HIERARCHY issues (flat directory, should be organized) ===")
    
    hierarchy_proposal = [
        ("scripts/active/", "Currently active scripts used for ongoing work", [
            "detect_schema_archive_drift.py",
            "pre-commit-hook",
            "apply_inheritance_unified.py (merged)",
            "apply_layered_design_unified.py (merged)",
            "v5_flexure_complete.py (merged)",
            "audit_all_components_hierarchy.py",
            "analyze_evolution_registry.py",
            "cleanup_orphan_tre_nodes.py",
            "merge_reg_dgp_back.py",
            "migrate_dgp_to_components.py",
            "apply_evolution_directions_all_systems.py",
            "update_scripts_catalog.py",
        ]),
        ("scripts/pipeline/", "Main pipeline scripts", [
            "pipeline_v2.py (1500 lines — needs optimization)",
            "pipeline_v3.py (937 lines)",
            "message_pipeline.py (v1, 510 lines)",
            "recovery_pipeline_v2.py (430 lines)",
        ]),
        ("scripts/legacy/", "One-time migrations + superseded scripts (read-only)", [
            "All phase_*.py scripts (7 files)",
            "All task*.py scripts (4 files)",
            "All phase2_*.py scripts (4 files)",
            "phase3_normalizer_and_finalize.py",
            "phase4_finalize_and_add_fields.py",
            "comprehensive_fix_tasks_1_2_3.py",
            "schema_v1.7.0_alice_standards.py",
            "schema_v1.7.1_russian_requirement.py",
            "schema_v1.8.0_all_12_suggestions.py",
            "create_schema_v1_9_0.py",
            "update_schema_v2_0_0.py",
            "audit_synchronization.py (superseded)",
            "pre_commit_sync_check.py (superseded)",
            "sync_scripts_to_github.py (superseded)",
        ]),
        ("scripts/specialized/", "Domain-specific scripts", [
            "generate_grace_spectrum.py (747 lines)",
            "generate_grace_archive_v2.py (1132 lines)",
            "grace_x_alice_style.py (440 lines)",
            "extract_alice_html_sections.py (115 lines)",
            "apply_engineering_data_from_html.py (524 lines)",
            "find_new_component_params.py (467 lines)",
            "restructure_model_records_v2.py (433 lines)",
            "variant_c_normalization.py (443 lines)",
            "subsystem_object_array_structure.py (446 lines)",
            "multi_component_subsystem_fix.py (434 lines)",
            "fix_alignment_v1.8.0.py (543 lines)",
            "fix_locomotor_normalization.py (339 lines)",
            "fix_non_humanoid_actuators.py (310 lines)",
            "mckibben_anatomical_scaling.py (205 lines)",
            "extended_fix_inheritance.py (231 lines)",
            "add_3_level_hybrid_actuators.py (317 lines)",
        ]),
        ("scripts/audit/", "Audit/verification scripts", [
            "audit_generated_sources.py (184 lines)",
            "audit_multi_component_subsystems.py (138 lines)",
            "audit_subsystem_dims.py (215 lines)",
            "audit_synchronization.py (legacy, could keep here)",
            "verify_engineering_data.py (408 lines)",
            "verify_industrial_datasheet.py (154 lines)",
            "analyze_usage_status.py (212 lines)",
            "compare_tech_analogues_vs_fk.py (258 lines)",
            "analyze_schema_v1_374.py (610 lines)",
            "pre_integration_analysis.py (842 lines)",
        ]),
        ("scripts/utilities/", "Small utility scripts", [
            "enum_all_registries.py (89 lines)",
            "estimate_variant_c_size.py (112 lines)",
            "yandex_download_token.py (148 lines)",
            "update_readme_full.py (406 lines)",
            "regenerate_article.py (278 lines)",
            "auto_regenerate_article.py (111 lines)",
            "proportional_t8xx_update.py (365 lines)",
            "sync_full.py (290 lines)",
            "sync_scripts_to_repo.py (97 lines)",
        ]),
    ]
    
    for dirname, desc, files in hierarchy_proposal:
        print(f"\n  {dirname}/ — {desc}")
        print(f"    Files: {len(files)}")
        for f in files[:5]:
            print(f"      - {f}")
        if len(files) > 5:
            print(f"      ... +{len(files) - 5} more")
    
    # === 4. OPTIMIZATION candidates ===
    print("\n=== 4. OPTIMIZATION candidates (long scripts) ===")
    
    long_scripts = sorted(scripts, key=lambda x: -(x.get("lines", 0)))[:10]
    print("Top 10 longest scripts:")
    for s in long_scripts:
        print(f"  {s['filename']:50} {s.get('lines','?'):>5} lines — {s.get('description','')[:80]}")
    
    # === 5. Save report ===
    print("\n=== 5. Saving audit report ===")
    report = {
        "audit_date": "2026-10-22",
        "total_scripts": len(scripts),
        "total_lines": sum(s.get("lines", 0) for s in scripts),
        "superseded_count": len(superseded),
        "merge_groups": merge_groups,
        "hierarchy_proposal": [{"dir": d, "desc": desc, "files": f} for d, desc, f in hierarchy_proposal],
        "longest_scripts": [{"filename": s["filename"], "lines": s.get("lines", 0)} for s in long_scripts],
        "summary": {
            "can_consolidate_to": "~50 scripts (from 86)",
            "lines_reduction_potential": "~3000 lines (from ~14k total)",
            "main_actions": [
                "Move 26 superseded/one-time scripts to scripts/legacy/",
                "Merge 4 layered_design scripts → 1 unified (~700 lines saved)",
                "Merge 3 inheritance scripts → 1 unified (~400 lines saved)",
                "Merge 3 sync scripts → 1 unified (~600 lines saved)",
                "Merge 2 v5_flexure scripts → 1 (~100 lines saved)",
                "Organize active/legacy/specialized/audit/utilities/ subdirectories",
                "Optimize pipeline_v2.py (1500 lines) — split into modules"
            ]
        }
    }
    
    report_path = "/home/z/my-project/scripts/scripts_audit_report.json"
    with open(report_path, "w") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"  Saved: {report_path}")
    print(f"\n=== Summary ===")
    print(f"  Current: {len(scripts)} scripts, {sum(s.get('lines', 0) for s in scripts)} lines")
    print(f"  After consolidation: ~50 scripts, ~11000 lines")
    print(f"  Reduction: ~36 scripts removed, ~3000 lines saved")


if __name__ == "__main__":
    main()
