#!/usr/bin/env python3
"""
move_v5_upgrade_to_comp182.py — Перенести v5_upgrade_available из comp047 в comp182.

Проблема (найдена пользователем):
  comp047 (v2 baseline, superseded) имеет v5_upgrade_available field
  comp182 (v3 upgraded, current) имеет ПУСТОЙ v5_upgrade_available ({})
  
  НО v5_upgrade_available.applies_after = "v3 (MarM-247 hot head upgrade) + v4 ..."
  То есть v5 применяется ПОСЛЕ v3 (= comp182), значит v5_upgrade_available
  логически должен быть в comp182 (current version), а не в comp047 (superseded).

Решение:
  1. Скопировать v5_upgrade_available в comp182 (active upgrade path для current version)
  2. В comp047 оставить v5_upgrade_available со статусом 'historical_reference'
     (показывает что v5 была доступна для baseline, но не применима к superseded version)
  3. Добавить явное поле applies_to_current_version: true в comp182 v5
  4. В comp047 добавить applies_to_current_version: false + note
"""

import os
import json
import shutil
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
BACKUP_PATH = os.path.join(REPO, "archive/current/archive.pre_v5_move_to_comp182.bak.json")
OUTPUT_REPORT = "/home/z/my-project/download/v5_moved_to_comp182.json"


def log(msg):
    print(f"[v5-move] {msg}", flush=True)


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"Backup to {BACKUP_PATH}")
    shutil.copy(ARCHIVE_PATH, BACKUP_PATH)
    
    # === Find comp047 and comp182 ===
    comp047 = None
    comp182 = None
    for c in archive["registries"]["reg_components"]["records"]:
        if c.get("identity", {}).get("id") == "comp047":
            comp047 = c
        elif c.get("identity", {}).get("id") == "comp182":
            comp182 = c
    
    if not comp047:
        log("ERROR: comp047 not found")
        return
    if not comp182:
        log("ERROR: comp182 not found")
        return
    
    # === Get v5_upgrade_available from comp047 ===
    v5_data = comp047.get("evolution", {}).get("layered_design", {}).get("v5_upgrade_available", {})
    if not v5_data:
        log("ERROR: comp047 has no v5_upgrade_available")
        return
    
    log(f"\n=== Found v5_upgrade_available in comp047 ===")
    log(f"  upgrade_name: {v5_data.get('upgrade_name')}")
    log(f"  applies_after: {v5_data.get('applies_after')}")
    log(f"  cumulative_multiplier: {v5_data.get('cumulative_multiplier')}")
    
    # === Step 1: Mark v5 in comp047 as historical_reference ===
    log(f"\n=== Step 1: Mark v5 in comp047 as historical_reference ===")
    v5_data["applies_to_current_version"] = False
    v5_data["historical_reference_note"] = (
        "This v5_upgrade_available field was originally in comp047 (v2 baseline). "
        "However, comp047 is now superseded by comp182 (v3 upgraded). "
        "v5 upgrade applies AFTER v3 (comp182) + v4 (endoskeleton flexures) per applies_after field. "
        "Therefore v5_upgrade_available has been MOVED to comp182 (current version). "
        "This field retained in comp047 as historical reference only."
    )
    v5_data["moved_to"] = "comp182"
    v5_data["moved_date"] = "2026-10-22"
    
    comp047_ld = comp047.setdefault("evolution", {}).setdefault("layered_design", {})
    comp047_ld["v5_upgrade_available"] = v5_data
    log(f"  comp047 v5 marked: applies_to_current_version=false, moved_to=comp182")
    
    # === Step 2: Copy v5_upgrade_available to comp182 ===
    log(f"\n=== Step 2: Copy v5_upgrade_available to comp182 (current) ===")
    v5_for_comp182 = v5_data.copy()
    # Override fields
    v5_for_comp182["applies_to_current_version"] = True
    v5_for_comp182["applies_to_component"] = "comp182"
    v5_for_comp182["applies_to_evolution_phase"] = "v3_upgraded"
    v5_for_comp182["moved_from"] = "comp047"
    v5_for_comp182["moved_date"] = "2026-10-22"
    v5_for_comp182["active_upgrade_path"] = True
    # Remove historical_reference fields (not relevant for current)
    v5_for_comp182.pop("historical_reference_note", None)
    v5_for_comp182.pop("moved_to", None)
    
    comp182_ld = comp182.setdefault("evolution", {}).setdefault("layered_design", {})
    comp182_ld["v5_upgrade_available"] = v5_for_comp182
    
    log(f"  comp182 v5 added:")
    log(f"    upgrade_name: {v5_for_comp182.get('upgrade_name')}")
    log(f"    applies_to_current_version: {v5_for_comp182.get('applies_to_current_version')}")
    log(f"    applies_to_component: {v5_for_comp182.get('applies_to_component')}")
    log(f"    cumulative_multiplier: {v5_for_comp182.get('cumulative_multiplier')}")
    log(f"    active_upgrade_path: {v5_for_comp182.get('active_upgrade_path')}")
    
    # === Step 3: Update reg_evolution_chains stirling_engine v5_future phase ===
    log(f"\n=== Step 3: Update reg_evolution_chains v5_future phase ===")
    for chain in archive["registries"]["reg_evolution_chains"]["records"]:
        if chain.get("name") == "stirling_engine":
            for phase in chain.get("phases", []):
                if phase.get("phase") == "v5_future":
                    phase["applies_to_component"] = "comp182"
                    phase["applies_to_evolution_phase"] = "v3_upgraded"
                    phase["v5_upgrade_path_now_in"] = "comp182.evolution.layered_design.v5_upgrade_available"
                    phase["historical_reference_in"] = "comp047 (superseded)"
                    phase["update_date"] = "2026-10-22"
                    log(f"  Updated v5_future phase: applies_to_component=comp182")
                    break
            break
    
    # === Step 4: Save archive ===
    log(f"\n=== Step 4: Saving archive ===")
    archive["archive_version"] = "v2.9.9-v5-moved-to-comp182"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["v5_upgrade_moved"] = {
        "date": "2026-10-22",
        "method": "move_v5_upgrade_to_comp182.py",
        "action": "Moved v5_upgrade_available from comp047 (superseded) to comp182 (current)",
        "reason": (
            "v5_upgrade_available.applies_after='v3 + v4' means v5 is applied AFTER v3 (=comp182). "
            "Therefore v5_upgrade_available logically belongs in comp182 (current version), "
            "not in comp047 (superseded baseline)."
        ),
        "comp047_status": "v5 retained as historical_reference with applies_to_current_version=false",
        "comp182_status": "v5 added as active_upgrade_path with applies_to_current_version=true",
        "reg_evolution_chains_v5_future_updated": True,
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Saved. New size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # === Step 5: Verification ===
    log(f"\n=== Step 5: Verification ===")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    for c in archive["registries"]["reg_components"]["records"]:
        ident = c.get("identity", {})
        if ident.get("id") == "comp047":
            v5 = c.get("evolution", {}).get("layered_design", {}).get("v5_upgrade_available", {})
            log(f"  comp047 v5_upgrade_available:")
            log(f"    applies_to_current_version: {v5.get('applies_to_current_version')}")
            log(f"    historical_reference_note: present={bool(v5.get('historical_reference_note'))}")
            log(f"    moved_to: {v5.get('moved_to')}")
        elif ident.get("id") == "comp182":
            v5 = c.get("evolution", {}).get("layered_design", {}).get("v5_upgrade_available", {})
            log(f"  comp182 v5_upgrade_available:")
            log(f"    present: {bool(v5)}")
            log(f"    applies_to_current_version: {v5.get('applies_to_current_version')}")
            log(f"    applies_to_component: {v5.get('applies_to_component')}")
            log(f"    active_upgrade_path: {v5.get('active_upgrade_path')}")
            log(f"    cumulative_multiplier: {v5.get('cumulative_multiplier')}")
    
    # === Save report ===
    report = {
        "verification_date": "2026-10-22",
        "action": "Moved v5_upgrade_available from comp047 (superseded) to comp182 (current)",
        "method": "move_v5_upgrade_to_comp182.py",
        "reason": (
            "v5_upgrade_available.applies_after='v3 (MarM-247 hot head upgrade) + v4 (Ti-6Al-4V flexures from endoskeleton)' "
            "means v5 is applied AFTER v3 (=comp182). "
            "Therefore v5_upgrade_available logically belongs in comp182 (current version), "
            "not in comp047 (superseded baseline)."
        ),
        "before": {
            "comp047_v5_upgrade_available": "PRESENT (active upgrade path)",
            "comp182_v5_upgrade_available": "EMPTY {} (no upgrade path)"
        },
        "after": {
            "comp047_v5_upgrade_available": "PRESENT (historical_reference, applies_to_current_version=false)",
            "comp182_v5_upgrade_available": "PRESENT (active_upgrade_path, applies_to_current_version=true, applies_to_component=comp182)"
        },
        "fields_added": {
            "comp047": ["applies_to_current_version=false", "historical_reference_note", "moved_to=comp182", "moved_date"],
            "comp182": ["applies_to_current_version=true", "applies_to_component=comp182", "applies_to_evolution_phase=v3_upgraded", "moved_from=comp047", "moved_date", "active_upgrade_path=true"],
            "reg_evolution_chains_v5_future": ["applies_to_component=comp182", "applies_to_evolution_phase=v3_upgraded", "v5_upgrade_path_now_in=comp182...", "historical_reference_in=comp047..."]
        },
        "backup_path": BACKUP_PATH,
        "archive_version_before": "v2.9.8-TiN-AlN-superlattice",
        "archive_version_after": "v2.9.9-v5-moved-to-comp182",
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
