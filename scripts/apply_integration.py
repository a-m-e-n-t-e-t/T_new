#!/usr/bin/env python3
"""
apply_integration.py — Применить все 1483 integration opportunities к архиву.

Для каждой модели:
  - replace: заменить текущий компонент на новый в subsystem_layout
  - supplement: добавить новый компонент к существующему
  - Просчитать обновлённые параметры (mass, power)
"""

import os, json, shutil, re
from collections import Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[apply-int] {msg}", flush=True)


def get_component_params(comp_id_or_name, archive):
    """Get mass and power for a component/technology/material from archive."""
    # Try components
    for c in archive["registries"]["reg_components"]["records"]:
        ident = c.get("identity", {})
        if comp_id_or_name.split()[0] in [ident.get("id", ""), ident.get("name", "")]:
            mass = c.get("defaults", {}).get("default_mass_kg_each")
            if isinstance(mass, str):
                nums = re.findall(r'[\d.]+', mass.replace(",", "."))
                mass = float(nums[0]) if nums else None
            power = None
            mat_str = c.get("defaults", {}).get("default_material_str", "")
            pm = re.search(r'(\d+[.,]?\d*)\s*W', mat_str, re.IGNORECASE)
            if pm:
                power = float(pm.group(1).replace(",", "."))
            return {"mass_kg": mass, "power_W": power, "type": "component"}
    
    # Try technologies
    for t in archive["registries"]["technologies"]["records"]:
        if comp_id_or_name.split()[0] in [t.get("id", ""), t.get("name", "")]:
            return {
                "mass_kg": None,
                "power_W": t.get("power_per_unit_W"),
                "efficiency_pct": t.get("efficiency_pct"),
                "type": "technology",
            }
    
    # Try materials
    for m in archive["registries"]["materials"]["records"]:
        if comp_id_or_name.split()[0] in [m.get("id", ""), m.get("name", "")]:
            return {
                "mass_kg": None,
                "density_kg_m3": m.get("density_kg_m3"),
                "type": "material",
            }
    
    return {"mass_kg": None, "power_W": None, "type": "unknown"}


def apply_integration_to_model(sl_rec, archive):
    """Apply integration opportunities to one model's sub_layout."""
    opps = sl_rec.get("integration_opportunities", [])
    if not opps:
        return 0, 0, 0
    
    subsystems = sl_rec.get("subsystem_layout", [])
    if not isinstance(subsystems, list):
        return 0, 0, 0
    
    applied_replace = 0
    applied_supplement = 0
    total_mass_delta = 0.0
    
    for opp in opps:
        action = opp.get("action", "")
        new_item = opp.get("new", "")
        current_comp = opp.get("current_component", "")
        subsystem_name = opp.get("subsystem", "")
        reason = opp.get("reason", "")
        
        # Find the subsystem in subsystem_layout
        for sub in subsystems:
            if not isinstance(sub, dict):
                continue
            sub_name = sub.get("subsystem", "").lower()
            if subsystem_name not in sub_name and sub_name not in subsystem_name:
                continue
            
            comps = sub.get("components", [])
            if not isinstance(comps, list):
                continue
            
            # Get params for new item
            params = get_component_params(new_item, archive)
            
            if action == "replace":
                # Find and replace matching component
                for i, comp in enumerate(comps):
                    comp_name = comp.get("name", "") if isinstance(comp, dict) else str(comp)
                    if opp["match_component"].lower() in comp_name.lower() if hasattr(opp, 'match_component') else current_comp.lower() in comp_name.lower():
                        old_mass = comp.get("mass_kg") if isinstance(comp, dict) else None
                        new_comp = {
                            "name": new_item,
                            "replaced_from": comp_name,
                            "mass_kg": params.get("mass_kg"),
                            "power_W": params.get("power_W"),
                            "integration_reason": reason,
                            "integration_date": "2026-10-23",
                        }
                        comps[i] = new_comp
                        applied_replace += 1
                        if old_mass and params.get("mass_kg"):
                            total_mass_delta += params["mass_kg"] - old_mass
                        break
            elif action == "supplement":
                # Add new component to the list
                new_comp = {
                    "name": new_item,
                    "supplements": current_comp,
                    "mass_kg": params.get("mass_kg"),
                    "power_W": params.get("power_W"),
                    "integration_reason": reason,
                    "integration_date": "2026-10-23",
                }
                comps.append(new_comp)
                applied_supplement += 1
                if params.get("mass_kg"):
                    total_mass_delta += params["mass_kg"]
            
            break  # Found matching subsystem
    
    # Recalculate total_mass_kg
    total_mass = 0.0
    for sub in subsystems:
        if not isinstance(sub, dict):
            continue
        sub_mass = sub.get("total_mass_kg") or sub.get("mass_kg") or 0
        if isinstance(sub_mass, str):
            nums = re.findall(r'[\d.]+', sub_mass.replace(",", "."))
            sub_mass = float(nums[0]) if nums else 0
        total_mass += sub_mass
    
    sl_rec["total_mass_kg_after_integration"] = round(total_mass + total_mass_delta, 2)
    sl_rec["mass_delta_from_integration"] = round(total_mass_delta, 2)
    sl_rec["integration_applied"] = True
    sl_rec["integration_applied_date"] = "2026-10-23"
    sl_rec["integration_replaced_count"] = applied_replace
    sl_rec["integration_supplemented_count"] = applied_supplement
    
    return applied_replace, applied_supplement, total_mass_delta


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    shutil.copy(ARCHIVE_PATH, ARCHIVE_PATH.replace('.json', '.pre_apply_integration.bak.json'))
    
    sub_layouts = archive["registries"]["reg_sub_layout"]["records"]
    log(f"Models: {len(sub_layouts)}")
    
    total_replace = 0
    total_supplement = 0
    total_mass_delta = 0.0
    models_updated = 0
    
    for sl in sub_layouts:
        r, s, md = apply_integration_to_model(sl, archive)
        if r + s > 0:
            models_updated += 1
            total_replace += r
            total_supplement += s
            total_mass_delta += md
    
    log(f"\n=== INTEGRATION RESULTS ===")
    log(f"Models updated: {models_updated}/{len(sub_layouts)}")
    log(f"Components replaced: {total_replace}")
    log(f"Components supplemented: {total_supplement}")
    log(f"Total mass delta: {total_mass_delta:.2f} kg")
    log(f"Total actions: {total_replace + total_supplement}")
    
    # Update archive version
    archive["archive_version"] = "v2.9.26-integration-applied"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["integration_applied"] = {
        "date": "2026-10-23",
        "method": "apply_integration.py",
        "models_updated": models_updated,
        "components_replaced": total_replace,
        "components_supplemented": total_supplement,
        "total_mass_delta_kg": round(total_mass_delta, 2),
        "total_actions": total_replace + total_supplement,
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Archive saved. Version: v2.9.26-integration-applied")
    log(f"Size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
