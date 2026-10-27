#!/usr/bin/env python3
"""Add grace_specific group to reg_tre, and create tree node for comp111 (subdermal armor)
with its deep hierarchy."""
import json
import os

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"

with open(ARCHIVE_PATH) as f:
    a = json.load(f)

tre = a["registries"]["reg_tre"]["records"]

# Find max tre id
max_tre = 0
for n in tre:
    nid = n.get("id", "")
    if nid.startswith("tre"):
        try:
            v = int(nid[3:])
            if v > max_tre:
                max_tre = v
        except ValueError:
            pass
next_id = max_tre + 1
print(f"Starting tre id from: tre{next_id}")

# Find root node (parent=None or tre0001)
root = None
for n in tre:
    if n.get("parent") is None:
        root = n
        break

if not root:
    # Create root
    root_id = f"tre{next_id}"
    next_id += 1
    root = {
        "id": root_id, "parent": None,
        "ref": "T-archives-root", "ref_type": "root",
        "node_type": "group", "name": "T-archives-root",
        "role": None, "childs": [],
        "confidence": "high", "decomposed": True
    }
    tre.append(root)
    print(f"Created root: {root_id}")

# Create grace_specific group
gs_id = f"tre{next_id}"
next_id += 1
gs_group = {
    "id": gs_id, "parent": root["id"],
    "ref": "grace_specific", "ref_type": "subsystem",
    "node_type": "group", "name": "grace_specific",
    "role": None, "childs": [],
    "confidence": "high", "decomposed": True
}
tre.append(gs_group)
root["childs"].append(gs_id)
print(f"Created grace_specific group: {gs_id}")

# Add comp111 as child of grace_specific group
c111_node_id = f"tre{next_id}"
next_id += 1
c111_node = {
    "id": c111_node_id, "parent": gs_id,
    "ref": "comp111", "ref_type": "component",
    "node_type": "component", "name": "subdermal_armor_layer_aramid_mxene",
    "role": None, "childs": [],
    "confidence": "high", "decomposed": True
}
tre.append(c111_node)
gs_group["childs"].append(c111_node_id)
print(f"Created comp111 node: {c111_node_id}")

# Now build deep hierarchy for comp111 — 4 sub-assemblies from its layered_design
with open(ARCHIVE_PATH) as f:
    a_reload = json.load(f)

# Get comp111 layered_design
comp111 = None
for c in a_reload["registries"]["reg_components"]["records"]:
    if c["identity"]["id"] == "comp111":
        comp111 = c
        break

ld = comp111["evolution"]["layered_design"]
print(f"comp111 has {len(ld['sub_assemblies'])} sub-assemblies")

# Build sub-assembly tree for comp111
new_nodes = []
for sa in ld["sub_assemblies"]:
    sa_id = f"tre{next_id}"
    next_id += 1
    sa_childs = []
    for mat_id in sa["materials"]:
        d_id = f"tre{next_id}"
        next_id += 1
        new_nodes.append({
            "id": d_id, "parent": sa_id,
            "ref": mat_id, "ref_type": "material",
            "node_type": "detail", "name": mat_id,
            "role": sa["name"], "childs": [],
            "confidence": "high", "decomposed": False
        })
        sa_childs.append(d_id)
    new_nodes.append({
        "id": sa_id, "parent": c111_node_id,
        "ref": None, "ref_type": "subassembly",
        "node_type": "subassembly", "name": sa["name"],
        "role": sa["name"], "childs": sa_childs,
        "confidence": "high", "decomposed": True
    })

# Append new tree nodes
for n in new_nodes:
    tre.append(n)
c111_node["childs"] = [n["id"] for n in new_nodes if n.get("parent") == c111_node_id]
print(f"Added {len(new_nodes)} tre nodes for comp111 deep hierarchy")

# Update record count
a["registries"]["reg_tre"]["records"] = tre
a["registries"]["reg_tre"]["record_count"] = len(tre)
print(f"Total tre records now: {len(tre)}")

# Save
with open(ARCHIVE_PATH, "w") as f:
    json.dump(a, f, ensure_ascii=False, separators=(",", ":"))
sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
print(f"Saved: {sz:.2f} MB")
