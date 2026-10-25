#!/usr/bin/env python3
"""
Analyze reg_sub_layout for fields that duplicate reg_components immutable data.

User insight: reg_sub_layout may be carrying fields that are immutable
(component-level) and should be stored only in reg_components, not duplicated
per-model in reg_sub_layout.

Strategy:
1. Show current reg_sub_layout structure (after CSV externalization)
2. Show reg_components structure for comparison
3. Find fields in reg_sub_layout that duplicate reg_components fields
4. Check CSV reg_placements for similar duplications
5. Identify which fields should be removed (immutable data belongs in reg_components)
"""

import json
from collections import Counter, defaultdict

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']

# ============================================================================
# 1. Show current reg_sub_layout structure
# ============================================================================
print('=' * 70)
print('=== 1. Current reg_sub_layout structure (after CSV externalization) ===')
print('=' * 70)

subs = regs['reg_sub_layout']['records']
print(f'Total records: {len(subs)}')

# Show keys of first record
sample = subs[0]
print(f'\nFirst record keys ({len(sample.keys())}):')
for k in sample.keys():
    v = sample[k]
    if isinstance(v, dict):
        sub_keys = list(v.keys())[:8]
        print(f'  {k}: dict ({len(v)} keys) — {sub_keys}')
    elif isinstance(v, list):
        print(f'  {k}: list[{len(v)}]')
    else:
        print(f'  {k}: {str(v)[:80]}')

# ============================================================================
# 2. Show reg_components structure for comparison
# ============================================================================
print()
print('=' * 70)
print('=== 2. reg_components structure for comparison ===')
print('=' * 70)

comps = regs['reg_components']['records']
print(f'Total records: {len(comps)}')

sample_comp = comps[0]
print(f'\nFirst component keys ({len(sample_comp.keys())}):')
for k in sample_comp.keys():
    v = sample_comp[k]
    if isinstance(v, dict):
        sub_keys = list(v.keys())[:8]
        print(f'  {k}: dict ({len(v)} keys) — {sub_keys}')
    elif isinstance(v, list):
        print(f'  {k}: list[{len(v)}]')
    else:
        print(f'  {k}: {str(v)[:80]}')

# ============================================================================
# 3. Compare fields
# ============================================================================
print()
print('=' * 70)
print('=== 3. Field comparison: reg_sub_layout vs reg_components ===')
print('=' * 70)

# Get all field paths in reg_sub_layout
def get_all_field_paths(obj, prefix=''):
    paths = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            new_prefix = f'{prefix}.{k}' if prefix else k
            if isinstance(v, dict):
                paths.extend(get_all_field_paths(v, new_prefix))
            else:
                paths.append(new_prefix)
    return paths

sub_paths = set()
for s in subs:
    sub_paths.update(get_all_field_paths(s))

comp_paths = set()
for c in comps:
    comp_paths.update(get_all_field_paths(c))

# Find common field names (just leaf names)
def leaf_name(path):
    return path.split('.')[-1]

sub_leaf_names = {leaf_name(p) for p in sub_paths}
comp_leaf_names = {leaf_name(p) for p in comp_paths}

common_leaf = sub_leaf_names & comp_leaf_names
print(f'\nCommon leaf field names (might be duplicated): {len(common_leaf)}')
for name in sorted(common_leaf):
    sub_paths_with_name = [p for p in sub_paths if leaf_name(p) == name]
    comp_paths_with_name = [p for p in comp_paths if leaf_name(p) == name]
    print(f'  "{name}":')
    print(f'    In reg_sub_layout: {sub_paths_with_name[:3]}')
    print(f'    In reg_components: {comp_paths_with_name[:3]}')

# ============================================================================
# 4. Show physical/engineering/production groups of reg_sub_layout
# ============================================================================
print()
print('=' * 70)
print('=== 4. reg_sub_layout sub-groups detail (T-800 sample) ===')
print('=' * 70)

sample_t800 = next((s for s in subs if isinstance(s, dict) and s.get('identity', {}).get('model_id') == 'T-800'), None)
if sample_t800:
    for grp_name in ['physical', 'engineering', 'production', 'evolution']:
        grp = sample_t800.get(grp_name, {})
        if isinstance(grp, dict):
            print(f'\n--- {grp_name} ({len(grp)} keys) ---')
            for k, v in grp.items():
                if isinstance(v, dict):
                    print(f'  {k}: dict ({len(v)} keys)')
                elif isinstance(v, list):
                    print(f'  {k}: list[{len(v)}]')
                else:
                    print(f'  {k}: {str(v)[:120]}')

# ============================================================================
# 5. Check CSV reg_placements for component-level data
# ============================================================================
print()
print('=' * 70)
print('=== 5. CSV reg_placements fields (component rows) ===')
print('=' * 70)

import csv
with open('/home/z/my-project/repo_structure/archive/current/reg_placements.csv') as f:
    reader = csv.DictReader(f)
    csv_rows = list(reader)

# Component rows
component_rows = [r for r in csv_rows if r['placement_type'] == 'component']
print(f'Total component rows: {len(component_rows)}')

# Show first component row
if component_rows:
    print('\nFirst component row:')
    for k, v in component_rows[0].items():
        if v:
            print(f'  {k}: {str(v)[:100]}')

# ============================================================================
# 6. Identify fields that should be removed (immutable component data)
# ============================================================================
print()
print('=' * 70)
print('=== 6. Fields that should be removed (immutable component data) ===')
print('=' * 70)

# Component-level fields that are IMMUTABLE (same across all models):
# - default_dims_mm (component's intrinsic dims — should be in reg_components)
# - default_mass_kg_each (component's intrinsic mass — should be in reg_components)
# - default_material_str (component's intrinsic material — should be in reg_components)
# These should NOT be in reg_sub_layout

# Let's check if CSV has component-level immutable data
csv_columns = list(component_rows[0].keys()) if component_rows else []
print(f'CSV columns: {csv_columns}')

# Compare with reg_components.core_params
comp_cp_keys = set()
for c in comps:
    cp = c.get('core_params', {})
    if isinstance(cp, dict):
        comp_cp_keys.update(cp.keys())

print(f'\nreg_components.core_params keys: {comp_cp_keys}')

# Find CSV columns that match reg_components.core_params keys
immutable_in_csv = [c for c in csv_columns if c in comp_cp_keys or c.replace('default_', '') in comp_cp_keys]
print(f'\nCSV columns that might duplicate reg_components immutable data: {immutable_in_csv}')

# Show specific duplications
print()
print('=== Specific duplication check ===')
# Check if 'dims_mm' in CSV matches 'default_dims_mm' in reg_components for same component_id
if component_rows:
    sample = component_rows[0]
    cid = sample.get('component_id')
    if cid:
        # Find this component in reg_components
        comp = next((c for c in comps if c.get('identity', {}).get('id') == cid), None)
        if comp:
            cp = comp.get('core_params', {})
            print(f'Component: {cid}')
            print(f'  reg_components.core_params.default_dims_mm: {cp.get("default_dims_mm", "")[:100]}')
            print(f'  CSV dims_mm:                                   {sample.get("dims_mm", "")[:100]}')
            print(f'  Match: {cp.get("default_dims_mm", "") == sample.get("dims_mm", "")}')
            print()
            print(f'  reg_components.core_params.default_material_str: {cp.get("default_material_str", "")[:100]}')
            print(f'  CSV component_name:                              {sample.get("component_name", "")[:100]}')
