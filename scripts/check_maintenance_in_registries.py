#!/usr/bin/env python3
"""Check if materials/technologies have maintenance data already."""
import json

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

print('=== Materials: maintenance fields ===')
mats = data['registries']['materials']['records']
mat_with_maintenance = 0
for m in mats:
    blob = json.dumps(m, ensure_ascii=False)
    if 'maintenance' in blob.lower() or 'MTBF' in blob:
        mat_with_maintenance += 1
        if mat_with_maintenance <= 3:
            ident = m.get('identity', {})
            print(f'  {ident.get("id")}: {ident.get("name")}')
print(f'Total materials with maintenance data: {mat_with_maintenance}/122')

print()
print('=== Technologies: maintenance fields ===')
tecs = data['registries']['technologies']['records']
tec_with_maintenance = 0
for t in tecs:
    blob = json.dumps(t, ensure_ascii=False)
    if 'maintenance' in blob.lower() or 'MTBF' in blob:
        tec_with_maintenance += 1
        if tec_with_maintenance <= 3:
            ident = t.get('identity', {})
            print(f'  {ident.get("id")}: {ident.get("name")}')
print(f'Total technologies with maintenance data: {tec_with_maintenance}/189')

# Check reg_components evolution.v3_upgrade
print()
print('=== reg_components: v3_upgrade data ===')
comps = data['registries']['reg_components']['records']
comp_with_v3 = 0
for c in comps:
    blob = json.dumps(c, ensure_ascii=False)
    if 'v3_upgrade' in blob:
        comp_with_v3 += 1
        if comp_with_v3 <= 5:
            ident = c.get('identity', {})
            print(f'  {ident.get("id")}: {ident.get("name")}')
print(f'Total components with v3_upgrade data: {comp_with_v3}/255')
