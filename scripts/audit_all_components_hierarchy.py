#!/usr/bin/env python3
"""
Audit ALL components for deep hierarchy needs.
For each of 182 components:
  - Check current layered_design status
  - Check upgrade_materials count
  - Check material count (primary + additional)
  - Identify candidates needing deeper hierarchy (multi-material, complex subsystems)

Output a prioritized list of components that need deep hierarchy applied.
"""
import json
import os

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"

with open(ARCHIVE_PATH) as f:
    a = json.load(f)

rc = a["registries"]["reg_components"]["records"]
print(f"Total components: {len(rc)}")
print()

# Pre-compute reg_tre depth for each component
tre = a["registries"]["reg_tre"]["records"]

def tree_depth(node_id):
    """Get max depth of descendants."""
    children = [n for n in tre if n.get("parent") == node_id]
    if not children:
        return 1
    return 1 + max(tree_depth(c["id"]) for c in children)

# Build map of comp_id -> tre_node
comp_to_tre = {}
for n in tre:
    if n.get("ref_type") == "component" and n.get("ref"):
        comp_to_tre[n["ref"]] = n

# Categorize
deep_already = []   # layered_design exists
needs_deep = []      # multi-material but no layered_design
single_material = [] # single material, no layered needed
no_materials = []    # no material_id, no additional

for c in rc:
    ident = c.get("identity", {})
    cid = ident.get("id", "")
    name = ident.get("name", "")
    st = ident.get("subsystem_type", "")
    fk = c.get("fk_references", {})
    evo = c.get("evolution", {})
    
    primary_mat = fk.get("material_id")
    add_mats = fk.get("additional_material_ids", []) or []
    upgrade_mats = evo.get("layered_design", {}).get("upgrade_materials", [])
    has_layered = "layered_design" in evo
    
    tre_node = comp_to_tre.get(cid)
    tre_d = tree_depth(tre_node["id"]) if tre_node else 0
    
    total_mats = len([m for m in ([primary_mat] if primary_mat else []) + add_mats])
    
    info = {
        "id": cid, "name": name, "subsystem_type": st,
        "primary_mat": primary_mat,
        "additional_mats_count": len(add_mats),
        "total_materials": total_mats,
        "upgrade_materials_count": len(upgrade_mats),
        "has_layered_design": has_layered,
        "tree_depth": tre_d,
    }
    
    if has_layered:
        deep_already.append(info)
    elif total_mats >= 2 or len(upgrade_mats) > 0:
        needs_deep.append(info)
    elif total_mats == 1:
        single_material.append(info)
    else:
        no_materials.append(info)

print(f"=== Already have layered_design: {len(deep_already)} ===")
for i in deep_already:
    print(f"  {i['id']}: {i['name']} [{i['subsystem_type']}] | mats={i['total_materials']} upgrade={i['upgrade_materials_count']} depth={i['tree_depth']}")

print()
print(f"=== Need deep hierarchy (multi-material but no layered_design): {len(needs_deep)} ===")
for i in needs_deep:
    print(f"  {i['id']}: {i['name']} [{i['subsystem_type']}] | mats={i['total_materials']} depth={i['tree_depth']}")

print()
print(f"=== Single-material (likely OK flat): {len(single_material)} ===")
for i in single_material[:20]:
    print(f"  {i['id']}: {i['name']} [{i['subsystem_type']}] | mat={i['primary_mat']} depth={i['tree_depth']}")
if len(single_material) > 20:
    print(f"  ... and {len(single_material)-20} more")

print()
print(f"=== No materials at all (need FK fill first): {len(no_materials)} ===")
for i in no_materials[:30]:
    print(f"  {i['id']}: {i['name']} [{i['subsystem_type']}] depth={i['tree_depth']}")
if len(no_materials) > 30:
    print(f"  ... and {len(no_materials)-30} more")

# Save report
report = {
    "total_components": len(rc),
    "already_deep": len(deep_already),
    "needs_deep": len(needs_deep),
    "single_material": len(single_material),
    "no_materials": len(no_materials),
    "needs_deep_details": needs_deep,
    "no_materials_details": no_materials,
}
with open("/home/z/my-project/scripts/component_hierarchy_audit.json", "w") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print(f"\nReport saved: /home/z/my-project/scripts/component_hierarchy_audit.json")
