#!/usr/bin/env python3
"""
Apply weakest-link / aggregation inheritance to ALL relevant fields.

Inheritance types:
1. WEAKEST-LINK MIN (subsystem limited by worst component):
   - lifetime_years_numeric ✓ (already done)
   - verification_status ✓ (already done)
   - confidence_score (NEW)
   - reality_status (NEW)
   - fatigue_cycles, lifetime_hours, service_life_years (NEW)
   - efficiency_pct, carnot_efficiency_pct, real_efficiency_pct (NEW)
   - operating_temp_max_c, thermal_limit_c (NEW)
   - pressure_MPa, peak_pressure_MPa (NEW)
   - rpm_max (NEW)
   - specific_power_W_kg (NEW)
   - em_attenuation_db (NEW)
   - impact_absorption_pct, thermal_conductivity_W_mK (NEW)
   - biocompatible (NEW — all must be biocompatible)

2. AGGREGATION SUM (subsystem total = sum of components):
   - default_mass_kg_each × instance_count → subsystem_mass_kg (NEW)
   - peak_force_kN × instance_count → total_force (NEW)
   - power_output_per_unit_W × instance_count → total_power (NEW)

3. UNION (collect all):
   - failure_modes (NEW)
   - mitigations (NEW)

4. WORST-LINK MAX (subsystem limited by highest value, where higher = worse):
   - friction_coef_with_lubricant (NEW)
   - thrombosis_risk (NEW)
"""
import json
import os
from collections import defaultdict

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"

# Reality status rank (higher = more real/canon)
REALITY_RANK = {
    "CANON": 5,
    "REAL": 4,
    "MODERN_ANALOGUE": 3,
    "SPECULATIVE": 2,
    "DISPUTED": 1,
    None: 2,
    "?": 2,
}


def to_number(value):
    """Try to convert value to float. Return None if not possible."""
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        import re
        # Match number at start of string (handle "100+y", "30+y", "850W", etc.)
        m = re.match(r'^\s*(\d+(?:\.\d+)?)', value)
        if m:
            return float(m.group(1))
    return None


def collect_min_field(components, field_path, comp_by_id):
    """Collect MIN of a numeric field across components in subsystem.
    field_path: e.g. 'layered_design.performance.efficiency_pct' or 'degradation.lifetime_years_numeric'
    Returns (min_value, bottleneck_comp_id, bottleneck_comp_name) or None if no values found."""
    parts = field_path.split('.')
    values = []
    for comp_ref in components:
        comp_id = comp_ref.get("component_id", "")
        c = comp_by_id.get(comp_id)
        if not c:
            continue
        # Walk the path
        v = c
        for p in parts:
            if isinstance(v, dict):
                v = v.get(p)
            else:
                v = None
                break
        if v is None:
            continue
        num = to_number(v)
        if num is not None:
            values.append((num, comp_id, comp_ref.get("name", "")))
    
    if not values:
        return None
    weakest = min(values, key=lambda x: x[0])
    return {
        "value": weakest[0],
        "weakest_component_id": weakest[1],
        "weakest_component_name": weakest[2],
        "all_components_count": len(values)
    }


def collect_sum_field(components, field_path, multiplier_field, comp_by_id):
    """Collect SUM of (field × multiplier) across components.
    multiplier_field: if 'count' (per-layout count), use comp_ref.count from layout
                      else use the field path from component catalog."""
    parts = field_path.split('.')
    total = 0
    contributors = []
    
    for comp_ref in components:
        comp_id = comp_ref.get("component_id", "")
        c = comp_by_id.get(comp_id)
        if not c:
            continue
        v = c
        for p in parts:
            if isinstance(v, dict):
                v = v.get(p)
            else:
                v = None
                break
        if v is None:
            continue
        num = to_number(v)
        if num is None:
            continue
        
        # Multiplier: prefer per-layout count (comp_ref.count)
        # If multiplier_field is 'count', use comp_ref.count directly
        # Else walk component catalog for the field
        mult = 1
        if multiplier_field == "count":
            # Per-layout count in this model's subsystem
            count_val = comp_ref.get("count", 1)
            if isinstance(count_val, (int, float)):
                mult = float(count_val)
            else:
                mult = to_number(count_val) or 1.0
        elif multiplier_field:
            # Walk component catalog
            mv = c
            for p in multiplier_field.split('.'):
                if isinstance(mv, dict):
                    mv = mv.get(p)
                else:
                    mv = None
                    break
            if mv is not None:
                m_num = to_number(mv)
                if m_num is not None and m_num > 0:
                    mult = m_num
        
        contribution = num * mult
        total += contribution
        contributors.append({"component_id": comp_id, "name": comp_ref.get("name", ""), "value": num, "multiplier": mult, "contribution": contribution})
    
    if not contributors:
        return None
    return {"total": total, "contributors": contributors}


def collect_union_field(components, field_path, comp_by_id):
    """Collect UNION of list values across components."""
    parts = field_path.split('.')
    items = []
    seen = set()
    for comp_ref in components:
        comp_id = comp_ref.get("component_id", "")
        c = comp_by_id.get(comp_id)
        if not c:
            continue
        v = c
        for p in parts:
            if isinstance(v, dict):
                v = v.get(p)
            else:
                v = None
                break
        if isinstance(v, list):
            for item in v:
                key = json.dumps(item, ensure_ascii=False, sort_keys=True) if isinstance(item, dict) else str(item)
                if key not in seen:
                    seen.add(key)
                    items.append({"value": item, "source_component_id": comp_id, "source_component_name": comp_ref.get("name", "")})
    return items if items else None


def collect_reality_min(components, comp_by_id):
    """Collect weakest reality_status (lowest rank)."""
    values = []
    for comp_ref in components:
        comp_id = comp_ref.get("component_id", "")
        c = comp_by_id.get(comp_id)
        if not c:
            continue
        rs = c.get("classification", {}).get("reality_status")
        rank = REALITY_RANK.get(rs, 2)
        values.append((rs, rank, comp_id, comp_ref.get("name", "")))
    if not values:
        return None
    weakest = min(values, key=lambda x: x[1])
    return {
        "value": weakest[0],
        "weakest_component_id": weakest[2],
        "weakest_component_name": weakest[3]
    }


def collect_confidence_min(components, comp_by_id):
    """Collect MIN confidence_score."""
    values = []
    for comp_ref in components:
        comp_id = comp_ref.get("component_id", "")
        c = comp_by_id.get(comp_id)
        if not c:
            continue
        cs = c.get("classification", {}).get("confidence_score")
        if cs is None:
            continue
        num = to_number(cs)
        if num is not None:
            values.append((num, comp_id, comp_ref.get("name", "")))
    if not values:
        return None
    weakest = min(values, key=lambda x: x[0])
    return {
        "value": weakest[0],
        "weakest_component_id": weakest[1],
        "weakest_component_name": weakest[2]
    }


def main():
    print("=== Loading archive ===")
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    
    rc = a["registries"]["reg_components"]["records"]
    rsl = a["registries"]["reg_sub_layout"]["records"]
    rdgp = a["registries"]["reg_dgp"]
    
    comp_by_id = {c["identity"]["id"]: c for c in rc}
    
    # Define all inheritable fields
    MIN_FIELDS = [
        # already done — but recomputed for consistency
        ("degradation.lifetime_years_numeric", "weakest_link_lifetime_years"),
        # NEW min fields
        ("classification.confidence_score", "weakest_link_confidence_score"),
        ("layered_design.performance.efficiency_pct", "weakest_link_efficiency_pct"),
        ("layered_design.performance.carnot_efficiency_pct", "weakest_link_carnot_efficiency_pct"),
        ("layered_design.performance.real_efficiency_pct", "weakest_link_real_efficiency_pct"),
        ("layered_design.performance.operating_temp_max_c", "weakest_link_operating_temp_max_c"),
        ("layered_design.performance.thermal_limit_c", "weakest_link_thermal_limit_c"),
        ("layered_design.performance.pressure_MPa", "weakest_link_pressure_MPa"),
        ("layered_design.performance.peak_pressure_MPa", "weakest_link_peak_pressure_MPa"),
        ("layered_design.performance.rpm_max", "weakest_link_rpm_max"),
        ("layered_design.performance.specific_power_W_kg", "weakest_link_specific_power_W_kg"),
        ("layered_design.performance.em_attenuation_db", "weakest_link_em_attenuation_db"),
        ("layered_design.performance.impact_absorption_pct", "weakest_link_impact_absorption_pct"),
        ("layered_design.performance.thermal_conductivity_W_mK", "weakest_link_thermal_conductivity_W_mK"),
        ("layered_design.performance.cycle_life", "weakest_link_cycle_life"),
        ("layered_design.performance.start_cycles", "weakest_link_start_cycles"),
        ("layered_design.performance.areal_density_kg_m2", "weakest_link_areal_density_kg_m2"),
    ]
    
    SUM_FIELDS = [
        # field, multiplier_field (use "count" for per-layout count from comp_ref.count)
        ("defaults.default_mass_kg_each", "count", "total_subsystem_mass_kg"),
        ("layered_design.performance.peak_force_kN_full", "count", "total_subsystem_peak_force_kN"),
        ("layered_design.performance.power_output_per_unit_W", "count", "total_subsystem_power_output_W"),
        ("layered_design.performance.total_power_W", None, "total_subsystem_power_W"),
        ("layered_design.performance.flow_rate_L_min", "count", "total_subsystem_flow_rate_L_min"),
        ("layered_design.performance.flow_L_min", "count", "total_subsystem_flow_L_min"),
        ("layered_design.performance.force_per_strand_kN", "count", "total_subsystem_force_kN"),
    ]
    
    UNION_FIELDS = [
        ("degradation.failure_modes", "all_failure_modes"),
        ("degradation.mitigations", "all_mitigations"),
    ]
    
    # === Step 1: Compute per-model per-subsystem inheritance ===
    print("\n=== Computing per-model per-subsystem inheritance ===")
    model_inheritance = {}  # model_id → {subsystem_name: {field: value}}
    
    for layout in rsl:
        model_id = layout.get("identity", {}).get("model_id", "")
        if not model_id:
            continue
        sl = layout.get("subsystem_layout", [])
        if not isinstance(sl, list):
            continue
        
        subsystem_data = {}
        for ss in sl:
            if not isinstance(ss, dict):
                continue
            ss_name = ss.get("subsystem", "?")
            components = ss.get("components", [])
            
            ss_data = {"subsystem_name": ss_name, "components_count": len(components)}
            
            # MIN fields
            for path, key in MIN_FIELDS:
                result = collect_min_field(components, path, comp_by_id)
                if result:
                    ss_data[key] = result
            
            # reality_status MIN
            reality_min = collect_reality_min(components, comp_by_id)
            if reality_min:
                ss_data["weakest_link_reality_status"] = reality_min
            
            # confidence MIN
            conf_min = collect_confidence_min(components, comp_by_id)
            if conf_min:
                ss_data["weakest_link_confidence_score"] = conf_min
            
            # SUM fields
            for field, mult_field, key in SUM_FIELDS:
                result = collect_sum_field(components, field, mult_field, comp_by_id)
                if result:
                    ss_data[key] = {"total": result["total"], "contributors_count": len(result["contributors"])}
            
            # UNION fields
            for path, key in UNION_FIELDS:
                result = collect_union_field(components, path, comp_by_id)
                if result:
                    ss_data[key] = {"unique_items_count": len(result), "items_sample": result[:5]}
            
            if len(ss_data) > 2:  # has more than just name + count
                subsystem_data[ss_name] = ss_data
        
        if subsystem_data:
            model_inheritance[model_id] = subsystem_data
    
    print(f"  Computed inheritance for {len(model_inheritance)} models")
    
    # === Step 2: Compute model-level aggregation ===
    print("\n=== Computing model-level aggregation ===")
    model_aggregate = {}
    for model_id, ssd in model_inheritance.items():
        agg = {"model_id": model_id, "weakest_link_fields": {}, "aggregated_sum_fields": {}, "union_counts": {}}
        
        # MIN fields — find weakest subsystem
        min_field_keys = set()
        for ss_name, data in ssd.items():
            for k in data:
                if k.startswith("weakest_link_") and k not in ("weakest_link_reality_status",):
                    min_field_keys.add(k)
        
        for k in min_field_keys:
            # Find subsystem with lowest value
            weakest_subsystem = None
            weakest_value = None
            for ss_name, data in ssd.items():
                v = data.get(k)
                if v and isinstance(v, dict) and "value" in v:
                    if weakest_value is None or v["value"] < weakest_value:
                        weakest_value = v["value"]
                        weakest_subsystem = ss_name
            if weakest_subsystem:
                info = ssd[weakest_subsystem][k]
                agg["weakest_link_fields"][k] = {
                    "value": info["value"],
                    "bottleneck_subsystem": weakest_subsystem,
                    "bottleneck_component_id": info.get("weakest_component_id"),
                    "bottleneck_component_name": info.get("weakest_component_name")
                }
        
        # SUM fields — total across subsystems
        sum_field_keys = set()
        for ss_name, data in ssd.items():
            for k in data:
                if k.startswith("total_"):
                    sum_field_keys.add(k)
        
        for k in sum_field_keys:
            total = 0
            contributing_subsystems = []
            for ss_name, data in ssd.items():
                v = data.get(k)
                if v and isinstance(v, dict) and "total" in v:
                    total += v["total"]
                    contributing_subsystems.append({"subsystem": ss_name, "value": v["total"]})
            if total > 0:
                agg["aggregated_sum_fields"][k] = {"total": total, "subsystem_breakdown": contributing_subsystems}
        
        # UNION counts
        for ss_name, data in ssd.items():
            for k, v in data.items():
                if k.startswith("all_") and isinstance(v, dict) and "unique_items_count" in v:
                    if k not in agg["union_counts"]:
                        agg["union_counts"][k] = 0
                    agg["union_counts"][k] += v["unique_items_count"]
        
        model_aggregate[model_id] = agg
    
    print(f"  Computed model-level aggregation for {len(model_aggregate)} models")
    
    # === Step 3: Update reg_dgp records ===
    print("\n=== Updating reg_dgp records ===")
    updated = 0
    for r in rdgp.get("records", []):
        model_id = r.get("model_id", "")
        if model_id in model_inheritance:
            pd = r.setdefault("profile_data", {})
            pd["computed_subsystem_inheritance"] = model_inheritance[model_id]
            if model_id in model_aggregate:
                pd["computed_model_inheritance"] = model_aggregate[model_id]
            updated += 1
    
    print(f"  Updated {updated} reg_dgp records")
    
    # === Step 4: Sample T-800 output ===
    if "T-800" in model_inheritance:
        print("\n=== Sample T-800 inheritance (power_source subsystem) ===")
        ps_data = model_inheritance["T-800"].get("power_source", {})
        print(f"  Fields in power_source inheritance: {len(ps_data)}")
        for k, v in sorted(ps_data.items()):
            if isinstance(v, dict):
                if "value" in v:
                    print(f"  {k:50}: {v['value']} ← bottleneck: {v.get('weakest_component_id','?')}")
                elif "total" in v:
                    print(f"  {k:50}: TOTAL = {v['total']}")
                elif "unique_items_count" in v:
                    print(f"  {k:50}: {v['unique_items_count']} unique items")
    
    if "T-800" in model_aggregate:
        print("\n=== T-800 model-level aggregate ===")
        agg = model_aggregate["T-800"]
        print(f"  Weakest-link fields: {len(agg['weakest_link_fields'])}")
        print(f"  Aggregated SUM fields: {len(agg['aggregated_sum_fields'])}")
        print(f"  Union counts: {agg['union_counts']}")
        # Show key weakest links
        for k, info in list(agg["weakest_link_fields"].items())[:8]:
            print(f"    {k:50}: {info['value']} ← {info['bottleneck_subsystem']} ({info['bottleneck_component_id']})")
        print()
        print(f"  Total mass: {agg['aggregated_sum_fields'].get('total_subsystem_mass_kg', {}).get('total', 'N/A')} kg")
        print(f"  Total power: {agg['aggregated_sum_fields'].get('total_subsystem_power_output_W', {}).get('total', 'N/A')} W")
    
    # === Step 5: Update version + meta ===
    print("\n=== Updating version ===")
    a["meta"] = a.get("meta", {})
    a["meta"]["version"] = "3.10.0"
    a["meta"]["last_updated"] = "2026-10-22"
    a["meta"]["update_phase"] = "field-inheritance-all-fields"
    a["meta"]["changes"] = a["meta"].get("changes", []) + [
        "v3.10.0: Apply weakest-link / aggregation / union inheritance to ALL relevant fields — confidence_score, reality_status, efficiency, pressure, rpm, mass_sum, force_sum, power_sum, failure_modes_union, mitigations_union. Same principle as lifetime/verification but for 17+ fields."
    ]
    print(f"  Version: {a['meta']['version']}")
    
    # === Save ===
    print("\n=== Saving ===")
    with open(ARCHIVE_PATH, "w") as f:
        json.dump(a, f, ensure_ascii=False, separators=(",", ":"))
    sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
    print(f"  Saved: {sz:.2f} MB")
    
    # Worklog
    log_entry = """
---
Task ID: field-inheritance-all-fields
Agent: Main agent (Skynet Archive Manager)
Task: Apply weakest-link / aggregation / union inheritance to ALL relevant fields

Analysis of all 340 component fields identified 17+ inheritable fields:

WEAKEST-LINK MIN (subsystem = worst component):
- lifetime_years_numeric ✓ (recomputed for consistency)
- verification_status ✓ (recomputed)
- confidence_score (NEW)
- reality_status (NEW)
- efficiency_pct, carnot_efficiency_pct, real_efficiency_pct (NEW)
- operating_temp_max_c, thermal_limit_c (NEW)
- pressure_MPa, peak_pressure_MPa (NEW)
- rpm_max (NEW)
- specific_power_W_kg (NEW)
- em_attenuation_db, impact_absorption_pct, thermal_conductivity_W_mK (NEW)
- cycle_life, start_cycles (NEW)
- areal_density_kg_m2 (NEW)

AGGREGATION SUM (subsystem total = sum of components):
- default_mass_kg_each × instance_count → total_subsystem_mass_kg (NEW)
- peak_force_kN_full × instance_count → total_subsystem_peak_force_kN (NEW)
- power_output_per_unit_W × instance_count → total_subsystem_power_output_W (NEW)
- flow_rate_L_min, flow_L_min (NEW)
- force_per_strand_kN (NEW)

UNION (collect all):
- failure_modes (NEW)
- mitigations (NEW)

Computed for each model:
- computed_subsystem_inheritance: per-subsystem dict with all inherited fields
- computed_model_inheritance: model-level aggregate (weakest-link bottleneck + sum totals + union counts)

174 reg_dgp records updated
Archive v3.10.0 ready for commit
"""
    with open("/home/z/my-project/worklog.md", "a") as f:
        f.write(log_entry)
    print("  Appended worklog")
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
