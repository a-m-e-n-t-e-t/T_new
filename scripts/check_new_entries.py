#!/usr/bin/env python3
"""Check if new technologies were added."""
import json

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

tecs = data['registries']['technologies']['records']
print(f'Total technologies: {len(tecs)}')

for tid in ['tec190', 'tec191', 'tec192', 'tec193', 'tec194', 'tec195']:
    found = any(t.get('identity', {}).get('id') == tid for t in tecs)
    status = 'EXISTS' if found else 'NOT FOUND'
    print(f'  {tid}: {status}')

# Check max tec ID
all_tec_ids = sorted([t.get('identity', {}).get('id', '') for t in tecs
                       if t.get('identity', {}).get('id', '').startswith('tec')])
print(f'  Last 5 tec IDs: {all_tec_ids[-5:]}')

# Also check materials
mats = data['registries']['materials']['records']
print(f'\nTotal materials: {len(mats)}')
found_135 = any(m.get('identity', {}).get('id') == 'mat135' for m in mats)
print(f'  mat135 (FR-4 PCB): {"EXISTS" if found_135 else "NOT FOUND"}')

# Check FK integrity
mat_ids = {m.get('identity', {}).get('id') for m in mats}
tec_ids = {t.get('identity', {}).get('id') for t in tecs}
broken = 0
total = 0
for c in data['registries']['reg_components']['records']:
    fk = c.get('inherited_params', {}).get('fk_references', {})
    for mid in fk.get('material_ids', []):
        total += 1
        if mid not in mat_ids:
            broken += 1
            print(f'  Broken mat FK: {c.get("identity", {}).get("id")} -> {mid}')
    for tid in fk.get('technology_ids', []):
        total += 1
        if tid not in tec_ids:
            broken += 1
            print(f'  Broken tec FK: {c.get("identity", {}).get("id")} -> {tid}')
print(f'\nFK integrity: {total} refs, {broken} broken')
