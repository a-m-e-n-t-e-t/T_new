#!/usr/bin/env python3
"""
analyze_and_integrate.py — Проанализировать все компоненты/материалы/технологии,
принять решения о интеграции в модели, просчитать параметры.

Для каждой модели (167):
1. Найти текущие компоненты (reg_sub_layout subsystems → components[])
2. Найти технологии/материалы которые могут заменить или дополнить текущие
3. Просчитать параметры: total_mass_kg, total_power_W, total_heat_W
4. Принять решение: integrate/replace/keep
"""

import os, json, shutil, re
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
OUTPUT_REPORT = "/home/z/my-project/download/integration_analysis.json"

def log(msg): print(f"[integrate] {msg}", flush=True)

# Integration rules — which new technologies/components replace old ones
INTEGRATION_RULES = {
    # Sensors
    "FLIR Boson 1024": {"replace_with": "comp191 FLIR NYX", "reason": "Long-range cooled MWIR, better range"},
    "EVK4": {"replace_with": "comp194 Prophesee GenX320", "reason": "320x320 BSI, <10mW, >10k fps"},
    "HG9900": {"replace_with": "comp196 NG SIENS", "reason": "Cold atom IMU, x100 stability"},
    # Weapons
    "Avesta USPL": {"replace_with": "comp200 Active Fiber Systems", "reason": "1 mJ 30 fs 1 kW avg"},
    "Leonardo DRS QCL": {"replace_with": "tec188 QCL Princeton", "reason": "5+ W CW RT cascaded"},
    "ЭМИ Marx": {"replace_with": "comp202 Lockheed HPM", "reason": "Compact HPM weapon"},
    # Armor
    "W-Ni-Fe": {"supplement_with": "mat033 Tungsten-polymer", "reason": "-20% mass for same shielding"},
    # Sealing
    "PCTFE+MoS2": {"replace_with": "mat036 Kalrez 7090", "reason": "+50% service life"},
    # Isotopes
    "Ni-63": {"replace_with": "mat035 C-14 Bristol Diamond", "reason": "T½ 5730y vs 100y"},
    "Po-210": {"supplement_with": "mat124 Ac-227", "reason": "Longer duration (21.8y vs 138d)"},
    # Converters
    "LHP": {"replace_with": "tec191 Two-phase microchannel", "reason": "100-600 W/m·K, -30% contact resistance"},
    # Communication
    "Anokiwave 28 GHz": {"replace_with": "tec193 Raytheon GaN-on-SiC", "reason": "100+ GHz, x3 range"},
}


def analyze_model_sublayout(sub_layout_rec):
    """Analyze one model's sub_layout — extract components, calculate params."""
    identity = sub_layout_rec.get("identity", {})
    model_id = identity.get("model_id") or identity.get("id", "?")
    
    subsystems = sub_layout_rec.get("subsystem_layout", [])
    if not isinstance(subsystems, list):
        return None
    
    total_mass = 0.0
    total_power = 0.0
    total_heat = 0.0
    component_count = 0
    components_by_subsystem = defaultdict(list)
    
    for sub in subsystems:
        if not isinstance(sub, dict):
            continue
        subsys_name = sub.get("subsystem", "unknown")
        sub_mass = sub.get("total_mass_kg") or sub.get("mass_kg") or 0
        sub_power = sub.get("power_consumption_W") or sub.get("power_W") or 0
        sub_heat = sub.get("heat_generation_W") or 0
        
        # Try to parse mass/power if they're strings
        if isinstance(sub_mass, str):
            nums = re.findall(r'[\d.]+', sub_mass.replace(",", "."))
            sub_mass = float(nums[0]) if nums else 0
        if isinstance(sub_power, str):
            nums = re.findall(r'[\d.]+', sub_power.replace(",", "."))
            sub_power = float(nums[0]) if nums else 0
        if isinstance(sub_heat, str):
            nums = re.findall(r'[\d.]+', sub_heat.replace(",", "."))
            sub_heat = float(nums[0]) if nums else 0
        
        total_mass += sub_mass
        total_power += sub_power
        total_heat += sub_heat
        
        comps = sub.get("components", [])
        component_count += len(comps) if isinstance(comps, list) else 0
        
        for comp in comps:
            if isinstance(comp, dict):
                components_by_subsystem[subsys_name].append({
                    "name": comp.get("name", "?"),
                    "mass_kg": comp.get("mass_kg"),
                })
            elif isinstance(comp, str):
                components_by_subsystem[subsys_name].append({"name": comp, "mass_kg": None})
    
    return {
        "model_id": model_id,
        "subsystem_count": len(subsystems),
        "component_count": component_count,
        "total_mass_kg": round(total_mass, 2),
        "total_power_W": round(total_power, 2),
        "total_heat_W": round(total_heat, 2),
        "components_by_subsystem": dict(components_by_subsystem),
    }


def find_integration_opportunities(model_data, all_techs, all_materials):
    """Find technologies/materials that could replace or supplement current components."""
    opportunities = []
    
    # Check each component name against integration rules
    for subsys, comps in model_data.get("components_by_subsystem", {}).items():
        for comp in comps:
            comp_name = comp.get("name", "")
            for old_name, rule in INTEGRATION_RULES.items():
                if old_name.lower() in comp_name.lower():
                    opportunities.append({
                        "current": comp_name,
                        "subsystem": subsys,
                        "action": "replace" if "replace_with" in rule else "supplement",
                        "new": rule.get("replace_with") or rule.get("supplement_with"),
                        "reason": rule.get("reason"),
                    })
    
    return opportunities


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    materials = archive["registries"]["materials"]["records"]
    technologies = archive["registries"]["technologies"]["records"]
    components = archive["registries"]["reg_components"]["records"]
    sub_layouts = archive["registries"]["reg_sub_layout"]["records"]
    
    log(f"Materials: {len(materials)}")
    log(f"Technologies: {len(technologies)}")
    log(f"Components: {len(components)}")
    log(f"Models (sub_layouts): {len(sub_layouts)}")
    
    # === 1. Analyze each model ===
    log(f"\n=== Analyzing {len(sub_layouts)} models ===")
    
    results = []
    models_with_mass = 0
    models_with_power = 0
    models_with_components = 0
    total_integration_opportunities = 0
    
    for sl in sub_layouts:
        model_data = analyze_model_sublayout(sl)
        if not model_data:
            continue
        
        # Find integration opportunities
        opps = find_integration_opportunities(model_data, technologies, materials)
        model_data["integration_opportunities"] = opps
        total_integration_opportunities += len(opps)
        
        if model_data["total_mass_kg"] > 0:
            models_with_mass += 1
        if model_data["total_power_W"] > 0:
            models_with_power += 1
        if model_data["component_count"] > 0:
            models_with_components += 1
        
        results.append(model_data)
    
    log(f"\n=== ANALYSIS SUMMARY ===")
    log(f"Models analyzed: {len(results)}")
    log(f"Models with mass data: {models_with_mass}/{len(results)}")
    log(f"Models with power data: {models_with_power}/{len(results)}")
    log(f"Models with components: {models_with_components}/{len(results)}")
    log(f"Total integration opportunities: {total_integration_opportunities}")
    
    # === 2. Show sample models ===
    log(f"\n=== SAMPLE MODELS (first 10 with most components) ===")
    sorted_results = sorted(results, key=lambda x: -x["component_count"])
    for r in sorted_results[:10]:
        log(f"\n  Model: {r['model_id']}")
        log(f"    Subsystems: {r['subsystem_count']}")
        log(f"    Components: {r['component_count']}")
        log(f"    Total mass: {r['total_mass_kg']} kg")
        log(f"    Total power: {r['total_power_W']} W")
        log(f"    Total heat: {r['total_heat_W']} W")
        log(f"    Integration opportunities: {len(r['integration_opportunities'])}")
        for opp in r['integration_opportunities'][:3]:
            log(f"      {opp['current']} → {opp['action']}: {opp['new']} ({opp['reason']})")
    
    # === 3. Integration decisions ===
    log(f"\n=== INTEGRATION DECISIONS ===")
    
    # Group opportunities by action type
    replace_count = 0
    supplement_count = 0
    unique_replacements = set()
    
    for r in results:
        for opp in r["integration_opportunities"]:
            if opp["action"] == "replace":
                replace_count += 1
                unique_replacements.add(opp["new"])
            else:
                supplement_count += 1
    
    log(f"  Replace actions: {replace_count}")
    log(f"  Supplement actions: {supplement_count}")
    log(f"  Unique new technologies/components for replacement: {len(unique_replacements)}")
    for u in sorted(unique_replacements):
        log(f"    {u}")
    
    # === 4. Component parameter calculation ===
    log(f"\n=== COMPONENT PARAMETER CALCULATION ===")
    
    # For each component in reg_components — calculate derived parameters
    comp_params = []
    for c in components:
        ident = c.get("identity", {})
        defaults = c.get("defaults", {})
        classification = c.get("classification", {})
        
        mass = defaults.get("default_mass_kg_each")
        if isinstance(mass, str):
            nums = re.findall(r'[\d.]+', mass.replace(",", "."))
            mass = float(nums[0]) if nums else None
        
        material_str = defaults.get("default_material_str", "")
        dims = defaults.get("default_dims_mm", "")
        instance_count = defaults.get("instance_count", 1)
        
        # Calculate total mass
        total_mass = mass * instance_count if mass and isinstance(mass, (int, float)) else None
        
        # Extract power from material_str or description
        power = None
        power_match = re.search(r'(\d+[.,]?\d*)\s*W', material_str, re.IGNORECASE)
        if power_match:
            power = float(power_match.group(1).replace(",", "."))
        
        comp_params.append({
            "id": ident.get("id"),
            "name": ident.get("name"),
            "subsystem": ident.get("subsystem_type"),
            "mass_each_kg": mass,
            "instance_count": instance_count,
            "total_mass_kg": total_mass,
            "power_W": power,
            "dims_mm": dims[:80],
            "material": material_str[:80],
            "confidence": classification.get("confidence_score"),
            "reality": classification.get("reality_status"),
        })
    
    # Stats
    with_mass = sum(1 for c in comp_params if c["mass_each_kg"])
    with_power = sum(1 for c in comp_params if c["power_W"])
    with_dims = sum(1 for c in comp_params if c["dims_mm"])
    
    log(f"  Total components: {len(comp_params)}")
    log(f"  With mass data: {with_mass}")
    log(f"  With power data: {with_power}")
    log(f"  With dimensions: {with_dims}")
    
    # Show components without params
    no_params = [c for c in comp_params if not c["mass_each_kg"] and not c["power_W"]]
    log(f"  Without mass AND power: {len(no_params)}")
    for c in no_params[:10]:
        log(f"    {c['id']} {c['name'][:40]} (subsys={c['subsystem']})")
    
    # === 5. Save report ===
    log(f"\n=== SAVING REPORT ===")
    report = {
        "analysis_date": "2026-10-23",
        "method": "analyze_and_integrate.py",
        "summary": {
            "materials": len(materials),
            "technologies": len(technologies),
            "components": len(components),
            "models": len(sub_layouts),
            "models_analyzed": len(results),
            "models_with_mass": models_with_mass,
            "models_with_power": models_with_power,
            "models_with_components": models_with_components,
            "total_integration_opportunities": total_integration_opportunities,
            "replace_actions": replace_count,
            "supplement_actions": supplement_count,
            "unique_replacement_technologies": len(unique_replacements),
        },
        "integration_rules": INTEGRATION_RULES,
        "sample_models": [
            {
                "model_id": r["model_id"],
                "subsystem_count": r["subsystem_count"],
                "component_count": r["component_count"],
                "total_mass_kg": r["total_mass_kg"],
                "total_power_W": r["total_power_W"],
                "total_heat_W": r["total_heat_W"],
                "integration_opportunities_count": len(r["integration_opportunities"]),
                "opportunities": r["integration_opportunities"][:5],
            }
            for r in sorted_results[:20]
        ],
        "component_params_summary": {
            "total": len(comp_params),
            "with_mass": with_mass,
            "with_power": with_power,
            "with_dims": with_dims,
            "without_params": len(no_params),
        },
        "recommendations": [
            "Replace FLIR Boson 1024 → FLIR NYX (comp191) in all models with sensors",
            "Replace EVK4 → Prophesee GenX320 (comp194) for event-based sensing",
            "Replace HG9900 → NG SIENS (comp196) for x100 IMU stability",
            "Replace Avesta USPL → Active Fiber Systems (comp200) for ultra-short pulse",
            "Replace ЭМИ Marx → Lockheed HPM (comp202) for compact microwave weapon",
            "Supplement W-Ni-Fe → Tungsten-polymer (mat033) for -20% mass armor",
            "Replace PCTFE+MoS2 → Kalrez 7090 (mat036) for +50% seal life",
            "Replace Ni-63 → C-14 Bristol Diamond (mat035) for 5730y half-life",
            "Replace LHP → Two-phase microchannel (tec191) for better cooling",
            "Replace Anokiwave 28 GHz → Raytheon GaN-on-SiC (tec193) for 100+ GHz",
        ],
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"Report saved: {OUTPUT_REPORT}")
    log(f"Size: {os.path.getsize(OUTPUT_REPORT):,} bytes")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
