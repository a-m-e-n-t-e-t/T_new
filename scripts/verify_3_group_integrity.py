#!/usr/bin/env python3
"""Verify FK integrity and ai_redesigned preservation after 3-group split migration."""
import json

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']

mat_ids = {r.get('id') for r in regs['materials']['records']}
tec_ids = {r.get('id') for r in regs['technologies']['records']}

# Check all component FKs
broken = 0
total_fk = 0
for r in regs['reg_components']['records']:
    fk = r.get('inherited_params', {}).get('fk_references', {})
    mid = fk.get('material_id')
    tid = fk.get('technology_id')
    if mid:
        total_fk += 1
        if mid not in mat_ids:
            broken += 1
            if broken <= 5:
                cid = r.get('identity', {}).get('id')
                print(f"  Broken FK: {cid}.material_id = {mid}")
    if tid:
        total_fk += 1
        if tid not in tec_ids:
            broken += 1
            if broken <= 5:
                cid = r.get('identity', {}).get('id')
                print(f"  Broken FK: {cid}.technology_id = {tid}")

print(f"Total component FK refs: {total_fk}")
print(f"Broken FK refs: {broken}")

# Check ai_redesigned + verification preserved
ai_true = sum(1 for r in regs['reg_components']['records']
              if r.get('additional_params', {}).get('ai_redesigned') is True)
ai_false = sum(1 for r in regs['reg_components']['records']
               if r.get('additional_params', {}).get('ai_redesigned') is False)
print(f"\nai_redesigned=true:  {ai_true}")
print(f"ai_redesigned=false: {ai_false}")
print(f"Total: {ai_true + ai_false}")

# Check structure of all components
all_3_groups = 0
missing = 0
for r in regs['reg_components']['records']:
    if all(g in r for g in ['identity', 'core_params', 'inherited_params', 'additional_params']):
        all_3_groups += 1
    else:
        missing += 1

print(f"\nComponents with all 3 groups: {all_3_groups}")
print(f"Components missing groups: {missing}")

# Count components with populated weakest_link
wl_count = 0
for r in regs['reg_components']['records']:
    wl = r.get('inherited_params', {}).get('weakest_link_inheritance', {})
    if wl.get('lifetime_years_numeric') is not None or wl.get('confidence_score') is not None:
        wl_count += 1
print(f"Components with populated weakest_link: {wl_count}")

# Subsystem structure check
sub_3_groups = sum(1 for r in regs['subsystems']['records']
                   if all(g in r for g in ['identity', 'core_params', 'inherited_params', 'additional_params']))
print(f"\nSubsystems with all 3 groups: {sub_3_groups}/{len(regs['subsystems']['records'])}")

# Model structure check
mdl_3_groups = sum(1 for r in regs['models']['records']
                    if all(g in r for g in ['identity', 'core_params', 'inherited_params', 'additional_params']))
print(f"Models with all 3 groups: {mdl_3_groups}/{len(regs['models']['records'])}")
