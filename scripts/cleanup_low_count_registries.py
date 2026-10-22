#!/usr/bin/env python3
"""
Cleanup low-count registries — remove empty + duplicate, document under-filled.

Actions (schema-first principle):
1. Update schema v2.0.1 → v2.0.2: remove 4 empty registries + duplicate `errors`
2. Update archive: remove corresponding registries
3. Document reg_vrd as "in-progress" (15/167 models)
4. Add `subsystems` to schema (currently missing)

Removed from schema + archive:
- reg_mlg (0 records — maintenance log placeholder)
- reg_mta (0 records — formal metadata placeholder)
- reg_num (0 records — physics parameters placeholder)
- reg_ver (0 records — version tracking placeholder)
- errors (12 records — DUPLICATE of reg_err, legacy name without prefix)

Kept:
- reg_err (12 records — canonical, with prefix)
- reg_vrf (3 records — intentionally small, verification types)
- subsystems (12 records — fixed subsystem types, ADD to schema)
- reg_ali (16 records — orphan resolution tracking)
- reg_vrd (30 records — under-filled, document as in-progress)
"""
import json
import os
import shutil
from datetime import datetime, timezone

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"
SCHEMA_PATH = "/home/z/my-project/repo_structure/schema/current/schema.json.txt"
NEW_SCHEMA_PATH = "/home/z/my-project/repo_structure/schema/current/schema.json.txt"

# Registries to remove (empty + duplicate)
REGISTRIES_TO_REMOVE = [
    "reg_mlg",  # 0 records — maintenance log placeholder
    "reg_mta",  # 0 records — formal metadata placeholder
    "reg_num",  # 0 records — physics parameters placeholder
    "reg_ver",  # 0 records — version tracking placeholder
    "errors",  # 12 records — DUPLICATE of reg_err
]


def main():
    print("=== Cleanup Low-Count Registries (schema-first) ===")
    print()
    
    # === Step 1: Update SCHEMA FIRST ===
    print("=== Phase 1: Update schema (schema-first principle) ===")
    
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    
    # Backup current schema
    shutil.copy(SCHEMA_PATH, SCHEMA_PATH + ".bak")
    
    # Remove registries from schema
    schema_regs = schema.get("registries", {})
    removed_from_schema = []
    for reg_name in REGISTRIES_TO_REMOVE:
        if reg_name in schema_regs:
            del schema_regs[reg_name]
            removed_from_schema.append(reg_name)
            print(f"  ✓ Removed from schema: {reg_name}")
        else:
            print(f"  ⚠ {reg_name} not in schema (legacy name?)")
    
    # Add `subsystems` to schema (currently missing)
    if "subsystems" not in schema_regs:
        # Get current subsystems structure from archive
        with open(ARCHIVE_PATH) as f:
            archive = json.load(f)
        subs_records = archive["registries"]["subsystems"]["records"]
        # Derive fields from first record
        sample = subs_records[0] if subs_records else {}
        fields = list(sample.keys()) if isinstance(sample, dict) else []
        
        schema_regs["subsystems"] = {
            "name": "subsystems",
            "defined": True,
            "added_in": "2.0.2",
            "description": "Fixed list of 12 subsystem types (chassis, armor, cpu, actuators, sensors, etc.) — used by reg_sub_layout.subsystem field",
            "prefix": "sub",
            "fields": fields,
            "required_intrinsic_fields": ["id", "name", "category"],
            "current_records": len(subs_records),
            "iterable": True
        }
        print(f"  ✓ Added to schema: subsystems ({len(fields)} fields)")
    
    # Document reg_vrd as in-progress
    if "reg_vrd" in schema_regs:
        vrd_reg = schema_regs["reg_vrd"]
        vrd_reg["status"] = "in_progress"
        vrd_reg["coverage_note"] = (
            f"Currently {len(archive['registries']['reg_vrd']['records'])} records "
            f"covering {len(set(r.get('model_id') for r in archive['registries']['reg_vrd']['records'] if r.get('model_id')))}/167 models. "
            "Per-model verification verdicts — 15/167 models have detailed verdicts (T-800 family + some others). "
            "Remaining 152 models need verdicts filled in future iterations."
        )
        print(f"  ✓ Documented reg_vrd as in_progress (15/167 models covered)")
    
    # Bump schema version
    schema["previous_version"] = schema.get("schema_version", "2.0.1")
    schema["schema_version"] = "2.0.2"
    schema["change_type"] = "MINOR"
    schema["change_rationale"] = (
        "Cleanup low-count registries: removed 4 empty placeholders (reg_mlg/mta/num/ver) "
        "and 1 duplicate (errors=reg_err); added subsystems to schema (was missing); "
        "documented reg_vrd as in_progress (15/167 models)."
    )
    schema["changes_from_v1.9.0"] = schema.get("changes_from_v1.9.0", []) + [
        "v2.0.2: Removed reg_mlg, reg_mta, reg_num, reg_ver (empty placeholders, 0 records each)",
        "v2.0.2: Removed duplicate `errors` registry (identical to reg_err, kept reg_err as canonical)",
        "v2.0.2: Added `subsystems` registry to schema (12 fixed subsystem types, was missing)",
        "v2.0.2: Documented reg_vrd as in_progress (15/167 models have verdicts)"
    ]
    
    # Save new schema
    with open(NEW_SCHEMA_PATH, "w") as f:
        json.dump(schema, f, ensure_ascii=False, indent=2)
    sz = os.path.getsize(NEW_SCHEMA_PATH) / 1024
    print(f"\n  ✓ Schema saved: {NEW_SCHEMA_PATH} ({sz:.1f} KB)")
    print(f"  Schema version: {schema['schema_version']}")
    print(f"  Registries in schema: {len(schema_regs)}")
    
    # === Step 2: Update ARCHIVE (conform to schema) ===
    print(f"\n=== Phase 2: Update archive (conform to schema) ===")
    
    with open(ARCHIVE_PATH) as f:
        archive = json.load(f)
    
    # Remove registries from archive
    removed_from_archive = []
    for reg_name in REGISTRIES_TO_REMOVE:
        if reg_name in archive["registries"]:
            del archive["registries"][reg_name]
            removed_from_archive.append(reg_name)
            print(f"  ✓ Removed from archive: {reg_name}")
    
    # Update archive meta
    archive["schema_version"] = "2.0.2"
    archive["meta"]["version"] = "3.12.1"
    archive["meta"]["last_updated"] = "2026-10-22"
    archive["meta"]["update_phase"] = "cleanup-low-count-registries"
    archive["meta"]["changes"] = archive["meta"].get("changes", []) + [
        "v3.12.1: Cleanup low-count registries — removed 4 empty (reg_mlg/mta/num/ver) + 1 duplicate (errors=reg_err). Schema v2.0.1 → v2.0.2 (subsystems added, reg_vrd documented as in_progress)."
    ]
    
    # Save archive
    with open(ARCHIVE_PATH, "w") as f:
        json.dump(archive, f, ensure_ascii=False, separators=(",", ":"))
    sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
    print(f"\n  ✓ Archive saved: {sz:.2f} MB")
    print(f"  Archive version: {archive['meta']['version']}")
    
    # === Step 3: Stats ===
    print(f"\n=== Phase 3: Stats ===")
    print(f"  Schema registries: {len(schema_regs)}")
    print(f"  Archive registries: {len(archive['registries'])}")
    print(f"  Removed from schema: {removed_from_schema}")
    print(f"  Removed from archive: {removed_from_archive}")
    print(f"  Added to schema: subsystems")
    
    # Show remaining low-count registries (intentionally small)
    print(f"\n  Remaining low-count registries (< 20 records, intentionally small):")
    for name, reg in archive["registries"].items():
        cnt = len(reg.get("records", []))
        if cnt < 20:
            print(f"    {name}: {cnt} records")
    
    # Worklog
    log_entry = f"""
---
Task ID: cleanup-low-count-registries
Agent: Main agent (Skynet Archive Manager)
Task: Audit + cleanup registries with < 20 records

Analysis:
- 4 EMPTY registries (0 records, unused placeholders):
  * reg_mlg (maintenance log), reg_mta (metadata), reg_num (physics), reg_ver (version tracking)
- 1 DUPLICATE: errors (12 records, identical to reg_err — kept reg_err as canonical)
- 3 INTENTIONALLY small (kept):
  * reg_vrf (3 records — verification types)
  * subsystems (12 records — fixed subsystem types, ADDED to schema)
  * reg_ali (16 records — known orphans)
- 1 UNDER-FILLED: reg_vrd (30 records for 15/167 models — documented as in_progress)

Actions taken (schema-first principle):
1. Schema v2.0.1 → v2.0.2:
   * Removed reg_mlg, reg_mta, reg_num, reg_ver (empty placeholders)
   * Removed `errors` (duplicate of reg_err)
   * Added `subsystems` to schema (was missing — 12 fixed subsystem types)
   * Documented reg_vrd as in_progress (15/167 models covered)
2. Archive v3.12.0 → v3.12.1:
   * Removed 5 registries (4 empty + 1 duplicate)
   * Updated schema_version reference to 2.0.2

Files:
- New: schema/current/schema.json.txt (replaces v2.0.0 as canonical)
- Updated: archive/current/archive.json (v3.12.1, schema_version=2.0.2)
"""
    with open("/home/z/my-project/worklog.md", "a") as f:
        f.write(log_entry)
    print("\n  ✓ Worklog appended")
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
