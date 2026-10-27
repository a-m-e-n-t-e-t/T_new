#!/usr/bin/env python3
"""Check current state after Phase 2."""
import json
import os

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']

print('=== Current reg_sub_layout structure ===')
subs = regs['reg_sub_layout']['records']
sub_t800 = next(s for s in subs if isinstance(s, dict) and s.get('identity', {}).get('model_id') == 'T-800')
eng = sub_t800.get('engineering', {})
print(f'engineering keys: {list(eng.keys())}')
ms = eng.get('maintenance_schedule', {})
print(f'maintenance_schedule keys: {list(ms.keys())}')

print()
print('=== _meta.methodology ===')
meta = data.get('_meta', {})
meth = meta.get('methodology', {})
print(f'_meta.methodology keys: {list(meth.keys())}')
print(f'verification_status_samples: {list(meth.get("verification_status_samples", {}).keys())}')
print(f'immutable_power_budget_fields: {list(meth.get("immutable_power_budget_fields", {}).keys())}')

print()
print('=== Technologies with maintenance group ===')
tecs = regs['technologies']['records']
tecs_with_maint = sum(1 for t in tecs if 'maintenance' in t)
print(f'Count: {tecs_with_maint}/189')
# Show samples
for t in tecs:
    if 'maintenance' in t:
        ident = t.get('identity', {})
        print(f'  {ident.get("id")}: {ident.get("name")}')

print()
print('=== Materials with supply_chain group ===')
mats = regs['materials']['records']
mats_with_sc = sum(1 for m in mats if 'supply_chain' in m)
print(f'Count: {mats_with_sc}/122')
for m in mats:
    if 'supply_chain' in m:
        ident = m.get('identity', {})
        print(f'  {ident.get("id")}: {ident.get("name")}')

print()
print('=== Subsystems with manufacturing_process ===')
subs_reg = regs['subsystems']['records']
subs_with_mp = sum(1 for s in subs_reg if isinstance(s, dict) and 'manufacturing_process' in s.get('core_params', {}))
print(f'Count: {subs_with_mp}/13')
for s in subs_reg:
    if isinstance(s, dict) and 'manufacturing_process' in s.get('core_params', {}):
        ident = s.get('identity', {})
        print(f'  {ident.get("id")}: {ident.get("name")}')

print()
print(f'Archive size: {os.path.getsize("/home/z/my-project/repo_structure/archive/current/archive.json")/1024/1024:.2f} MB')
