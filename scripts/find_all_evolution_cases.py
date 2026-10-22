#!/usr/bin/env python3
"""
find_all_evolution_cases.py — Найти ВСЕ потенциальные evolution chains в архиве.

Поиск по patterns:
  1. Components с version suffix (_v1, _v2, _v3, _upgraded, _basic, _baseline, _migrated)
  2. Components с usage_status='not_integrated' (superseded)
  3. Components с упоминанием 'migrated' в provenance/notes
  4. Materials/technologies с подобными patterns
  5. Components с specialized.evolution_context field (like comp182)
  6. Components где есть v3_upgrade_role, v5_upgrade_path и подобные
"""

import os
import json
import re
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
OUTPUT_REPORT = "/home/z/my-project/download/all_evolution_cases.json"


def log(msg):
    print(f"[find-evo] {msg}", flush=True)


def search_str(d, query, path=''):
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


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"archive_version: {archive.get('archive_version')}")
    
    # Pattern 1: Components with version suffix
    log(f"\n=== Pattern 1: Components с version suffix (_v1, _v2, _v3, _upgraded, _basic, _baseline, _migrated) ===")
    version_pattern = re.compile(r'_(v\d+|upgraded|baseline|basic|migrated|v\d_upgraded)$', re.IGNORECASE)
    
    components = archive["registries"]["reg_components"]["records"]
    version_components = []
    for c in components:
        name = c.get("identity", {}).get("name", "")
        if version_pattern.search(name):
            version_components.append(c)
            log(f"  FOUND: id={c['identity']['id']} name={name}")
    
    log(f"  Total components with version suffix: {len(version_components)}")
    
    # Pattern 2: Components with usage_status='not_integrated' (superseded)
    log(f"\n=== Pattern 2: Components с usage_status='not_integrated' (potentially superseded) ===")
    not_integrated = []
    for c in components:
        us = c.get("classification", {}).get("usage_status", "")
        if us == "not_integrated":
            not_integrated.append(c)
            ident = c.get("identity", {})
            log(f"  FOUND: id={ident.get('id')} name={ident.get('name')} note={c.get('classification',{}).get('usage_status_note','')[:80]}")
    
    log(f"  Total not_integrated components: {len(not_integrated)}")
    
    # Pattern 3: Components with 'migrated' or 'supersed' in any field
    log(f"\n=== Pattern 3: Components с 'migrated' or 'supersed' in fields ===")
    migrated_components = []
    for c in components:
        found = search_str(c, 'migrated') + search_str(c, 'supersed')
        # Filter out fields like 'superseded_date' which are already in comp047
        real_found = [(p, v) for p, v in found if not any(x in p for x in ['_meta', 'verification'])]
        if real_found:
            ident = c.get("identity", {})
            migrated_components.append({
                "id": ident.get("id"),
                "name": ident.get("name"),
                "found_count": len(real_found),
                "sample": [(p[:80], v[:80]) for p, v in real_found[:3]]
            })
    
    log(f"  Total components with migrated/supersed: {len(migrated_components)}")
    for mc in migrated_components[:10]:
        log(f"  {mc['id']} {mc['name'][:30]} ({mc['found_count']} hits)")
    
    # Pattern 4: Components with specialized.evolution_context
    log(f"\n=== Pattern 4: Components с specialized.evolution_context ===")
    evo_context_components = []
    for c in components:
        sp = c.get("specialized", {})
        ec = sp.get("evolution_context", {})
        if ec:
            ident = c.get("identity", {})
            evo_context_components.append({
                "id": ident.get("id"),
                "name": ident.get("name"),
                "phases": list(ec.keys()) if isinstance(ec, dict) else "non-dict"
            })
            log(f"  FOUND: id={ident.get('id')} name={ident.get('name')} phases={list(ec.keys()) if isinstance(ec, dict) else 'non-dict'}")
    
    log(f"  Total components with evolution_context: {len(evo_context_components)}")
    
    # Pattern 5: Components with v3_upgrade_role, v5_upgrade_path, etc.
    log(f"\n=== Pattern 5: Components с v3_upgrade_role, v5_upgrade_path, etc. ===")
    upgrade_components = []
    for c in components:
        found = search_str(c, 'v3_upgrade') + search_str(c, 'v5_upgrade') + search_str(c, 'v4_upgrade') + search_str(c, 'v2_upgrade')
        if found:
            ident = c.get("identity", {})
            upgrade_components.append({
                "id": ident.get("id"),
                "name": ident.get("name"),
                "found_count": len(found)
            })
            log(f"  FOUND: id={ident.get('id')} name={ident.get('name')} ({len(found)} hits)")
    
    log(f"  Total components with upgrade paths: {len(upgrade_components)}")
    
    # Pattern 6: Materials with version suffix in name
    log(f"\n=== Pattern 6: Materials with version suffix ===")
    materials = archive["registries"]["materials"]["records"]
    version_materials = []
    for m in materials:
        name = m.get("name", "")
        if version_pattern.search(name) or re.search(r'\b(v\d+|version\s+\d|mark\s+\d|rev\.\s*\d)', name, re.IGNORECASE):
            version_materials.append({"id": m.get("id"), "name": name})
            log(f"  FOUND: id={m.get('id')} name={name[:60]}")
    
    log(f"  Total materials with version pattern: {len(version_materials)}")
    
    # Pattern 7: Technologies with version suffix
    log(f"\n=== Pattern 7: Technologies with version suffix ===")
    technologies = archive["registries"]["technologies"]["records"]
    version_techs = []
    for t in technologies:
        name = t.get("name", "")
        if version_pattern.search(name) or re.search(r'\b(v\d+|version\s+\d|mark\s+\d|rev\.\s*\d)', name, re.IGNORECASE):
            version_techs.append({"id": t.get("id"), "name": name})
            log(f"  FOUND: id={t.get('id')} name={name[:60]}")
    
    log(f"  Total technologies with version pattern: {len(version_techs)}")
    
    # Pattern 8: Components с design_phase containing 'migrated' or 'basic' or 'upgraded'
    log(f"\n=== Pattern 8: Components с design_phase containing migration keywords ===")
    design_phase_components = []
    for c in components:
        ld = c.get("evolution", {}).get("layered_design", {})
        dp = ld.get("design_phase", "")
        if dp and any(kw in dp.lower() for kw in ['migrated', 'basic', 'upgraded', 'baseline', 'v3', 'v5']):
            ident = c.get("identity", {})
            design_phase_components.append({
                "id": ident.get("id"),
                "name": ident.get("name"),
                "design_phase": dp
            })
            log(f"  FOUND: id={ident.get('id')} name={ident.get('name')} design_phase={dp}")
    
    log(f"  Total with migration-related design_phase: {len(design_phase_components)}")
    
    # Pattern 9: Existing reg_evolution_chains (already in archive)
    log(f"\n=== Pattern 9: Existing reg_evolution_chains ===")
    evo_chains_reg = archive["registries"].get("reg_evolution_chains", {})
    existing_chains = evo_chains_reg.get("records", [])
    log(f"  Existing chains: {len(existing_chains)}")
    for chain in existing_chains:
        log(f"    id={chain.get('id')} name={chain.get('name')} phases={len(chain.get('phases',[]))}")
    
    # === SUMMARY ===
    log(f"\n=== SUMMARY ===")
    log(f"Pattern 1 (version suffix in name): {len(version_components)}")
    log(f"Pattern 2 (usage_status=not_integrated): {len(not_integrated)}")
    log(f"Pattern 3 (mentions migrated/supersed): {len(migrated_components)}")
    log(f"Pattern 4 (specialized.evolution_context): {len(evo_context_components)}")
    log(f"Pattern 5 (v3/v5 upgrade paths): {len(upgrade_components)}")
    log(f"Pattern 6 (materials with version pattern): {len(version_materials)}")
    log(f"Pattern 7 (technologies with version pattern): {len(version_techs)}")
    log(f"Pattern 8 (design_phase with migration keywords): {len(design_phase_components)}")
    log(f"Pattern 9 (existing reg_evolution_chains): {len(existing_chains)}")
    
    # Identify NEW potential evolution chains (not yet in reg_evolution_chains)
    log(f"\n=== POTENTIAL NEW EVOLUTION CHAINS (not yet registered) ===")
    
    # Combine all patterns to identify unique components
    all_candidates = set()
    for c in version_components:
        all_candidates.add(c.get("identity", {}).get("id"))
    for c in not_integrated:
        all_candidates.add(c.get("identity", {}).get("id"))
    for c in evo_context_components:
        all_candidates.add(c.get("id"))
    for c in upgrade_components:
        all_candidates.add(c.get("id"))
    for c in design_phase_components:
        all_candidates.add(c.get("id"))
    
    # Get IDs of components already in existing chains
    already_in_chains = set()
    for chain in existing_chains:
        for phase in chain.get("phases", []):
            cid = phase.get("component_id")
            if cid:
                already_in_chains.add(cid)
    
    new_candidates = all_candidates - already_in_chains
    log(f"  Already in chains: {len(already_in_chains)}: {sorted(already_in_chains)}")
    log(f"  New candidates: {len(new_candidates)}: {sorted(new_candidates)}")
    
    # Save report
    report = {
        "search_date": "2026-10-22",
        "archive_version": archive.get("archive_version"),
        "patterns_searched": [
            "1. Components с version suffix (_v1, _v2, _upgraded, etc.)",
            "2. Components с usage_status='not_integrated' (superseded)",
            "3. Components mentioning 'migrated' or 'supersed'",
            "4. Components с specialized.evolution_context",
            "5. Components с v3/v5 upgrade paths",
            "6. Materials with version pattern",
            "7. Technologies with version pattern",
            "8. Components с design_phase migration keywords",
            "9. Existing reg_evolution_chains (already registered)"
        ],
        "counts": {
            "pattern_1_version_suffix": len(version_components),
            "pattern_2_not_integrated": len(not_integrated),
            "pattern_3_migrated_supersed": len(migrated_components),
            "pattern_4_evolution_context": len(evo_context_components),
            "pattern_5_upgrade_paths": len(upgrade_components),
            "pattern_6_materials_version": len(version_materials),
            "pattern_7_technologies_version": len(version_techs),
            "pattern_8_design_phase_migration": len(design_phase_components),
            "pattern_9_existing_chains": len(existing_chains),
        },
        "new_candidates_not_yet_in_chains": sorted(new_candidates),
        "already_in_chains": sorted(already_in_chains),
        "potential_new_evolution_chains_to_create": [
            {
                "candidate_components": sorted(new_candidates),
                "recommendation": "Analyze each candidate to determine if it's part of a multi-version chain or just a single component with version-like name"
            }
        ]
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    log(f"\nReport saved: {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
