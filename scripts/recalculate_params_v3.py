#!/usr/bin/env python3
"""
recalculate_params_v3.py — Правильный пересчёт с учётом replaced AND supplemented.

REPLACE: delta_mass = new_mass - old_mass (старый заменён на новый)
SUPPLEMENT: delta_mass = +new_mass (новый компонент добавлен)

Алгоритм:
  1. base_mass = sub.mass_kg (базовая масса subsystem)
  2. Для каждого replaced компонента в этом subsystem:
     - Найти old_mass (из оригинального component в sub_layout)
     - Найти new_mass (из reg_components/technologies/materials по новому ID)
     - delta += new_mass - old_mass
  3. Для каждого supplemented компонента:
     - Найти new_mass (из reg_components/technologies/materials)
     - delta += new_mass
  4. total_mass = base_mass + delta
"""

import os, json, shutil, re
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[recalc-v3] {msg}", flush=True)


def parse_num(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        nums = re.findall(r'[\d.]+', val.replace(",", "."))
        return float(nums[0]) if nums else None
    return None


def find_mass_in_archive(item_str, archive):
    """Find mass for a component/technology/material by ID or name."""
    item_lower = item_str.lower()
    # Extract ID (e.g. "comp193" or "mat035" or "tec170")
    id_match = re.match(r'(comp|mat|tec)(\d+)', item_lower)
    
    if id_match:
        item_id = id_match.group(0)
        
        # Search components
        for c in archive["registries"]["reg_components"]["records"]:
            cid = c.get("identity", {}).get("id", "")
            if cid == item_id:
                mass = parse_num(c.get("defaults", {}).get("default_mass_kg_each"))
                power = None
                mat_str = c.get("defaults", {}).get("default_material_str", "")
                p = re.search(r'(\d+[.,]?\d*)\s*W', mat_str, re.IGNORECASE)
                if p:
                    power = float(p.group(1).replace(",", "."))
                return {"mass_kg": mass, "power_W": power, "source": f"component {cid}"}
        
        # Search technologies
        for t in archive["registries"]["technologies"]["records"]:
            if t.get("id") == item_id:
                return {"mass_kg": None, "power_W": parse_num(t.get("power_per_unit_W")),
                        "efficiency": parse_num(t.get("efficiency_pct")),
                        "source": f"technology {item_id}"}
        
        # Search materials
        for m in archive["registries"]["materials"]["records"]:
            if m.get("id") == item_id:
                return {"mass_kg": None, "density": parse_num(m.get("density_kg_m3")),
                        "source": f"material {item_id}"}
    
    # Try by name
    for c in archive["registries"]["reg_components"]["records"]:
        cname = c.get("identity", {}).get("name", "").lower()
        if item_lower.split()[0] in cname or cname in item_lower:
            mass = parse_num(c.get("defaults", {}).get("default_mass_kg_each"))
            return {"mass_kg": mass, "power_W": None, "source": f"component by name"}
    
    return {"mass_kg": None, "power_W": None, "source": "not found"}


def recalculate_model_v3(sl_rec, archive):
    """Recalculate with replace+supplement deltas."""
    identity = sl_rec.get("identity", {})
    model_id = identity.get("model_id") or identity.get("id", "?")
    
    subsystems = sl_rec.get("subsystem_layout", [])
    if not isinstance(subsystems, list):
        return None
    
    opps = sl_rec.get("integration_opportunities", [])
    
    # Group opportunities by subsystem
    opps_by_subsystem = {}
    for opp in opps:
        sub_name = opp.get("subsystem", "").lower()
        if sub_name not in opps_by_subsystem:
            opps_by_subsystem[sub_name] = []
        opps_by_subsystem[sub_name].append(opp)
    
    model_mass = 0.0
    model_power = 0.0
    model_heat = 0.0
    total_components = 0
    total_replaced = 0
    total_supplemented = 0
    total_mass_delta = 0.0
    total_power_delta = 0.0
    subsystem_details = []
    
    for sub in subsystems:
        if not isinstance(sub, dict):
            continue
        
        sub_name = sub.get("subsystem", "").lower()
        base_mass = parse_num(sub.get("mass_kg")) or 0.0
        base_power = parse_num(sub.get("power_consumption_W") or sub.get("power_W")) or 0.0
        base_heat = parse_num(sub.get("heat_generation_W") or sub.get("heat_W")) or 0.0
        
        comps = sub.get("components", [])
        comp_count = len(comps) if isinstance(comps, list) else 0
        
        # Apply deltas from integration opportunities
        sub_mass_delta = 0.0
        sub_power_delta = 0.0
        sub_replaced = 0
        sub_supplemented = 0
        
        # Find matching opportunities for this subsystem
        for opp_sub_name, opp_list in opps_by_subsystem.items():
            if opp_sub_name not in sub_name and sub_name not in opp_sub_name:
                continue
            
            for opp in opp_list:
                action = opp.get("action", "")
                new_item = opp.get("new", "")
                
                # Find new item params
                new_params = find_mass_in_archive(new_item, archive)
                new_mass = new_params.get("mass_kg") or 0.0
                new_power = new_params.get("power_W") or 0.0
                
                if action == "replace":
                    # Replace: delta = new - old
                    # Try to find old mass from the component being replaced
                    old_comp_name = opp.get("current_component", "")
                    old_mass = 0.0
                    # Search in components for old mass
                    for comp in comps:
                        if isinstance(comp, dict):
                            comp_name = comp.get("name", "").lower()
                            if old_comp_name.lower() in comp_name:
                                old_mass = parse_num(comp.get("mass_kg")) or 0.0
                                break
                    
                    sub_mass_delta += new_mass - old_mass
                    sub_power_delta += new_power
                    sub_replaced += 1
                    
                elif action == "supplement":
                    # Supplement: delta = +new (new component added)
                    sub_mass_delta += new_mass
                    sub_power_delta += new_power
                    sub_supplemented += 1
            
            break  # Found matching subsystem
        
        # Calculate final
        final_mass = base_mass + sub_mass_delta
        final_power = base_power + sub_power_delta
        final_heat = base_heat
        
        # Update subsystem
        sub["total_mass_kg"] = round(final_mass, 2)
        sub["total_power_W"] = round(final_power, 2)
        sub["total_heat_W"] = round(final_heat, 2)
        sub["base_mass_kg"] = round(base_mass, 2)
        sub["mass_delta_from_integration"] = round(sub_mass_delta, 2)
        sub["power_delta_from_integration"] = round(sub_power_delta, 2)
        sub["replaced_count"] = sub_replaced
        sub["supplemented_count"] = sub_supplemented
        sub["component_count"] = comp_count
        
        model_mass += final_mass
        model_power += final_power
        model_heat += final_heat
        total_components += comp_count
        total_replaced += sub_replaced
        total_supplemented += sub_supplemented
        total_mass_delta += sub_mass_delta
        total_power_delta += sub_power_delta
        
        subsystem_details.append({
            "subsystem": sub.get("subsystem"),
            "base_mass": round(base_mass, 2),
            "delta": round(sub_mass_delta, 2),
            "final_mass": round(final_mass, 2),
            "replaced": sub_replaced,
            "supplemented": sub_supplemented,
        })
    
    # Check physical.total_mass
    phys = sl_rec.get("physical", {})
    phys_mass = parse_num(phys.get("total_mass"))
    
    # Use physical if available and reasonable
    if phys_mass and 10 < phys_mass < 100000:
        final_model_mass = phys_mass + total_mass_delta
        mass_source = f"physical.total_mass ({phys_mass}) + delta ({total_mass_delta})"
    else:
        final_model_mass = model_mass
        mass_source = "sum(sub.mass_kg + deltas)"
    
    sl_rec["total_mass_kg"] = round(final_model_mass, 2)
    sl_rec["total_mass_source"] = mass_source
    sl_rec["total_power_W"] = round(model_power, 2)
    sl_rec["total_heat_W"] = round(model_heat, 2)
    sl_rec["total_component_count"] = total_components
    sl_rec["total_replaced"] = total_replaced
    sl_rec["total_supplemented"] = total_supplemented
    sl_rec["total_mass_delta"] = round(total_mass_delta, 2)
    sl_rec["total_power_delta"] = round(total_power_delta, 2)
    
    return {
        "model_id": model_id,
        "total_mass_kg": round(final_model_mass, 2),
        "mass_source": mass_source,
        "total_power_W": round(model_power, 2),
        "base_mass": round(model_mass - total_mass_delta, 2),
        "mass_delta": round(total_mass_delta, 2),
        "replaced": total_replaced,
        "supplemented": total_supplemented,
        "subsystems": subsystem_details,
    }


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    shutil.copy(ARCHIVE_PATH, ARCHIVE_PATH.replace('.json', '.pre_recalc_v3.bak.json'))
    
    sub_layouts = archive["registries"]["reg_sub_layout"]["records"]
    log(f"Models: {len(sub_layouts)}")
    
    results = []
    for sl in sub_layouts:
        r = recalculate_model_v3(sl, archive)
        if r:
            results.append(r)
    
    log(f"\n=== RECALCULATION v3 SUMMARY ===")
    log(f"Models: {len(results)}")
    
    masses = [r["total_mass_kg"] for r in results]
    powers = [r["total_power_W"] for r in results]
    deltas = [r["mass_delta"] for r in results]
    
    log(f"Mass range: {min(masses):.2f} - {max(masses):.2f} kg")
    log(f"Avg mass: {sum(masses)/len(masses):.2f} kg")
    log(f"Mass delta range: {min(deltas):.2f} - {max(deltas):.2f} kg")
    log(f"Avg delta: {sum(deltas)/len(deltas):.2f} kg")
    log(f"Power range: {min(powers):.2f} - {max(powers):.2f} W")
    log(f"Avg power: {sum(powers)/len(powers):.2f} W")
    
    total_replaced = sum(r["replaced"] for r in results)
    total_supplemented = sum(r["supplemented"] for r in results)
    log(f"Total replaced: {total_replaced}")
    log(f"Total supplemented: {total_supplemented}")
    
    log(f"\n=== T-800 (baseline) ===")
    for r in results:
        if r["model_id"] == "T-800":
            log(f"  base_mass={r['base_mass']} kg, delta={r['mass_delta']} kg, final={r['total_mass_kg']} kg")
            log(f"  power={r['total_power_W']} W, replaced={r['replaced']}, supplemented={r['supplemented']}")
            log(f"  source={r['mass_source']}")
            log(f"  Subsystems:")
            for s in r["subsystems"]:
                log(f"    {s['subsystem']:20s} base={s['base_mass']:8.2f} delta={s['delta']:8.2f} final={s['final_mass']:8.2f} (R={s['replaced']} S={s['supplemented']})")
            break
    
    log(f"\n=== TOP 10 BY MASS ===")
    for r in sorted(results, key=lambda x: -x["total_mass_kg"])[:10]:
        log(f"  {r['model_id']:25s} mass={r['total_mass_kg']:10.2f} kg delta={r['mass_delta']:8.2f} R={r['replaced']} S={r['supplemented']}")
    
    archive["archive_version"] = "v2.9.29-params-recalculated-v3"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["params_recalculated_v3"] = {
        "date": "2026-10-23",
        "method": "recalculate_params_v3.py",
        "fix": "REPLACE: delta=new-old, SUPPLEMENT: delta=+new. Both affect mass.",
        "total_replaced": total_replaced,
        "total_supplemented": total_supplemented,
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"\nSaved. Version: v2.9.29-params-recalculated-v3")
    log(f"Size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
