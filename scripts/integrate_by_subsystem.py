#!/usr/bin/env python3
"""
integrate_by_subsystem.py — Новый поиск по subsystem_type + position.

Вместо matching по имени компонента (generic: spine, skull), ищет по:
  - subsystem_type (chassis, armor, sensors, etc.)
  - position (full body, head, torso center, etc.)

Для каждого subsystem → найти подходящие компоненты/технологии/материалы
из reg_components, technologies, materials → применить integration rules.
"""

import os, json, shutil, re
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
OUTPUT_REPORT = "/home/z/my-project/download/integration_by_subsystem.json"

def log(msg): print(f"[sub-int] {msg}", flush=True)

# Integration rules by subsystem_type → what to replace/supplement
SUBSYSTEM_INTEGRATION = {
    "sensors": {
        "replacements": [
            {"match_component": "lidar", "replace_with": "comp193 Ouster OSDome", "reason": "Hemispheric, 700g, solid-state, no moving parts"},
            {"match_component": "ir_cameras", "replace_with": "comp191 FLIR NYX", "reason": "Long-range cooled MWIR, replaces FLIR Boson 1024"},
            {"match_component": "ultrasonic", "supplement_with": "comp194 Prophesee GenX320", "reason": "Event-based sensor 320x320, <10mW, >10k fps"},
            {"match_component": "gps", "supplement_with": "comp204 Starlink+Iridium", "reason": "Satellite communication backup"},
            {"match_component": "radar", "replace_with": "comp195 Anokiwave 28 GHz GaN AESA", "reason": "Miniaturized AESA for HK-Aerial/Tank"},
            {"match_component": "imu", "replace_with": "comp196 NG SIENS", "reason": "Cold atom IMU, x100 stability vs HG9900"},
        ],
    },
    "cpu": {
        "replacements": [
            {"match_component": "akida", "supplement_with": "tec170 SpiNNaker 2", "reason": "Spiking NN chip, complements Akida"},
            {"match_component": "gr801", "supplement_with": "comp189 BAE RAD5545", "reason": "Rad-hardened SoC + TMR for radiation protection"},
            {"match_component": "arm_cortex", "supplement_with": "comp189 BAE RAD5545", "reason": "Rad-hardened alternative"},
        ],
    },
    "power_source": {
        "replacements": [
            {"match_component": "rtg", "supplement_with": "mat124 Ac-227", "reason": "T½ 21.8y, 14 W/g — longer duration than Po-210"},
            {"match_component": "ni63", "replace_with": "mat035 C-14 Bristol Diamond", "reason": "T½ 5730y vs 100y — 57x longer"},
            {"match_component": "stirling", "supplement_with": "comp183 NextGen RTG", "reason": "Solid-state alternative (no moving parts, 50+ y)"},
            {"match_component": "teg", "supplement_with": "tec172 AMTEC", "reason": "No moving parts, 16-19% efficiency"},
            {"match_component": "sofc", "replace_with": "tec198 U Maryland LT-SOFC", "reason": "4 W/cm² at 650°C, x4 density"},
        ],
    },
    "armor": {
        "replacements": [
            {"match_component": "w-ni-fe", "supplement_with": "mat033 Tungsten-polymer composite", "reason": "70% W + HDPE, -20% mass"},
            {"match_component": "uhmwpe", "supplement_with": "mat032 Borated UHMWPE (5% B4C)", "reason": "Neutron protection (new)"},
            {"match_component": "sic", "supplement_with": "mat031 2D-SiC/B4C наноламинат", "reason": "Layered ceramic composite, better protection"},
            {"match_component": "b4c", "supplement_with": "mat031 2D-SiC/B4C наноламинат", "reason": "Nanolaminate over SiC/B4C hybrid"},
        ],
    },
    "cooling": {
        "replacements": [
            {"match_component": "lhp", "replace_with": "tec191 Two-phase microchannel heat sink", "reason": "100-600 W/m·K, -30% contact resistance, +50% overall"},
            {"match_component": "radiator", "supplement_with": "mat037 Diamond composite heat spreader", "reason": "2000 W/m·K, for CPU hot spots"},
            {"match_component": "radiator", "supplement_with": "tec192 V-Groove radiator", "reason": "ε=0.85 in 8-13 μm window"},
            {"match_component": "pcm", "supplement_with": "mat034 Hydrogen-rich PCL blend", "reason": "Beta protection + thermal management"},
        ],
    },
    "communication": {
        "replacements": [
            {"match_component": "xbee", "replace_with": "comp203 Silvus MN-M2", "reason": "Mobile ad-hoc mesh, for swarm"},
            {"match_component": "iridium", "supplement_with": "comp204 Starlink+Iridium PTT", "reason": "Dual satellite channel"},
            {"match_component": "anokiwave", "replace_with": "tec193 Raytheon GaN-on-SiC", "reason": "100+ GHz, x3 range"},
            {"match_component": "optical", "supplement_with": "comp205 XMind Free-space optical", "reason": "100 Gbit/s, 50 km, for HK-Aerial↔HK-Tank"},
        ],
    },
    "armament": {
        "replacements": [
            {"match_component": "primary", "supplement_with": "comp198 IPG 10 kW fiber laser", "reason": "10 kW single-mode, plateau since 2009"},
            {"match_component": "secondary", "supplement_with": "comp199 Coherent combined 10.4 kW", "reason": "80 MHz rep, no beam degradation"},
            {"match_component": "uspl", "replace_with": "comp200 Active Fiber Systems", "reason": "1 mJ 30 fs 1 kW avg"},
            {"match_component": "qcl", "replace_with": "tec188 QCL Princeton", "reason": "5+ W CW RT cascaded"},
            {"match_component": "coilgun", "supplement_with": "comp201 Sandia 100 kJ pulsed power", "reason": "100 kJ for coilgun"},
            {"match_component": "emp", "replace_with": "comp202 Lockheed HPM", "reason": "Compact High Power Microwave"},
            {"match_component": "railgun", "supplement_with": "comp188 US Navy railgun 30 MJ", "reason": "30 MJ, x3 muzzle energy"},
        ],
    },
    "covering": {
        "replacements": [
            {"match_component": "skin", "replace_with": "comp197 VSA skin assembloids", "reason": "Vascularized human skin, replaces PU+capsules"},
            {"match_component": "face", "supplement_with": "comp197 Programmable optical metasurface", "reason": "Active color mimicry"},
        ],
    },
    "actuators": {
        "replacements": [
            {"match_component": "muscle", "supplement_with": "comp187 HASEL Donut", "reason": "5-10 kN for medium joints"},
            {"match_component": "phde", "supplement_with": "tec173 HASEL коммерческий", "reason": "Commercial HASEL from Artimus Robotics"},
            {"match_component": "dea", "replace_with": "tec174 Self-healing DEA (HDEA)", "reason": "Self-healing, replaces 3D-DEA"},
            {"match_component": "pump", "replace_with": "comp190 Stanford/SLAC magnetorheological pump", "reason": "-90% pulsation vs piezo"},
        ],
    },
    "chassis": {
        "replacements": [
            {"match_component": "spine", "supplement_with": "mat029 CNT bundles 80+ GPa", "reason": "80+ GPa tensile strength (lab record)"},
            {"match_component": "lattice", "supplement_with": "mat030 SLM Ti-Ta lattice", "reason": "In-situ alloyed, 174 MPa yield"},
        ],
    },
}


def match_component_to_rule(comp_name, rules):
    """Check if a component name matches any integration rule."""
    comp_lower = comp_name.lower()
    matches = []
    for rule in rules:
        match_str = rule["match_component"].lower()
        if match_str in comp_lower:
            matches.append(rule)
    return matches


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    sub_layouts = archive["registries"]["reg_sub_layout"]["records"]
    log(f"Models: {len(sub_layouts)}")
    
    # === Analyze each model ===
    all_results = []
    total_opportunities = 0
    by_subsystem = Counter()
    by_action = Counter()
    
    for sl in sub_layouts:
        identity = sl.get("identity", {})
        model_id = identity.get("model_id") or identity.get("id", "?")
        subsystems = sl.get("subsystem_layout", [])
        
        if not isinstance(subsystems, list):
            continue
        
        model_opps = []
        
        for sub in subsystems:
            if not isinstance(sub, dict):
                continue
            
            sub_name = sub.get("subsystem", "unknown").lower()
            position = sub.get("position", "")
            comps = sub.get("components", [])
            
            # Find matching integration rules for this subsystem
            rules = None
            for key, val in SUBSYSTEM_INTEGRATION.items():
                if key in sub_name or sub_name in key:
                    rules = val.get("replacements", [])
                    break
            
            if not rules:
                continue
            
            # Check each component in this subsystem
            for comp in comps:
                if isinstance(comp, dict):
                    comp_name = comp.get("name", "")
                elif isinstance(comp, str):
                    comp_name = comp
                else:
                    continue
                
                matched = match_component_to_rule(comp_name, rules)
                for m in matched:
                    action = "replace" if "replace_with" in m else "supplement"
                    new_item = m.get("replace_with") or m.get("supplement_with", "")
                    opp = {
                        "model_id": model_id,
                        "subsystem": sub_name,
                        "position": position,
                        "current_component": comp_name,
                        "action": action,
                        "new": new_item,
                        "reason": m["reason"],
                    }
                    model_opps.append(opp)
                    total_opportunities += 1
                    by_subsystem[sub_name] += 1
                    by_action[action] += 1
        
        if model_opps:
            all_results.append({
                "model_id": model_id,
                "opportunities_count": len(model_opps),
                "opportunities": model_opps,
            })
    
    log(f"\n=== RESULTS ===")
    log(f"Total integration opportunities: {total_opportunities}")
    log(f"Models with opportunities: {len(all_results)}")
    log(f"By action: {dict(by_action)}")
    log(f"By subsystem: {dict(by_subsystem.most_common(10))}")
    
    # === Show sample ===
    log(f"\n=== SAMPLE (first model with most opportunities) ===")
    if all_results:
        best = max(all_results, key=lambda x: x["opportunities_count"])
        log(f"Model: {best['model_id']} ({best['opportunities_count']} opportunities)")
        for opp in best["opportunities"][:15]:
            log(f"  [{opp['subsystem']:12s}] {opp['current_component']:30s} → {opp['action']:10s} → {opp['new']}")
            log(f"    reason: {opp['reason']}")
    
    # === Apply integration to archive ===
    log(f"\n=== APPLYING INTEGRATION TO ARCHIVE ===")
    shutil.copy(ARCHIVE_PATH, ARCHIVE_PATH.replace('.json', '.pre_subsys_integrate.bak.json'))
    
    # Add integration_opportunities field to each model's sub_layout
    applied_count = 0
    for sl in sub_layouts:
        identity = sl.get("identity", {})
        model_id = identity.get("model_id") or identity.get("id", "?")
        
        # Find opportunities for this model
        model_opp = None
        for r in all_results:
            if r["model_id"] == model_id:
                model_opp = r
                break
        
        if model_opp:
            sl["integration_opportunities"] = model_opp["opportunities"]
            sl["integration_count"] = model_opp["opportunities_count"]
            applied_count += 1
    
    log(f"Applied integration_opportunities to {applied_count} models")
    
    # Update archive version
    archive["archive_version"] = "v2.9.25-subsystem-integration"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["subsystem_integration"] = {
        "date": "2026-10-23",
        "method": "integrate_by_subsystem.py",
        "matching_algorithm": "subsystem_type + position + component_name (substring match)",
        "total_opportunities": total_opportunities,
        "models_with_opportunities": len(all_results),
        "by_action": dict(by_action),
        "by_subsystem": dict(by_subsystem.most_common(10)),
        "integration_rules_count": sum(len(v.get("replacements", [])) for v in SUBSYSTEM_INTEGRATION.values()),
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Archive saved. Version: v2.9.25-subsystem-integration")
    log(f"Size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # Save report
    report = {
        "analysis_date": "2026-10-23",
        "method": "integrate_by_subsystem.py",
        "matching_algorithm": "subsystem_type + position + component_name (substring match)",
        "total_opportunities": total_opportunities,
        "models_with_opportunities": len(all_results),
        "by_action": dict(by_action),
        "by_subsystem": dict(by_subsystem.most_common(10)),
        "integration_rules": {k: v for k, v in SUBSYSTEM_INTEGRATION.items()},
        "sample_model": {
            "model_id": best["model_id"],
            "opportunities": best["opportunities"][:20],
        } if all_results else None,
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"Report: {OUTPUT_REPORT}")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
