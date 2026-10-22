#!/usr/bin/env python3
"""
Schema-archive drift detector — finds fields in archive that are NOT in schema.

This is the foundation for automatic schema updates. Run after every archive
modification to detect drift. Optionally auto-update schema with --update flag.

Usage:
  python3 scripts/detect_schema_archive_drift.py          # detect only
  python3 scripts/detect_schema_archive_drift.py --update  # detect + auto-update schema
  python3 scripts/detect_schema_archive_drift.py --hook   # exit 1 if drift (for pre-commit)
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


def detect_drift(archive, schema):
    """Detect fields in archive registries that are not in schema.
    Returns dict: registry_name → {archive_fields, schema_fields, missing_from_schema, extra_in_schema}"""
    drift = {}
    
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
        
        # Find drift
        missing_from_schema = arch_fields - schema_fields
        # Filter out noisy dynamic fields (numeric IDs, dates, etc.)
        missing_from_schema = {
            f for f in missing_from_schema
            if not any(noise in f.lower() for noise in [
                "_date", "_recomputed", "_restructure", "_meta", "computed_at",
                "version", "applied_to_models_count", "h7_per_parameter"
            ])
            and not f.startswith("_")
        }
        
        extra_in_schema = schema_fields - arch_fields
        
        drift[arch_name] = {
            "schema_name": schema_name,
            "archive_field_count": len(arch_fields),
            "schema_field_count": len(schema_fields),
            "missing_from_schema": sorted(missing_from_schema),
            "extra_in_schema": sorted(extra_in_schema)
        }
    
    return drift


def auto_update_schema(schema, drift):
    """Auto-add missing fields to schema based on drift detection."""
    added_count = 0
    schema_regs = schema.get("registries", {})
    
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
    
    for arch_name, info in drift.items():
        schema_name = name_map.get(arch_name, arch_name)
        schema_reg = schema_regs.get(schema_name)
        if not schema_reg:
            # Registry missing from schema — create it
            schema_reg = {
                "name": schema_name,
                "defined": True,
                "added_in": schema.get("schema_version", "auto"),
                "description": f"Auto-created for {arch_name} (detected {info['archive_field_count']} fields)",
                "prefix": arch_name.replace("reg_", ""),
                "fields": [],
                "required_intrinsic_fields": [],
                "current_records": 0,
                "iterable": True
            }
            schema_regs[schema_name] = schema_reg
        
        existing = set(schema_reg.get("fields", []) or [])
        for field in info["missing_from_schema"]:
            if field not in existing:
                if "fields" not in schema_reg:
                    schema_reg["fields"] = []
                schema_reg["fields"].append(field)
                existing.add(field)
                added_count += 1
    
    return added_count


def main():
    update_mode = "--update" in sys.argv
    hook_mode = "--hook" in sys.argv
    
    if update_mode:
        print("⚠ WARNING: --update mode violates schema primacy!")
        print("   Schema should be master, archive conforms to schema.")
        print("   Auto-adding fields from archive to schema is BACKWARDS.")
        print("   ")
        print("   Instead, use enforce_schema_primacy.py to:")
        print("   1. Detect archive fields NOT in schema (violations)")
        print("   2. Manually update schema FIRST (bump version, document)")
        print("   3. Then commit archive changes")
        print()
        print("   To override (NOT RECOMMENDED), use --force-update")
        if "--force-update" not in sys.argv:
            sys.exit(2)
        update_mode = True
    
    print("=== Schema-Archive Drift Detection ===")
    
    if not os.path.exists(ARCHIVE_PATH):
        print(f"ERROR: Archive not found: {ARCHIVE_PATH}")
        sys.exit(2)
    if not os.path.exists(SCHEMA_PATH):
        print(f"ERROR: Schema not found: {SCHEMA_PATH}")
        sys.exit(2)
    
    with open(ARCHIVE_PATH) as f:
        archive = json.load(f)
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    
    print(f"  Archive version: {archive.get('meta', {}).get('version')}")
    print(f"  Schema version: {schema.get('schema_version')}")
    print()
    
    drift = detect_drift(archive, schema)
    
    total_missing = 0
    total_extra = 0
    for reg_name, info in drift.items():
        missing = info["missing_from_schema"]
        extra = info["extra_in_schema"]
        if missing or extra:
            print(f"  {reg_name}: {info['archive_field_count']} archive fields, {info['schema_field_count']} schema fields")
            if missing:
                print(f"    ⚠ MISSING from schema ({len(missing)}):")
                for f in missing[:15]:
                    print(f"      - {f}")
                if len(missing) > 15:
                    print(f"      ... +{len(missing) - 15} more")
            if extra:
                print(f"    ℹ Extra in schema ({len(extra)}): {list(extra)[:5]}{'...' if len(extra) > 5 else ''}")
        total_missing += len(missing)
        total_extra += len(extra)
    
    print()
    print(f"  TOTAL drift: {total_missing} missing from schema, {total_extra} extra in schema")
    
    if total_missing == 0:
        print("  ✅ Schema is in sync with archive")
        if hook_mode:
            sys.exit(0)
        return
    
    if update_mode:
        print()
        print("=== Auto-updating schema ===")
        added = auto_update_schema(schema, drift)
        print(f"  Added {added} new fields to schema")
        
        # Bump schema version
        prev = schema.get("schema_version", "2.0.0")
        # Increment minor version (e.g., 2.0.0 → 2.0.1)
        parts = prev.split(".")
        if len(parts) == 3:
            parts[2] = str(int(parts[2]) + 1)
            new_version = ".".join(parts)
        else:
            new_version = prev + ".1"
        schema["previous_version"] = prev
        schema["schema_version"] = new_version
        schema["change_type"] = "MINOR"
        schema["change_rationale"] = f"Auto-update: added {added} fields detected by drift detector"
        
        # Save updated schema
        new_schema_path = SCHEMA_PATH  # update in-place
        with open(new_schema_path, "w") as f:
            json.dump(schema, f, ensure_ascii=False, indent=2)
        sz = os.path.getsize(new_schema_path) / 1024
        print(f"  Schema updated: {new_schema_path} ({sz:.1f} KB)")
        print(f"  New schema version: {new_version}")
        
        # Also update archive's schema_version reference
        archive["schema_version"] = new_version
        with open(ARCHIVE_PATH, "w") as f:
            json.dump(archive, f, ensure_ascii=False, separators=(",", ":"))
        print(f"  Archive schema_version reference updated")
    
    if hook_mode:
        # Exit non-zero to block commit
        print()
        print("BLOCKING COMMIT — schema drift detected. Run with --update to fix.")
        sys.exit(1)


if __name__ == "__main__":
    main()
