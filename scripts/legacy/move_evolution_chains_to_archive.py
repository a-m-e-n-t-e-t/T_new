#!/usr/bin/env python3
"""
move_evolution_chains_to_archive.py — Перенести evolution_chains из concepts/
в archive/current/archive.json как новый registry reg_evolution_chains.

Причина: evolution chains ссылаются на component_id в reg_components,
логично хранить рядом с другими registries (reg_rti, reg_sub_layout, etc.)

Изменения:
1. Добавить reg_evolution_chains registry в archive.registries
2. Перенести stirling_engine.json данные как первую запись
3. Удалить concepts/evolution_chains/stirling_engine.json (или оставить как symlink)
4. Добавить FK от reg_components к reg_evolution_chains через evolution_chain_id

Структура reg_evolution_chains (соответствует pattern других registries):
{
  "registry_name": "evolution_chains",
  "schema_field": "evolution_chains",
  "prefix": "evo_chain_",
  "count": N,
  "records": [
    {
      "id": "evo_chain_stirling_engine",
      "name": "stirling_engine",
      "description": "...",
      "phases": [...]
    }
  ]
}
"""

import os
import json
import shutil
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
BACKUP_PATH = os.path.join(REPO, "archive/current/archive.pre_evolution_chains_registry.bak.json")
CONCEPTS_CHAIN_PATH = os.path.join(REPO, "concepts/evolution_chains/stirling_engine.json")
OUTPUT_REPORT = "/home/z/my-project/download/evolution_chains_registry_migration.json"


def log(msg):
    print(f"[evo-migrate] {msg}", flush=True)


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"Backup to {BACKUP_PATH}")
    shutil.copy(ARCHIVE_PATH, BACKUP_PATH)
    
    # === Step 1: Read existing stirling_engine.json from concepts ===
    log(f"\n=== Step 1: Read {CONCEPTS_CHAIN_PATH} ===")
    with open(CONCEPTS_CHAIN_PATH, "r", encoding="utf-8") as f:
        stirling_chain = json.load(f)
    log(f"Loaded chain: {stirling_chain.get('chain_id')}")
    log(f"Phases: {len(stirling_chain.get('phases', []))}")
    
    # === Step 2: Build registry record (following existing registry pattern) ===
    log(f"\n=== Step 2: Build registry record ===")
    chain_record = {
        "id": "evo_chain_stirling_engine",
        "name": stirling_chain.get("chain_id", "stirling_engine"),
        "description": stirling_chain.get("description", ""),
        "created_date": stirling_chain.get("created_date", "2026-10-22"),
        "rule_applied": stirling_chain.get("rule_applied", ""),
        "phases": stirling_chain.get("phases", []),
    }
    
    # === Step 3: Create reg_evolution_chains registry in archive ===
    log(f"\n=== Step 3: Create reg_evolution_chains registry ===")
    registries = archive.get("registries", {})
    
    new_registry = {
        "registry_name": "evolution_chains",
        "schema_field": "evolution_chains",
        "prefix": "evo_chain_",
        "count": 1,
        "description": "Registry of component evolution chains. Each chain tracks supersession history of components (e.g., v2 baseline → v3 upgraded → v5 future). Used to determine is_current_version and superseded_by fields in reg_components.",
        "records": [chain_record],
    }
    
    registries["reg_evolution_chains"] = new_registry
    archive["registries"] = registries
    
    log(f"  Added reg_evolution_chains to archive.registries")
    log(f"  Records: 1 (stirling_engine)")
    
    # === Step 4: Add FK field to comp047/comp182 → reg_evolution_chains ===
    log(f"\n=== Step 4: Add FK references in comp047/comp182 ===")
    components = archive["registries"]["reg_components"]["records"]
    
    for c in components:
        ident = c.get("identity", {})
        if ident.get("id") == "comp047":
            # Add FK reference
            fk_refs = c.get("fk_references", {})
            fk_refs["evolution_chain_id"] = "evo_chain_stirling_engine"
            fk_refs["evolution_phase"] = "v2_baseline"
            c["fk_references"] = fk_refs
            log(f"  comp047: added fk_references.evolution_chain_id + evolution_phase")
        elif ident.get("id") == "comp182":
            fk_refs = c.get("fk_references", {})
            fk_refs["evolution_chain_id"] = "evo_chain_stirling_engine"
            fk_refs["evolution_phase"] = "v3_upgraded"
            c["fk_references"] = fk_refs
            log(f"  comp182: added fk_references.evolution_chain_id + evolution_phase")
    
    # === Step 5: Update schema_version + archive_version ===
    log(f"\n=== Step 5: Update archive metadata ===")
    archive["archive_version"] = "v2.9.7-evolution-chains-registry"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["evolution_chains_registry_added"] = {
        "date": "2026-10-22",
        "method": "move_evolution_chains_to_archive.py",
        "new_registry": "reg_evolution_chains",
        "initial_records_count": 1,
        "initial_record_id": "evo_chain_stirling_engine",
        "fk_added_to_components": ["comp047", "comp182"],
        "fk_fields": ["evolution_chain_id", "evolution_phase"],
        "concepts_path_moved_from": "concepts/evolution_chains/stirling_engine.json",
        "concepts_path_moved_to": "archive.registries.reg_evolution_chains.records[0]",
    }
    
    # === Step 6: Save updated archive ===
    log(f"\n=== Step 6: Saving updated archive ===")
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Saved. New size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # === Step 7: Delete concepts/evolution_chains/stirling_engine.json ===
    # Keep concepts/evolution_chains/ directory but add a README pointing to archive
    log(f"\n=== Step 7: Remove concepts copy + add README pointer ===")
    if os.path.exists(CONCEPTS_CHAIN_PATH):
        os.remove(CONCEPTS_CHAIN_PATH)
        log(f"  Deleted: {CONCEPTS_CHAIN_PATH}")
    
    readme_path = os.path.join(REPO, "concepts/evolution_chains/README.md")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("""# Evolution Chains (moved to archive)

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
""")
    log(f"  Created README: {readme_path}")
    
    # === Step 8: Verify ===
    log(f"\n=== Step 8: Verification ===")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"  registries count: {len(archive['registries'])}")
    log(f"  reg_evolution_chains present: {'reg_evolution_chains' in archive['registries']}")
    if "reg_evolution_chains" in archive["registries"]:
        chain_reg = archive["registries"]["reg_evolution_chains"]
        log(f"  records count: {chain_reg.get('count')}")
        for r in chain_reg.get("records", []):
            log(f"    id={r.get('id')}, name={r.get('name')}, phases={len(r.get('phases', []))}")
    
    # Check FK in comp047/comp182
    for c in archive["registries"]["reg_components"]["records"]:
        ident = c.get("identity", {})
        if ident.get("id") in ("comp047", "comp182"):
            fk = c.get("fk_references", {})
            log(f"  {ident.get('id')}: evolution_chain_id={fk.get('evolution_chain_id')}, evolution_phase={fk.get('evolution_phase')}")
    
    # === Save report ===
    report = {
        "verification_date": "2026-10-22",
        "action": "Moved evolution_chains from concepts/ to archive/current/archive.json as new registry",
        "method": "move_evolution_chains_to_archive.py",
        "new_registry": {
            "name": "reg_evolution_chains",
            "schema_field": "evolution_chains",
            "prefix": "evo_chain_",
            "initial_records_count": 1,
            "initial_records": [
                {"id": "evo_chain_stirling_engine", "name": "stirling_engine", "phases_count": 4}
            ]
        },
        "fk_references_added": {
            "comp047": {
                "evolution_chain_id": "evo_chain_stirling_engine",
                "evolution_phase": "v2_baseline"
            },
            "comp182": {
                "evolution_chain_id": "evo_chain_stirling_engine",
                "evolution_phase": "v3_upgraded"
            }
        },
        "concepts_path_removed": CONCEPTS_CHAIN_PATH,
        "concepts_readme_created": readme_path,
        "archive_version_before": "v2.9.6-evolution-supersession",
        "archive_version_after": "v2.9.7-evolution-chains-registry",
        "backup_path": BACKUP_PATH,
        "reason": "Evolution chains reference component_id in reg_components, so they belong with other transactional registries in the archive, not in concepts/ (non-transactional reference)",
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
