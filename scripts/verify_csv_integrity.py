#!/usr/bin/env python3
"""Verify CSV + JSON integrity after reg_sub_layout externalization."""
import json
import os
import csv

csv_path = 'repo_structure/archive/current/reg_placements.csv'
json_path = 'repo_structure/archive/current/archive.json'

# CSV stats
with open(csv_path) as f:
    reader = csv.DictReader(f)
    rows = list(reader)
print(f'CSV: {len(rows)} rows, {os.path.getsize(csv_path)/1024:.0f} KB')

# Count by placement_type
from collections import Counter
types = Counter(r['placement_type'] for r in rows)
print(f'  Subsystem rows: {types.get("subsystem", 0)}')
print(f'  Component rows: {types.get("component", 0)}')

# JSON stats
with open(json_path) as f:
    data = json.load(f)
subs = data['registries']['reg_sub_layout']['records']
print(f'\nJSON: {len(subs)} reg_sub_layout records')

# Check reg_sub_layout records no longer have subsystem_layout
has_sl = sum(1 for s in subs if isinstance(s, dict) and 'subsystem_layout' in s)
has_ref = sum(1 for s in subs if isinstance(s, dict) and 'placements_csv_ref' in s)
print(f'  Records with subsystem_layout: {has_sl} (should be 0)')
print(f'  Records with placements_csv_ref: {has_ref}/{len(subs)}')

# Show sample reg_sub_layout record
sample = subs[0]
print(f'\nSample reg_sub_layout record keys ({len(sample.keys())}):')
for k in list(sample.keys())[:25]:
    v = sample[k]
    if isinstance(v, dict):
        print(f'  {k}: dict ({len(v)} keys)')
    elif isinstance(v, list):
        print(f'  {k}: list[{len(v)}]')
    else:
        print(f'  {k}: {str(v)[:60]}')

# FK integrity check
mat_ids = {r.get('identity', {}).get('id') for r in data['registries']['materials']['records']}
tec_ids = {r.get('identity', {}).get('id') for r in data['registries']['technologies']['records']}
comp_ids = {r.get('identity', {}).get('id') for r in data['registries']['reg_components']['records']}

broken = 0
total_fk = 0
# Check component material_ids/technology_ids
for c in data['registries']['reg_components']['records']:
    fk = c.get('inherited_params', {}).get('fk_references', {})
    if isinstance(fk, dict):
        for mid in fk.get('material_ids', []):
            total_fk += 1
            if mid not in mat_ids:
                broken += 1
        for tid in fk.get('technology_ids', []):
            total_fk += 1
            if tid not in tec_ids:
                broken += 1
# Check CSV component_id refs
csv_broken = 0
csv_total = 0
for r in rows:
    cid = r.get('component_id')
    if cid:
        csv_total += 1
        if cid not in comp_ids:
            csv_broken += 1
            if csv_broken <= 3:
                print(f'  CSV broken ref: {cid}')

print(f'\n=== FK integrity ===')
print(f'JSON component FK refs: {total_fk}, broken: {broken}')
print(f'CSV component_id refs: {csv_total}, broken: {csv_broken}')

# Show CSV file size breakdown
print(f'\n=== File sizes ===')
print(f'archive.json: {os.path.getsize(json_path)/1024/1024:.2f} MB')
print(f'reg_placements.csv: {os.path.getsize(csv_path)/1024/1024:.2f} MB')
print(f'Total: {(os.path.getsize(json_path) + os.path.getsize(csv_path))/1024/1024:.2f} MB')
