#!/usr/bin/env python3
"""Quick cleanup: remove orphaned detail records left after deep hierarchy rebuild.
These are records whose ID is no longer in any parent's 'childs' list."""
import json
import os

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"

with open(ARCHIVE_PATH) as f:
    a = json.load(f)

tre = a["registries"]["reg_tre"]["records"]
print(f"Before: {len(tre)} tre records")

# Build set of all referenced child ids
referenced = set()
for n in tre:
    for c in n.get("childs", []) or []:
        referenced.add(c)

# Also include root references (anything with parent=None is root, always kept)
# Orphans: records whose id is NOT in any parent's childs list AND parent is not None
# (i.e. they think they have a parent, but their parent doesn't list them as a child)
orphans = []
keep = []
for n in tre:
    nid = n.get("id")
    parent = n.get("parent")
    if parent is None:
        # Root node, keep
        keep.append(n)
    elif nid in referenced:
        # Referenced by some parent's childs list, keep
        keep.append(n)
    else:
        # Orphan — has parent but parent doesn't list it
        orphans.append(n)

print(f"Orphaned records: {len(orphans)}")
for o in orphans[:30]:
    print(f"  {o.get('id')}: {o.get('name')} (parent={o.get('parent')}, type={o.get('node_type')})")

if len(orphans) > 30:
    print(f"  ... and {len(orphans)-30} more")

# Replace records list with cleaned list
a["registries"]["reg_tre"]["records"] = keep
a["registries"]["reg_tre"]["record_count"] = len(keep)
print(f"After: {len(keep)} tre records (removed {len(orphans)})")

# Save compact
with open(ARCHIVE_PATH, "w") as f:
    json.dump(a, f, ensure_ascii=False, separators=(",", ":"))
sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
print(f"Saved: {sz:.2f} MB")
