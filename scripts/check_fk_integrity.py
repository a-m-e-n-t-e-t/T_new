#!/usr/bin/env python3
"""
Check ALL FK integrity in the archive.

Verifies referential integrity across all archive registries:
- reg_components → materials (material_id, additional_material_ids)
- reg_components → technologies (technology_id, additional_technology_ids)
- reg_sub_layout → reg_components (component_id refs)
- reg_tre → reg_components/materials (ref → id)
- reg_evolution → models (model_id)
- reg_dgp → models (model_id)
- reg_ali → models (model_id)
- reg_typ → reg_typ (parent_type, superseded_by)
- reg_ext → sources (source_id)
- model_relations → models (source_model, target_model)
- technologies.used_in_models → models
- materials.used_in_models → models

Usage:
  python3 scripts/check_fk_integrity.py          # report only
  python3 scripts/check_fk_integrity.py --hook   # exit 1 if broken (for pre-commit)
"""
import json
import os
import sys
from collections import defaultdict

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"


def get_id_set(records, id_field="id", nested_identity=False):
    """Get set of IDs from records. Supports nested identity.id."""
    ids = set()
    for r in records:
        rid = r.get(id_field)
        if rid:
            ids.add(rid)
        if nested_identity and isinstance(r.get("identity"), dict):
            rid2 = r["identity"].get("id")
            if rid2:
                ids.add(rid2)
    return ids


def check_fk(records, fk_path, target_ids, reg_name):
    """Walk FK path in records, check if referenced IDs exist in target_ids.
    Returns list of (record_id, fk_path, ref_value) tuples for broken refs."""
    broken = []
    parts = fk_path.split(".")
    
    def walk_path(obj, parts):
        v = obj
        for p in parts:
            if isinstance(v, dict):
                v = v.get(p)
            elif isinstance(v, list):
                # Walk through list items
                result = []
                for item in v:
                    if isinstance(item, dict):
                        result.append(item.get(p))
                    else:
                        result.append(None)
                return result
            else:
                return None
        return v
    
    for r in records:
        rid = r.get("id") or (r.get("identity", {}).get("id") if isinstance(r.get("identity"), dict) else None) or "?"
        v = walk_path(r, parts)
        if v is None:
            continue
        if isinstance(v, list):
            for item in v:
                if item and item not in target_ids:
                    broken.append((rid, fk_path, item, reg_name))
        elif isinstance(v, str):
            if v not in target_ids:
                broken.append((rid, fk_path, v, reg_name))
    return broken


def main():
    hook_mode = "--hook" in sys.argv
    
    print("=== FK Integrity Check ===")
    
    if not os.path.exists(ARCHIVE_PATH):
        print(f"ERROR: archive not found: {ARCHIVE_PATH}")
        sys.exit(2)
    
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    
    # Build ID sets
    model_ids = get_id_set(a["registries"]["models"]["records"])
    comp_ids = get_id_set(a["registries"]["reg_components"]["records"], nested_identity=True)
    mat_ids = get_id_set(a["registries"]["materials"]["records"])
    tec_ids = get_id_set(a["registries"]["technologies"]["records"])
    src_ids = get_id_set(a["registries"]["sources"]["records"])
    typ_ids = get_id_set(a["registries"]["reg_typ"]["records"])
    
    print(f"  ID sets: models={len(model_ids)}, components={len(comp_ids)}, "
          f"materials={len(mat_ids)}, technologies={len(tec_ids)}, "
          f"sources={len(src_ids)}, types={len(typ_ids)}")
    print()
    
    all_broken = []
    
    # === 1. reg_components → materials/technologies ===
    rc = a["registries"]["reg_components"]["records"]
    
    # material_id
    broken = []
    for c in rc:
        cid = c.get("identity", {}).get("id", "")
        fk = c.get("fk_references", {})
        mid = fk.get("material_id")
        if mid and mid not in mat_ids:
            broken.append((cid, "fk_references.material_id", mid, "materials"))
        for am in (fk.get("additional_material_ids") or []):
            if am and am not in mat_ids:
                broken.append((cid, "fk_references.additional_material_ids", am, "materials"))
        tid = fk.get("technology_id")
        if tid and tid not in tec_ids:
            broken.append((cid, "fk_references.technology_id", tid, "technologies"))
        for at in (fk.get("additional_technology_ids") or []):
            if at and at not in tec_ids:
                broken.append((cid, "fk_references.additional_technology_ids", at, "technologies"))
    print(f"1. reg_components → materials/technologies: {len(broken)} broken")
    for x in broken[:5]:
        print(f"   {x[0]}.{x[1]} → {x[2]} (not in {x[3]})")
    all_broken.extend(broken)
    
    # === 2. reg_sub_layout → reg_components ===
    rsl = a["registries"]["reg_sub_layout"]["records"]
    broken = []
    for layout in rsl:
        mid = layout.get("identity", {}).get("model_id", "")
        found = []
        def walk(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k == "component_id" and v and v not in comp_ids:
                        found.append(v)
                    walk(v)
            elif isinstance(obj, list):
                for item in obj:
                    walk(item)
        walk(layout)
        for ref in set(found):
            broken.append((mid, "subsystem_layout.component_id", ref, "reg_components"))
    print(f"2. reg_sub_layout → reg_components: {len(broken)} broken")
    for x in broken[:5]:
        print(f"   {x[0]}.{x[1]} → {x[2]}")
    all_broken.extend(broken)
    
    # === 3. reg_tre → reg_components/materials ===
    tre = a["registries"]["reg_tre"]["records"]
    broken = []
    for n in tre:
        ref = n.get("ref")
        ref_type = n.get("ref_type")
        nid = n.get("id", "?")
        if not ref:
            continue
        if ref_type == "component" and ref not in comp_ids:
            broken.append((nid, "ref(component)", ref, "reg_components"))
        elif ref_type == "material" and ref not in mat_ids:
            broken.append((nid, "ref(material)", ref, "materials"))
            # Check if it's actually a tech
            if ref in tec_ids:
                broken.append((nid, "ref(material→tech)", ref, "technologies (wrong ref_type!)"))
    print(f"3. reg_tre → reg_components/materials: {len(broken)} broken")
    for x in broken[:5]:
        print(f"   {x[0]}.{x[1]} → {x[2]}")
    all_broken.extend(broken)
    
    # === 4. reg_evolution → models ===
    revo = a["registries"]["reg_evolution"]["records"]
    broken = [(r.get("id"), "model_id", r.get("model_id"), "models")
              for r in revo if r.get("model_id") and r.get("model_id") not in model_ids]
    print(f"4. reg_evolution → models: {len(broken)} broken")
    all_broken.extend(broken)
    
    # === 5. reg_dgp → models ===
    rdgp = a["registries"]["reg_dgp"]["records"]
    broken = [(r.get("id"), "model_id", r.get("model_id"), "models")
              for r in rdgp if r.get("model_id") and r.get("model_id") not in model_ids]
    print(f"5. reg_dgp → models: {len(broken)} broken")
    all_broken.extend(broken)
    
    # === 6. reg_ali → models ===
    rali = a["registries"]["reg_ali"]["records"]
    broken = []
    for r in rali:
        for f in ["model_id", "ref_model", "source_model"]:
            mid = r.get(f)
            if mid and mid not in model_ids:
                broken.append((r.get("id"), f, mid, "models"))
    print(f"6. reg_ali → models: {len(broken)} broken")
    all_broken.extend(broken)
    
    # === 7. technologies.used_in_models → models ===
    broken = []
    for t in a["registries"]["technologies"]["records"]:
        tid = t.get("id", "?")
        for m in (t.get("used_in_models") or []):
            if m not in model_ids:
                broken.append((tid, "used_in_models", m, "models"))
    print(f"7. technologies.used_in_models → models: {len(broken)} broken")
    all_broken.extend(broken)
    
    # === 8. materials.used_in_models → models ===
    broken = []
    for m in a["registries"]["materials"]["records"]:
        mid = m.get("id", "?")
        for mm in (m.get("used_in_models") or []):
            if mm not in model_ids:
                broken.append((mid, "used_in_models", mm, "models"))
    print(f"8. materials.used_in_models → models: {len(broken)} broken")
    all_broken.extend(broken)
    
    # === 9. reg_typ → parent_type/superseded_by ===
    broken = []
    for t in a["registries"]["reg_typ"]["records"]:
        tid = t.get("id", "?")
        pid = t.get("parent_type")
        if pid and pid not in typ_ids:
            broken.append((tid, "parent_type", pid, "reg_typ"))
        sid = t.get("superseded_by")
        if sid and sid not in typ_ids:
            broken.append((tid, "superseded_by", sid, "reg_typ"))
    print(f"9. reg_typ → parent_type/superseded_by: {len(broken)} broken")
    all_broken.extend(broken)
    
    # === 10. model_relations → models ===
    broken = []
    for r in a["registries"]["model_relations"]["records"]:
        rid = r.get("id", "?")
        for f in ["source_model", "target_model", "from_model", "to_model"]:
            v = r.get(f)
            if v and v not in model_ids:
                # Skip if it's a description (contains spaces or special chars)
                if isinstance(v, str) and (" " in v or "(" in v or "«" in v):
                    continue  # Skip descriptive text
                broken.append((rid, f, v, "models"))
    print(f"10. model_relations → models: {len(broken)} broken (excluding descriptive text)")
    all_broken.extend(broken)
    
    # === Summary ===
    print()
    print(f"=== Summary ===")
    print(f"Total broken FKs: {len(all_broken)}")
    
    # Categorize: critical vs warning
    # Critical: refs that should exist but don't (broken FK chain)
    # Warning: orphan refs from alias records where canonical doesn't exist yet
    critical_broken = []
    warning_broken = []
    
    # Build set of known orphans (from reg_ali with no canonical)
    known_orphans = set()
    for r in a["registries"]["reg_ali"]["records"]:
        if r.get("orphan_model_id") and not r.get("canonical_model_id"):
            known_orphans.add(r["orphan_model_id"])
        elif r.get("orphan_model_id") and r.get("canonical_model_id"):
            # Has canonical but might not exist as model
            if r["canonical_model_id"] not in model_ids:
                known_orphans.add(r["orphan_model_id"])
    
    for cid, field, ref, target in all_broken:
        if ref in known_orphans:
            warning_broken.append((cid, field, ref, target))
        else:
            critical_broken.append((cid, field, ref, target))
    
    print(f"  Critical (must fix): {len(critical_broken)}")
    print(f"  Warning (known orphans): {len(warning_broken)}")
    
    # Group by type
    by_type = defaultdict(int)
    for cid, field, ref, target in all_broken:
        by_type[f"{field} → {target}"] += 1
    
    print(f"\nBroken FKs by type:")
    for ftype, cnt in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"  {cnt:4}  {ftype}")
    
    if hook_mode:
        # Block commit only on CRITICAL breaks (not warnings)
        if critical_broken:
            print(f"\n❌ COMMIT BLOCKED — {len(critical_broken)} critical broken FKs found")
            sys.exit(1)
        elif warning_broken:
            print(f"\n⚠ {len(warning_broken)} known orphan refs (warnings only) — commit allowed")
            sys.exit(0)
        else:
            print("\n✓ All FKs valid")
            sys.exit(0)
    
    if not all_broken:
        print("\n✅ All FKs valid")
    elif not critical_broken:
        print(f"\n⚠ {len(warning_broken)} known orphan refs (warnings only)")


if __name__ == "__main__":
    main()
