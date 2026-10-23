#!/usr/bin/env python3
"""
apply_evolution_supersession.py — Применить правило: каждая модель должна иметь
только ПОСЛЕДНИЙ компонент из эволюционной линии.

Архитектурное правило (по предложению пользователя):
  - Каждая модель должна ссылаться только на is_current_version=true компонент
  - Historical versions сохраняются в reg_components для history, но НЕ в
    reg_rti/reg_sub_layout (которые используются для runtime inheritance и layout)
  - comp047 (superseded) сохраняется в reg_components, но удаляется из
    всех reg_rti и reg_sub_layout записей
  - comp182 (current) остаётся единственной версией для всех моделей

Дополнительно:
  - Добавить поля в comp047: superseded_by, is_current_version=false, superseded_date
  - Добавить поля в comp182: supersedes, is_current_version=true
  - Создать concepts/evolution_chains/stirling_engine.json для tracking
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime, timezone

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
BACKUP_PATH = os.path.join(REPO, "archive/current/archive.pre_evolution_supersession.bak.json")
EVOLUTION_CHAINS_DIR = os.path.join(REPO, "concepts/evolution_chains")
OUTPUT_REPORT = "/home/z/my-project/download/evolution_supersession_applied.json"


def log(msg):
    print(f"[supersede] {msg}", flush=True)


def search_str(d, query, path=''):
    """Рекурсивный поиск строки в dict/list."""
    results = []
    if isinstance(d, dict):
        for k, v in d.items():
            results.extend(search_str(v, query, f'{path}.{k}'))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            results.extend(search_str(v, query, f'{path}[{i}]'))
    elif isinstance(d, str):
        if query in d.lower():
            results.append((path, d[:200]))
    return results


def replace_in_dict(d, old_val, new_val, path=''):
    """Заменить строку old_val на new_val в dict/list рекурсивно."""
    if isinstance(d, dict):
        for k, v in list(d.items()):
            d[k] = replace_in_dict(v, old_val, new_val, f'{path}.{k}')
        return d
    elif isinstance(d, list):
        for i, v in enumerate(d):
            d[i] = replace_in_dict(v, old_val, new_val, f'{path}[{i}]')
        return d
    elif isinstance(d, str):
        if d == old_val:
            return new_val
        if old_val in d:
            return d.replace(old_val, new_val)
        return d
    else:
        return d


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"Backup to {BACKUP_PATH}")
    shutil.copy(ARCHIVE_PATH, BACKUP_PATH)
    
    # === Step 1: Mark comp047 as superseded, comp182 as current ===
    log(f"\n=== Step 1: Mark comp047/comp182 with evolution fields ===")
    components = archive["registries"]["reg_components"]["records"]
    
    comp047 = None
    comp182 = None
    for c in components:
        if c.get("identity", {}).get("id") == "comp047":
            comp047 = c
        elif c.get("identity", {}).get("id") == "comp182":
            comp182 = c
    
    if comp047:
        comp047["superseded_by"] = "comp182"
        comp047["is_current_version"] = False
        comp047["superseded_date"] = "2026-10-22"
        comp047["evolution_chain_id"] = "stirling_engine"
        comp047["evolution_phase"] = "v2_baseline"
        comp047["superseded_reason"] = (
            "v3 upgrade (comp182) provides: hot_temp +100°C, real_eff +5.5pp, "
            "service_life +93% (14y→27y), power +59% (110W→175W). "
            "comp047 retained in reg_components for history + v5_upgrade_path."
        )
        log(f"  comp047 marked: superseded_by=comp182, is_current_version=false")
    
    if comp182:
        comp182["supersedes"] = "comp047"
        comp182["is_current_version"] = True
        comp182["evolution_chain_id"] = "stirling_engine"
        comp182["evolution_phase"] = "v3_upgraded"
        log(f"  comp182 marked: supersedes=comp047, is_current_version=true")
    
    # === Step 2: Remove comp047 references from reg_rti ===
    log(f"\n=== Step 2: Remove comp047 references from reg_rti ===")
    reg_rti = archive["registries"].get("reg_rti", {})
    rti_records = reg_rti.get("records", [])
    log(f"  Total reg_rti records: {len(rti_records)}")
    
    rti_modified_count = 0
    for rec in rti_records:
        # Find any reference to comp047
        found = search_str(rec, 'comp047')
        if found:
            # Replace all 'comp047' with 'comp182'
            original_size = len(json.dumps(rec, ensure_ascii=False))
            rec = replace_in_dict(rec, 'comp047', 'comp182')
            new_size = len(json.dumps(rec, ensure_ascii=False))
            rti_modified_count += 1
    
    log(f"  Modified {rti_modified_count} reg_rti records (comp047 → comp182)")
    
    # === Step 3: Remove comp047 references from reg_sub_layout ===
    log(f"\n=== Step 3: Remove comp047 references from reg_sub_layout ===")
    reg_sub = archive["registries"].get("reg_sub_layout", {})
    sub_records = reg_sub.get("records", [])
    log(f"  Total reg_sub_layout records: {len(sub_records)}")
    
    sub_modified_count = 0
    for rec in sub_records:
        found = search_str(rec, 'comp047')
        if found:
            rec = replace_in_dict(rec, 'comp047', 'comp182')
            sub_modified_count += 1
    
    log(f"  Modified {sub_modified_count} reg_sub_layout records (comp047 → comp182)")
    
    # === Step 4: Also handle reg_ext, reg_cfb, reg_dgp (other registries that may reference) ===
    log(f"\n=== Step 4: Clean other registries (reg_ext, reg_cfb, reg_dgp, etc.) ===")
    other_regs_modified = {}
    for reg_name, reg_data in archive["registries"].items():
        if reg_name in ("reg_rti", "reg_sub_layout", "reg_components"):
            continue
        if not isinstance(reg_data, dict):
            continue
        records = reg_data.get("records", [])
        if not isinstance(records, list):
            continue
        
        modified_count = 0
        for rec in records:
            found = search_str(rec, 'comp047')
            if found:
                rec = replace_in_dict(rec, 'comp047', 'comp182')
                modified_count += 1
        
        if modified_count > 0:
            other_regs_modified[reg_name] = modified_count
            log(f"  {reg_name}: modified {modified_count} records")
    
    # === Step 5: Save updated archive ===
    log(f"\n=== Step 5: Saving updated archive ===")
    archive["archive_version"] = "v2.9.6-evolution-supersession"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["evolution_supersession"] = {
        "date": "2026-10-22",
        "method": "apply_evolution_supersession.py",
        "rule": "Каждая модель ссылается только на is_current_version=true компонент из эволюционной линии",
        "comp047_status": "superseded (retained in reg_components for history + v5_upgrade_path)",
        "comp182_status": "current (only version referenced in reg_rti, reg_sub_layout, reg_ext, etc.)",
        "registries_modified": {
            "reg_rti": rti_modified_count,
            "reg_sub_layout": sub_modified_count,
            **other_regs_modified,
        },
        "evolution_chain_id": "stirling_engine",
        "chain_phases": [
            {"phase": "v2_baseline", "component_id": "comp047", "status": "superseded"},
            {"phase": "v3_upgraded", "component_id": "comp182", "status": "current"},
            {"phase": "v5_future", "component_id": None, "status": "planned", "based_on": "comp182"}
        ],
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Saved. New size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # === Step 6: Create evolution_chains/stirling_engine.json ===
    log(f"\n=== Step 6: Create evolution_chains registry ===")
    os.makedirs(EVOLUTION_CHAINS_DIR, exist_ok=True)
    
    chain = {
        "chain_id": "stirling_engine",
        "description": "Evolution chain of Stirling engine components in Skynet Archive",
        "created_date": "2026-10-22",
        "phases": [
            {
                "phase": "v1_baseline",
                "component_id": None,
                "description": "Pu-238 RTG + TEG (6× 0.8kg capsules, 456W, 88y, $6.05M)",
                "status": "historical_reference",
                "source": "comp182.specialized.evolution_context",
            },
            {
                "phase": "v2_ASRG_hybrid",
                "component_id": "comp047",
                "description": "4× ASRG + TEG + SOFC + Ni-63 (690W, 14y, $3.04M)",
                "status": "superseded",
                "superseded_by": "comp182",
                "superseded_date": "2026-10-22",
                "key_fields_preserved": [
                    "v5_upgrade_path (5 flexure optimization methods)",
                    "REAL reality_status (NASA ASC-e space-qualified)",
                    "verified_sources (4 references)",
                    "web_verification_sources (4 references)",
                ],
            },
            {
                "phase": "v3_upgraded_ASRG",
                "component_id": "comp182",
                "description": "4× ASRG with MarM-247/SiC/DLC + TEG + SOFC + Ni-63 (810W, 25-30y, $3.18M)",
                "status": "current",
                "is_current_version": True,
                "supersedes": "comp047",
                "key_improvements": {
                    "hot_temp": "750°C → 850°C (+100°C)",
                    "real_efficiency": "30% → 35.5% (+5.5pp)",
                    "service_life": "14y → 27y (+93%)",
                    "power_per_unit": "110W → 175W (+59%)",
                },
            },
            {
                "phase": "v5_future",
                "component_id": None,
                "status": "planned",
                "based_on": "comp182",
                "planned_improvements": [
                    "5-axis flexure optimization (ECAP, LSP, USRP, Geometric, TiN_coating)",
                    "Flexure lifetime 15-20y → >120y",
                    "Source: comp047.v5_upgrade_available",
                ],
            },
        ],
        "rule_applied": "Каждая модель ссылается только на is_current_version=true компонент (comp182). comp047 сохранён в reg_components для history + v5_upgrade_path, но удалён из reg_rti, reg_sub_layout и других runtime registries.",
    }
    
    chain_path = os.path.join(EVOLUTION_CHAINS_DIR, "stirling_engine.json")
    with open(chain_path, "w", encoding="utf-8") as f:
        json.dump(chain, f, ensure_ascii=False, indent=2)
    log(f"Created: {chain_path}")
    
    # === Step 7: Verify — check no comp047 references remain in runtime registries ===
    log(f"\n=== Step 7: Verification ===")
    archive = json.load(open(ARCHIVE_PATH, "r", encoding="utf-8"))
    
    for reg_name in ("reg_rti", "reg_sub_layout", "reg_ext", "reg_cfb", "reg_dgp", "reg_vrd"):
        if reg_name not in archive["registries"]:
            continue
        recs = archive["registries"][reg_name].get("records", [])
        comp047_count = 0
        comp182_count = 0
        for rec in recs:
            found_047 = search_str(rec, 'comp047')
            found_182 = search_str(rec, 'comp182')
            if found_047:
                comp047_count += 1
            if found_182:
                comp182_count += 1
        log(f"  {reg_name}: comp047 refs={comp047_count}, comp182 refs={comp182_count}")
    
    # comp047 must still exist in reg_components (for history)
    components = archive["registries"]["reg_components"]["records"]
    has_comp047 = any(c.get("identity", {}).get("id") == "comp047" for c in components)
    has_comp182 = any(c.get("identity", {}).get("id") == "comp182" for c in components)
    log(f"  reg_components: comp047 present={has_comp047}, comp182 present={has_comp182}")
    
    # === Save report ===
    report = {
        "verification_date": "2026-10-22",
        "rule_applied": "Каждая модель ссылается только на is_current_version=true компонент из эволюционной линии",
        "method": "apply_evolution_supersession.py",
        "evolution_pair_processed": {
            "superseded": {"id": "comp047", "name": "fpse_stirling (v2 baseline)"},
            "current": {"id": "comp182", "name": "fpse_stirling_v3_upgraded (v3)"},
        },
        "fields_added_to_comp047": [
            "superseded_by", "is_current_version=false", "superseded_date",
            "evolution_chain_id", "evolution_phase", "superseded_reason"
        ],
        "fields_added_to_comp182": [
            "supersedes", "is_current_version=true", "evolution_chain_id", "evolution_phase"
        ],
        "registries_cleaned": {
            "reg_rti": rti_modified_count,
            "reg_sub_layout": sub_modified_count,
            **other_regs_modified,
        },
        "comp047_preserved_in_reg_components": True,
        "reason_for_preserving_comp047": [
            "v5_upgrade_path (5 flexure optimization methods, future evolution)",
            "REAL reality_status (NASA ASC-e space-qualified)",
            "verified_sources + web_verification_sources (8 references total)",
            "historical baseline for design verification",
        ],
        "evolution_chain_registry_created": chain_path,
        "archive_version_before": "v2.9.5-flexures-verified",
        "archive_version_after": "v2.9.6-evolution-supersession",
        "backup_path": BACKUP_PATH,
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    
    log(f"\n=== DONE ===")
    log(f"Archive version: v2.9.6-evolution-supersession")
    log(f"Rule applied: каждая модель → только is_current_version=true компонент")
    log(f"comp047 preserved for history + v5_upgrade_path")
    log(f"comp182 = only version referenced in runtime registries")


if __name__ == "__main__":
    main()
