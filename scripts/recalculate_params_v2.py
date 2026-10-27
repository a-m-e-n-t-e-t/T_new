#!/usr/bin/env python3
"""
recalculate_params_v2.py — ИСПРАВЛЕННЫЙ пересчёт параметров.

Проблема v1:
  - Суммировал component.mass_kg (которые None → 0)
  - НЕ использовал sub.mass_kg (РЕАЛЬНАЯ масса subsystem)
  - Добавлял supplement массы (не должны добавляться — supplement = альтернатива)
  - Результат: все модели = 55.9 kg (только от NextGen RTG supplement)

Исправление v2:
  1. Использовать sub.mass_kg как ОСНОВНОЙ источник массы subsystem
  2. Для replace — заменить массу на массу нового компонента (если есть)
  3. Для supplement — НЕ добавлять массу (альтернатива, не дополнение)
  4. Total model mass = sum(sub.mass_kg) или physical.total_mass
  5. Power — использовать sub-level power fields если есть
"""

import os, json, shutil, re
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[recalc-v2] {msg}", flush=True)


def parse_number(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        nums = re.findall(r'[\d.]+', val.replace(",", "."))
        return float(nums[0]) if nums else None
    return None


def recalculate_subsystem_v2(sub, integration_opps):
    """Recalculate one subsystem using sub.mass_kg as primary source."""
    if not isinstance(sub, dict):
        return 0, 0, 0, 0
    
    # 1. Use sub.mass_kg as PRIMARY mass (not sum of components)
    mass = parse_number(sub.get("mass_kg")) or 0.0
    
    # 2. Check for replace actions in this subsystem
    sub_name = sub.get("subsystem", "").lower()
    for opp in integration_opps:
        if opp.get("subsystem", "").lower() not in sub_name and sub_name not in opp.get("subsystem", "").lower():
            continue
        if opp.get("action") == "replace":
            # Find replacement mass from new component
            new_item = opp.get("new", "")
            new_mass = parse_number(opp.get("new_mass_kg"))
            if new_mass is not None:
                # Replace: subtract old, add new
                old_mass = parse_number(opp.get("old_mass_kg")) or 0
                mass = mass - old_mass + new_mass
    
    # 3. For supplement — DON'T add mass (supplement = alternative, not addition)
    # (Skip supplement mass changes)
    
    # 4. Power — check sub-level fields
    power = parse_number(sub.get("power_consumption_W") or sub.get("power_W")) or 0.0
    heat = parse_number(sub.get("heat_generation_W") or sub.get("heat_W")) or 0.0
    
    # 5. Component count
    comps = sub.get("components", [])
    comp_count = len(comps) if isinstance(comps, list) else 0
    
    # Update subsystem
    sub["total_mass_kg"] = round(mass, 2)
    sub["total_power_W"] = round(power, 2)
    sub["total_heat_W"] = round(heat, 2)
    sub["component_count"] = comp_count
    
    return mass, power, heat, comp_count


def recalculate_model_v2(sl_rec, archive):
    """Recalculate one model using sub.mass_kg and physical.total_mass."""
    identity = sl_rec.get("identity", {})
    model_id = identity.get("model_id") or identity.get("id", "?")
    
    subsystems = sl_rec.get("subsystem_layout", [])
    if not isinstance(subsystems, list):
        return None
    
    # Get integration opportunities for this model
    opps = sl_rec.get("integration_opportunities", [])
    
    model_mass = 0.0
    model_power = 0.0
    model_heat = 0.0
    total_components = 0
    
    for sub in subsystems:
        m, p, h, c = recalculate_subsystem_v2(sub, opps)
        model_mass += m
        model_power += p
        model_heat += h
        total_components += c
    
    # Check physical.total_mass (may be more accurate)
    phys = sl_rec.get("physical", {})
    phys_mass_str = phys.get("total_mass", "")
    phys_mass = parse_number(phys_mass_str)
    
    # Use physical.total_mass if available and seems more complete
    if phys_mass and phys_mass > model_mass:
        final_mass = phys_mass
        mass_source = "physical.total_mass"
    else:
        final_mass = model_mass
        mass_source = "sum(sub.mass_kg)"
    
    # Update model-level fields
    sl_rec["total_mass_kg"] = round(final_mass, 2)
    sl_rec["total_mass_source"] = mass_source
    sl_rec["total_power_W"] = round(model_power, 2)
    sl_rec["total_heat_W"] = round(model_heat, 2)
    sl_rec["total_component_count"] = total_components
    
    # Note about supplements
    supplemented = sl_rec.get("integration_supplemented_count", 0)
    sl_rec["supplement_note"] = (
        f"{supplemented} supplement components added as ALTERNATIVES (not counted in mass). "
        "Supplement = alternative technology, not additional hardware."
    )
    
    return {
        "model_id": model_id,
        "total_mass_kg": round(final_mass, 2),
        "mass_source": mass_source,
        "total_power_W": round(model_power, 2),
        "total_heat_W": round(model_heat, 2),
        "total_components": total_components,
        "subsystem_masses": [
            {"subsystem": sub.get("subsystem", "?"), "mass_kg": sub.get("total_mass_kg")}
            for sub in subsystems if isinstance(sub, dict)
        ],
    }


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    shutil.copy(ARCHIVE_PATH, ARCHIVE_PATH.replace('.json', '.pre_recalc_v2.bak.json'))
    
    sub_layouts = archive["registries"]["reg_sub_layout"]["records"]
    log(f"Models: {len(sub_layouts)}")
    
    results = []
    
    for sl in sub_layouts:
        r = recalculate_model_v2(sl, archive)
        if r:
            results.append(r)
    
    # Summary
    log(f"\n=== RECALCULATION v2 SUMMARY ===")
    log(f"Models recalculated: {len(results)}")
    
    masses = [r["total_mass_kg"] for r in results]
    powers = [r["total_power_W"] for r in results]
    comps = [r["total_components"] for r in results]
    
    log(f"Mass range: {min(masses):.2f} - {max(masses):.2f} kg")
    log(f"Average mass: {sum(masses)/len(masses):.2f} kg")
    log(f"Power range: {min(powers):.2f} - {max(powers):.2f} W")
    log(f"Average power: {sum(powers)/len(powers):.2f} W")
    log(f"Component count range: {min(comps)} - {max(comps)}")
    log(f"Average components: {sum(comps)/len(comps):.1f}")
    
    # Show top 10 by mass
    log(f"\n=== TOP 10 MODELS BY MASS ===")
    by_mass = sorted(results, key=lambda x: -x["total_mass_kg"])
    for r in by_mass[:10]:
        log(f"  {r['model_id']:25s} mass={r['total_mass_kg']:8.2f} kg  power={r['total_power_W']:8.2f} W  comps={r['total_components']}  src={r['mass_source']}")
    
    # Show T-800 specifically
    log(f"\n=== T-800 (baseline) ===")
    for r in results:
        if r["model_id"] == "T-800":
            log(f"  mass={r['total_mass_kg']} kg (source={r['mass_source']})")
            log(f"  power={r['total_power_W']} W, heat={r['total_heat_W']} W")
            log(f"  components={r['total_components']}")
            log(f"  Subsystem masses:")
            for sm in r["subsystem_masses"]:
                log(f"    {sm['subsystem']:20s} {sm['mass_kg']} kg")
            break
    
    # Save
    archive["archive_version"] = "v2.9.28-params-recalculated-v2"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["params_recalculated_v2"] = {
        "date": "2026-10-23",
        "method": "recalculate_params_v2.py",
        "fix": "Uses sub.mass_kg as primary source (not component.mass_kg which was None). Supplements NOT counted in mass (alternatives, not additions). physical.total_mass used when available.",
        "models_recalculated": len(results),
        "mass_range": f"{min(masses):.2f} - {max(masses):.2f} kg",
        "avg_mass": round(sum(masses)/len(masses), 2),
        "power_range": f"{min(powers):.2f} - {max(powers):.2f} W",
        "avg_power": round(sum(powers)/len(powers), 2),
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"\nArchive saved. Version: v2.9.28-params-recalculated-v2")
    log(f"Size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
