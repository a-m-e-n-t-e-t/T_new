#!/usr/bin/env python3
"""
Enforce SCHEMA PRIMACY — schema is the master/source of truth, archive conforms.

Principle (from pipeline_v3.py):
- Фаза 4: schema v{N+1} FIRST (if change needed) — schema changes BEFORE archive
- Фаза 5: Pipeline READS schema at runtime (source of truth)
- Фаза 6: alg_in → fills archive per schema.algorithms

This means:
- When adding new fields to archive, schema MUST be updated FIRST
- Archive must CONFORM to schema (not auto-add archive fields to schema)
- detect_schema_archive_drift.py --update (auto-add) violates this principle
- This script ENFORCES schema primacy by blocking commits where archive has
  fields NOT declared in schema (requires manual schema update first)

Usage:
  python3 scripts/enforce_schema_primacy.py          # report violations
  python3 scripts/enforce_schema_primacy.py --hook   # exit 1 if violations (blocks commit)
"""
import json
import os
import sys
import re
from collections import defaultdict

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"
SCHEMA_PATH = "/home/z/my-project/repo_structure/schema/current/schema.json.txt"


def collect_field_paths(obj, prefix="", max_depth=6):
    """Recursively collect all field paths in a JSON object (limited depth)."""
    paths = set()
    if max_depth <= 0:
        return paths
    if isinstance(obj, dict):
        for k, v in obj.items():
            full = f"{prefix}.{k}" if prefix else k
            paths.add(full)
            if isinstance(v, (dict, list)):
                paths.update(collect_field_paths(v, full, max_depth - 1))
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                paths.update(collect_field_paths(item, prefix, max_depth - 1))
    return paths


def normalize_field_name(field):
    """Strip array indices like '[0]' from field names."""
    return re.sub(r'\[\d+\]', '', field)


def collect_unique_fields(records, max_depth=4):
    """Collect unique field paths across all records in a list."""
    all_paths = set()
    for r in records:
        paths = collect_field_paths(r, "", max_depth)
        for p in paths:
            all_paths.add(normalize_field_name(p))
    return all_paths


def main():
    hook_mode = "--hook" in sys.argv
    
    print("=== Schema Primacy Enforcement ===")
    print("(Schema = source of truth; archive must conform to schema)")
    print()
    
    if not os.path.exists(ARCHIVE_PATH):
        print(f"ERROR: archive not found: {ARCHIVE_PATH}")
        sys.exit(2)
    if not os.path.exists(SCHEMA_PATH):
        print(f"ERROR: schema not found: {SCHEMA_PATH}")
        sys.exit(2)
    
    with open(ARCHIVE_PATH) as f:
        archive = json.load(f)
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    
    print(f"  Archive version: {archive.get('meta', {}).get('version')}")
    print(f"  Schema version: {schema.get('schema_version')}")
    print(f"  Principle: schema FIRST → archive conforms (no auto-add)")
    print()
    
    # Map archive registry names to schema registry names
    name_map = {
        "models": "models_registry",
        "materials": "materials_registry",
        "technologies": "technologies_registry",
        "reg_components": "reg_components",
        "reg_dgp": "reg_dgp",
        "reg_evolution": "reg_evolution",
        "reg_sub_layout": "reg_sub_layout",
        "reg_tre": "reg_tre",
        "reg_typ": "reg_typ",
        "reg_ali": "reg_ali",
        "reg_ext": "reg_ext",
    }
    
    schema_regs = schema.get("registries", {})
    arch_regs = archive.get("registries", {})
    
    all_violations = []
    
    for arch_name, schema_name in name_map.items():
        if arch_name not in arch_regs:
            continue
        arch_reg = arch_regs[arch_name]
        records = arch_reg.get("records", [])
        if not records:
            continue
        
        # Collect unique field paths from archive records
        arch_fields = collect_unique_fields(records, max_depth=3)
        
        # Get schema fields
        schema_reg = schema_regs.get(schema_name, {})
        schema_fields = set()
        for f in schema_reg.get("fields", []):
            schema_fields.add(f)
        
        # Find violations: archive fields NOT declared in schema
        violations = arch_fields - schema_fields
        # Filter out noisy dynamic fields
        violations = {
            f for f in violations
            if not any(noise in f.lower() for noise in [
                "_date", "_recomputed", "_restructure", "_meta", "computed_at",
                "version", "applied_to_models_count", "h7_per_parameter"
            ])
            and not f.startswith("_")
        }
        
        if violations:
            all_violations.append({
                "archive_registry": arch_name,
                "schema_registry": schema_name,
                "violations_count": len(violations),
                "violations": sorted(violations)
            })
    
    # Report
    total_violations = sum(v["violations_count"] for v in all_violations)
    print(f"=== Schema Primacy Violations ===")
    print(f"Total violations: {total_violations} (archive fields not in schema)")
    print()
    
    for v in all_violations:
        print(f"  {v['archive_registry']} → {v['schema_registry']}: {v['violations_count']} violations")
        for f in v["violations"][:8]:
            print(f"    - {f}")
        if len(v["violations"]) > 8:
            print(f"    ... +{len(v['violations']) - 8} more")
    
    if total_violations == 0:
        print()
        print("✅ Schema primacy ENFORCED — all archive fields declared in schema")
        if hook_mode:
            sys.exit(0)
        return
    
    print()
    print("❌ SCHEMA PRIMACY VIOLATED — archive has fields NOT in schema")
    print()
    print("REQUIRED ACTION (schema-first principle):")
    print("  1. Update schema MANUALLY:")
    print("     - Add missing fields to schema/<version>.json.txt")
    print("     - Bump schema version (e.g., 2.0.1 → 2.0.2)")
    print("     - Document changes in change_rationale + changes_from_v{prev}")
    print("     - Add new field_contracts if structural")
    print("  2. Update archive's schema_version reference")
    print("  3. Re-commit")
    print()
    print("DO NOT use detect_schema_archive_drift.py --update (violates schema primacy)")
    print("(that script auto-adds archive fields to schema — backwards)")
    
    if hook_mode:
        sys.exit(1)


if __name__ == "__main__":
    main()
