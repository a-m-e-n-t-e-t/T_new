#!/usr/bin/env python3
"""
check_ascending_inheritance_unverified.py — Проверить что осталось неверифицированным
согласно восходящему наследованию верификаций (от меньших к большим).

Восходящее наследование (ascending inheritance):
  Level 0: Materials (verified) 
    ↓ наследует
  Level 1: Components (verified via fk_references.material_id + fk_references.technology_id)
    ↓ наследует
  Level 2: Models (verified via first_seen_in components)
    ↓ наследует
  Level 3: Archive (overall verification rate)

Алгоритм:
  1. Найти все materials с verified=false или None
  2. Найти все technologies с verified=false или None
  3. Найти все components с provenance.verified=false или None
  4. Для каждого неверифицированного component — проверить если его material/tech verified
     → component может унаследовать (но не унаследовал — нужен fix)
  5. Найти все models с verified=false или None
  6. Для каждой неверифицированной model — проверить если её components verified
     → model может унаследовать (но не унаследовала)
"""

import os
import json
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
OUTPUT_REPORT = "/home/z/my-project/download/ascending_inheritance_audit.json"


def log(msg):
    print(f"[audit] {msg}", flush=True)


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"archive_version: {archive.get('archive_version')}")
    
    # === Level 0: Materials ===
    log(f"\n=== Level 0: Materials verification ===")
    materials = archive["registries"]["materials"]["records"]
    materials_by_id = {m.get("id"): m for m in materials}
    
    mat_verified = sum(1 for m in materials if m.get("verified"))
    mat_not_verified = sum(1 for m in materials if not m.get("verified"))
    log(f"  Total materials: {len(materials)}")
    log(f"  Verified: {mat_verified}")
    log(f"  NOT verified: {mat_not_verified}")
    
    unverified_materials = [m for m in materials if not m.get("verified")]
    if unverified_materials:
        log(f"  Sample unverified materials (first 10):")
        for m in unverified_materials[:10]:
            log(f"    {m.get('id')} {m.get('name','')[:50]}")
    
    # === Level 0: Technologies ===
    log(f"\n=== Level 0: Technologies verification ===")
    technologies = archive["registries"]["technologies"]["records"]
    techs_by_id = {t.get("id"): t for t in technologies}
    
    tec_verified = sum(1 for t in technologies if t.get("verified"))
    tec_not_verified = sum(1 for t in technologies if not t.get("verified"))
    log(f"  Total technologies: {len(technologies)}")
    log(f"  Verified: {tec_verified}")
    log(f"  NOT verified: {tec_not_verified}")
    
    unverified_techs = [t for t in technologies if not t.get("verified")]
    if unverified_techs:
        log(f"  Sample unverified technologies (first 10):")
        for t in unverified_techs[:10]:
            log(f"    {t.get('id')} {t.get('name','')[:50]}")
    
    # === Level 1: Components ===
    log(f"\n=== Level 1: Components verification ===")
    components = archive["registries"]["reg_components"]["records"]
    
    comp_verified = 0
    comp_not_verified = 0
    comp_could_inherit = 0
    unverified_comps = []
    
    for c in components:
        prov = c.get("provenance", {})
        verified = prov.get("verified")
        if verified:
            comp_verified += 1
        else:
            comp_not_verified += 1
            # Check if could inherit from material/tech
            fk = c.get("fk_references", {})
            mat_id = fk.get("material_id")
            tech_id = fk.get("technology_id")
            
            mat_verified = mat_id and materials_by_id.get(mat_id, {}).get("verified", False) if mat_id else False
            tec_verified = tech_id and techs_by_id.get(tech_id, {}).get("verified", False) if tech_id else False
            
            if mat_verified or tec_verified:
                comp_could_inherit += 1
            else:
                unverified_comps.append(c)
    
    log(f"  Total components: {len(components)}")
    log(f"  Verified: {comp_verified}")
    log(f"  NOT verified: {comp_not_verified}")
    log(f"  Could inherit from material/tech (but didn't): {comp_could_inherit}")
    log(f"  Truly unverified (no verified parents): {len(unverified_comps)}")
    
    if unverified_comps:
        log(f"  Sample truly unverified components (first 10):")
        for c in unverified_comps[:10]:
            ident = c.get("identity", {})
            fk = c.get("fk_references", {})
            log(f"    {ident.get('id')} {ident.get('name','')[:40]} (mat={fk.get('material_id')}, tec={fk.get('technology_id')})")
    
    # === Level 2: Models ===
    log(f"\n=== Level 2: Models verification ===")
    models = archive["registries"]["models"]["records"]
    
    # Build model → components map
    model_to_components = defaultdict(list)
    for c in components:
        parent = c.get("defaults", {}).get("first_seen_in")
        if parent:
            model_to_components[parent].append(c)
    
    mod_verified = 0
    mod_not_verified = 0
    mod_could_inherit = 0
    unverified_models = []
    
    for m in models:
        if m.get("verified"):
            mod_verified += 1
        else:
            mod_not_verified += 1
            # Check if has verified components
            mid = m.get("id")
            comps = model_to_components.get(mid, [])
            verified_comps = [c for c in comps if c.get("provenance", {}).get("verified")]
            if verified_comps:
                mod_could_inherit += 1
            else:
                unverified_models.append({
                    "id": mid,
                    "name": m.get("name", ""),
                    "components_count": len(comps),
                    "verified_components_count": len(verified_comps)
                })
    
    log(f"  Total models: {len(models)}")
    log(f"  Verified: {mod_verified}")
    log(f"  NOT verified: {mod_not_verified}")
    log(f"  Could inherit from verified components (but didn't): {mod_could_inherit}")
    log(f"  Truly unverified (no components OR no verified components): {len(unverified_models)}")
    
    if unverified_models:
        log(f"  Sample truly unverified models (first 15):")
        for m in unverified_models[:15]:
            log(f"    {m['id']:25s} {m['name'][:30]:30s} comps={m['components_count']} verified_comps={m['verified_components_count']}")
    
    # === Level 3: Overall archive verification rate ===
    log(f"\n=== Level 3: Overall archive verification rate ===")
    total_records = len(materials) + len(technologies) + len(components) + len(models)
    total_verified = mat_verified + tec_verified + comp_verified + mod_verified
    rate = round(total_verified / total_records * 100, 2) if total_records else 0
    
    log(f"  Total records: {total_records}")
    log(f"  Total verified: {total_verified}")
    log(f"  Verification rate: {rate}%")
    log(f"  Per registry:")
    log(f"    Materials:    {mat_verified}/{len(materials)} ({round(mat_verified/len(materials)*100, 1) if materials else 0}%)")
    log(f"    Technologies: {tec_verified}/{len(technologies)} ({round(tec_verified/len(technologies)*100, 1) if technologies else 0}%)")
    log(f"    Components:   {comp_verified}/{len(components)} ({round(comp_verified/len(components)*100, 1) if components else 0}%)")
    log(f"    Models:       {mod_verified}/{len(models)} ({round(mod_verified/len(models)*100, 1) if models else 0}%)")
    
    # === Summary ===
    log(f"\n=== SUMMARY: Что осталось неверифицированным ===")
    log(f"  Materials не verified: {mat_not_verified}")
    log(f"  Technologies не verified: {tec_not_verified}")
    log(f"  Components не verified: {comp_not_verified}")
    log(f"    из них могут унаследовать от mat/tec: {comp_could_inherit}")
    log(f"    truly unverified (no verified parents): {len(unverified_comps)}")
    log(f"  Models не verified: {mod_not_verified}")
    log(f"    из них могут унаследовать от comps: {mod_could_inherit}")
    log(f"    truly unverified (no verified components): {len(unverified_models)}")
    
    # === Save report ===
    report = {
        "verification_date": "2026-10-22",
        "method": "check_ascending_inheritance_unverified.py",
        "user_query": "Проверь согласно восходящему наследованию верификаций сто осталось не верифицированным",
        
        "ascending_inheritance_chain": [
            "Level 0: Materials verified (or not)",
            "Level 0: Technologies verified (or not)",
            "Level 1: Components verified (or inherit from materials/technologies via fk_references)",
            "Level 2: Models verified (or inherit from components via first_seen_in)",
            "Level 3: Overall archive verification rate"
        ],
        
        "materials": {
            "total": len(materials),
            "verified": mat_verified,
            "not_verified": mat_not_verified,
            "sample_unverified": [{"id": m.get("id"), "name": m.get("name","")} for m in unverified_materials[:15]]
        },
        
        "technologies": {
            "total": len(technologies),
            "verified": tec_verified,
            "not_verified": tec_not_verified,
            "sample_unverified": [{"id": t.get("id"), "name": t.get("name","")} for t in unverified_techs[:15]]
        },
        
        "components": {
            "total": len(components),
            "verified": comp_verified,
            "not_verified": comp_not_verified,
            "could_inherit_from_material_or_tech": comp_could_inherit,
            "truly_unverified_no_verified_parents": len(unverified_comps),
            "sample_truly_unverified": [
                {
                    "id": c.get("identity", {}).get("id"),
                    "name": c.get("identity", {}).get("name",""),
                    "material_id": c.get("fk_references", {}).get("material_id"),
                    "technology_id": c.get("fk_references", {}).get("technology_id"),
                    "first_seen_in": c.get("defaults", {}).get("first_seen_in")
                }
                for c in unverified_comps[:15]
            ]
        },
        
        "models": {
            "total": len(models),
            "verified": mod_verified,
            "not_verified": mod_not_verified,
            "could_inherit_from_verified_components": mod_could_inherit,
            "truly_unverified_no_components_or_no_verified_components": len(unverified_models),
            "sample_truly_unverified": unverified_models[:15]
        },
        
        "overall_archive": {
            "total_records": total_records,
            "total_verified": total_verified,
            "verification_rate_pct": rate
        },
        
        "summary": {
            "materials_not_verified": mat_not_verified,
            "technologies_not_verified": tec_not_verified,
            "components_not_verified": comp_not_verified,
            "components_could_inherit": comp_could_inherit,
            "components_truly_unverified": len(unverified_comps),
            "models_not_verified": mod_not_verified,
            "models_could_inherit": mod_could_inherit,
            "models_truly_unverified": len(unverified_models),
            "total_unverified_leaf_elements": mat_not_verified + tec_not_verified + len(unverified_comps) + len(unverified_models)
        }
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
