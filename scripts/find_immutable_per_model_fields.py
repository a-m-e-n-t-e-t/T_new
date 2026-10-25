#!/usr/bin/env python3
"""
Find ALL fields in reg_sub_layout that have the SAME value across many models
(these are immutable per-component data, should be removed).

Strategy:
1. Walk all reg_sub_layout records, collect all field paths
2. For each field path, collect values across all models
3. If all values are the SAME (or there's only 1 unique value), it's IMMUTABLE
   per-component data — duplicated across N model records
4. Remove these fields from reg_sub_layout (they can be looked up via component_id
   FK in reg_components or technologies)
"""

import json
from collections import defaultdict

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']
subs = regs['reg_sub_layout']['records']


def collect_field_values(obj, path='', values=None):
    """Walk object and collect values per field path."""
    if values is None:
        values = defaultdict(list)
    if isinstance(obj, dict):
        for k, v in obj.items():
            new_path = f'{path}.{k}' if path else k
            if isinstance(v, (dict, list)):
                collect_field_values(v, new_path, values)
            else:
                values[new_path].append(v)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            collect_field_values(v, f'{path}[{i}]', values)
    return values


# Collect all field values across all models
all_values = defaultdict(list)
for sub in subs:
    if not isinstance(sub, dict):
        continue
    sub_values = collect_field_values(sub)
    for path, vals in sub_values.items():
        all_values[path].extend(vals)

# Find fields with single unique value (immutable per-component data)
immutable_fields = []
for path, vals in all_values.items():
    unique_vals = set(str(v) for v in vals)
    if len(unique_vals) == 1 and len(vals) > 10:  # >10 means many models have same value
        immutable_fields.append((path, list(unique_vals)[0], len(vals)))

# Sort by number of models affected
immutable_fields.sort(key=lambda x: -x[2])

print('=' * 70)
print('=== IMMUTABLE FIELDS IN reg_sub_layout (same value across many models) ===')
print('=' * 70)
print(f'\nFound {len(immutable_fields)} fields with the SAME value across 10+ models')
print(f'\n{"Field path":<70} {"Unique val":<30} {"Models":<8}')
print('-' * 110)
for path, val, count in immutable_fields[:30]:
    path_short = path[:68] if len(path) > 68 else path
    val_short = str(val)[:28] if len(str(val)) > 28 else str(val)
    print(f'{path_short:<70} {val_short:<30} {count:<8}')

# Group by parent path to understand which groups have most duplications
print()
print('=== Top parent paths with most immutable fields ===')
parent_counts = defaultdict(int)
for path, val, count in immutable_fields:
    parts = path.split('.')
    parent = '.'.join(parts[:3]) if len(parts) >= 3 else path
    parent_counts[parent] += 1

for parent, cnt in sorted(parent_counts.items(), key=lambda x: -x[1])[:15]:
    print(f'  {parent}: {cnt} immutable fields')
