#!/usr/bin/env python3
"""
recalculate_params.py — Пересчитать все параметры компонентов и моделей
после интеграции.

Для каждой модели (167):
  1. Пройти по всем subsystems в subsystem_layout
  2. Для каждого subsystem — пройти по всем components (включая новые из integration)
  3. Извлечь mass_kg, power_W, heat_W из каждого component
  4. Просуммировать для каждого subsystem → total_mass_kg, total_power_W
  5. Просуммировать для модели → total_mass_kg, total_power_W, total_heat_W
  6. Обновить поля в sub_layout record
"""

import os, json, shutil, re
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[recalc] {msg}", flush=True)


def parse_number(val):
    """Extract a float from string or return the number."""
    if val is None:
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        nums = re.findall(r'[\d.]+', val.replace(",", "."))
        return float(nums[0]) if nums else 0.0
    return 0.0


def extract_component_params(comp):
    """Extract mass_kg, power_W, heat_W from a component dict or string."""
    if isinstance(comp, str):
        # Try to extract numbers from string
        mass = 0.0
        power = 0.0
        heat = 0.0
        # Mass: "0.5kg", "1.3 kg"
        m = re.search(r'(\d+[.,]?\d*)\s*kg', comp, re.IGNORECASE)
        if m:
            mass = float(m.group(1).replace(",", "."))
        # Power: "110W", "175 W"
        p = re.search(r'(\d+[.,]?\d*)\s*W', comp, re.IGNORECASE)
        if p:
            power = float(p.group(1).replace(",", "."))
        return {"mass_kg": mass, "power_W": power, "heat_W": 0.0}
    
    if not isinstance(comp, dict):
        return {"mass_kg": 0.0, "power_W": 0.0, "heat_W": 0.0}
    
    mass = parse_number(comp.get("mass_kg"))
    power = parse_number(comp.get("power_W") or comp.get("power_consumption_W"))
    heat = parse_number(comp.get("heat_W") or comp.get("heat_generation_W"))
    
    # If no mass, try to extract from material_str
    if mass == 0.0:
        mat_str = comp.get("default_material_str", "") or comp.get("material", "")
        if mat_str:
            m = re.search(r'(\d+[.,]?\d*)\s*kg', mat_str, re.IGNORECASE)
            if m:
                mass = float(m.group(1).replace(",", "."))
    
    # If no power, try from material_str
    if power == 0.0:
        mat_str = comp.get("default_material_str", "") or comp.get("material", "")
        if mat_str:
            p = re.search(r'(\d+[.,]?\d*)\s*W', mat_str, re.IGNORECASE)
            if p:
                power = float(p.group(1).replace(",", "."))
    
    return {"mass_kg": mass, "power_W": power, "heat_W": heat}


def recalculate_subsystem(sub):
    """Recalculate one subsystem's totals from its components."""
    if not isinstance(sub, dict):
        return 0, 0, 0, 0
    
    comps = sub.get("components", [])
    if not isinstance(comps, list):
        return 0, 0, 0, 0
    
    total_mass = 0.0
    total_power = 0.0
    total_heat = 0.0
    component_count = 0
    
    for comp in comps:
        params = extract_component_params(comp)
        total_mass += params["mass_kg"]
        total_power += params["power_W"]
        total_heat += params["heat_W"]
        component_count += 1
    
    # Update subsystem record
    sub["total_mass_kg"] = round(total_mass, 2)
    sub["total_power_W"] = round(total_power, 2)
    sub["total_heat_W"] = round(total_heat, 2)
    sub["component_count"] = component_count
    
    return total_mass, total_power, total_heat, component_count


def recalculate_model(sl_rec):
    """Recalculate one model's totals from its subsystems."""
    subsystems = sl_rec.get("subsystem_layout", [])
    if not isinstance(subsystems, list):
        return
    
    model_mass = 0.0
    model_power = 0.0
    model_heat = 0.0
    total_components = 0
    
    for sub in subsystems:
        m, p, h, c = recalculate_subsystem(sub)
        model_mass += m
        model_power += p
        model_heat += h
        total_components += c
    
    # Update model-level fields
    sl_rec["total_mass_kg"] = round(model_mass, 2)
    sl_rec["total_power_W"] = round(model_power, 2)
    sl_rec["total_heat_W"] = round(model_heat, 2)
    sl_rec["total_component_count"] = total_components
    
    # Count integration components
    replaced = sl_rec.get("integration_replaced_count", 0)
    supplemented = sl_rec.get("integration_supplemented_count", 0)
    
    return {
        "model_mass": round(model_mass, 2),
        "model_power": round(model_power, 2),
        "model_heat": round(model_heat, 2),
        "total_components": total_components,
        "replaced": replaced,
        "supplemented": supplemented,
    }


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    shutil.copy(ARCHIVE_PATH, ARCHIVE_PATH.replace('.json', '.pre_recalc.bak.json'))
    
    sub_layouts = archive["registries"]["reg_sub_layout"]["records"]
    log(f"Models: {len(sub_layouts)}")
    
    results = []
    
    for sl in sub_layouts:
        identity = sl.get("identity", {})
        model_id = identity.get("model_id") or identity.get("id", "?")
        
        r = recalculate_model(sl)
        if r:
            r["model_id"] = model_id
            results.append(r)
    
    # Summary
    log(f"\n=== RECALCULATION SUMMARY ===")
    log(f"Models recalculated: {len(results)}")
    
    masses = [r["model_mass"] for r in results]
    powers = [r["model_power"] for r in results]
    comps = [r["total_components"] for r in results]
    
    log(f"Mass range: {min(masses):.2f} - {max(masses):.2f} kg")
    log(f"Average mass: {sum(masses)/len(masses):.2f} kg")
    log(f"Power range: {min(powers):.2f} - {max(powers):.2f} W")
    log(f"Average power: {sum(powers)/len(powers):.2f} W")
    log(f"Component count range: {min(comps)} - {max(comps)}")
    log(f"Average components: {sum(comps)/len(comps):.1f}")
    
    # Show top 10 by mass
    log(f"\n=== TOP 10 MODELS BY MASS ===")
    by_mass = sorted(results, key=lambda x: -x["model_mass"])
    for r in by_mass[:10]:
        log(f"  {r['model_id']:25s} mass={r['model_mass']:8.2f} kg  power={r['model_power']:8.2f} W  comps={r['total_components']}")
    
    # Show top 10 by components
    log(f"\n=== TOP 10 MODELS BY COMPONENT COUNT ===")
    by_comps = sorted(results, key=lambda x: -x["total_components"])
    for r in by_comps[:10]:
        log(f"  {r['model_id']:25s} comps={r['total_components']:4d}  mass={r['model_mass']:8.2f} kg  power={r['model_power']:8.2f} W")
    
    # Show T-800 specifically
    log(f"\n=== T-800 (baseline) ===")
    for r in results:
        if r["model_id"] == "T-800":
            log(f"  mass={r['model_mass']} kg, power={r['model_power']} W, heat={r['model_heat']} W")
            log(f"  components={r['total_components']}, replaced={r['replaced']}, supplemented={r['supplemented']}")
            break
    
    # Save
    archive["archive_version"] = "v2.9.27-params-recalculated"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["params_recalculated"] = {
        "date": "2026-10-23",
        "method": "recalculate_params.py",
        "models_recalculated": len(results),
        "mass_range": f"{min(masses):.2f} - {max(masses):.2f} kg",
        "avg_mass": round(sum(masses)/len(masses), 2),
        "power_range": f"{min(powers):.2f} - {max(powers):.2f} W",
        "avg_power": round(sum(powers)/len(powers), 2),
        "component_range": f"{min(comps)} - {max(comps)}",
        "avg_components": round(sum(comps)/len(comps), 1),
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"\nArchive saved. Version: v2.9.27-params-recalculated")
    log(f"Size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
