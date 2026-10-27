#!/usr/bin/env python3
"""
Analyze QUALITATIVE component placements in reg_placements.csv to find:
- Which placement parameters VARY per model (these stay in CSV)
- Which placement parameters are IMMUTABLE (same value across all placements of a component)
  → These can be removed from CSV and looked up from reg_components

QUALITATIVE components are those where mass/dims vary per model via scale_factor
(50 components). For these, the placement data should only contain the VARYING
parameters (count, scale_factor, computed mass_kg, etc.). The IMMUTABLE
parameters (component name, default_dims_mm, default_material_str, etc.) can
be looked up from reg_components via component_id FK.

Strategy:
1. Identify QUALITATIVE components (scaling_type=QUALITATIVE in reg_components)
2. For each QUALITATIVE component, find all placements in reg_placements.csv
3. For each placement field, check if value varies across all placements of this component
4. Identify which fields are IMMUTABLE (same value across all placements)
5. Report which fields should stay (varying) vs which can be removed (immutable)
"""

import json
import csv
from collections import defaultdict, Counter

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
CSV_PATH = '/home/z/my-project/repo_structure/archive/current/reg_placements.csv'

with open(ARCHIVE_PATH) as f:
    data = json.load(f)

comps = data['registries']['reg_components']['records']

# Build component lookup with scaling_type
comp_by_id = {}
qualitative_comps = set()
for c in comps:
    ident = c.get('identity', {})
    cid = ident.get('id')
    if cid:
        comp_by_id[cid] = c
        cls = c.get('additional_params', {}).get('classification', {})
        st = cls.get('scaling_type')
        if st == 'QUALITATIVE':
            qualitative_comps.add(cid)

print('=' * 70)
print('=== 1. QUALITATIVE components ===')
print('=' * 70)
print(f'Total QUALITATIVE components: {len(qualitative_comps)}')
print('Sample IDs:', sorted(qualitative_comps)[:15])

# ============================================================================
# 2. Load CSV and group placements by component_id
# ============================================================================
print()
print('=' * 70)
print('=== 2. Loading CSV placements ===')
print('=' * 70)

with open(CSV_PATH) as f:
    reader = csv.DictReader(f)
    csv_rows = list(reader)

print(f'Total CSV rows: {len(csv_rows)}')

# Filter to only component rows (not subsystem rows)
component_rows = [r for r in csv_rows if r['placement_type'] == 'component']
print(f'Component rows: {len(component_rows)}')

# Group placements by component_id
placements_by_comp = defaultdict(list)
for r in component_rows:
    cid = r.get('component_id')
    if cid:
        placements_by_comp[cid].append(r)

print(f'Unique components in CSV: {len(placements_by_comp)}')

# ============================================================================
# 3. For QUALITATIVE components, analyze which fields vary vs immutable
# ============================================================================
print()
print('=' * 70)
print('=== 3. Field variation analysis for QUALITATIVE components ===')
print('=' * 70)

# For each QUALITATIVE component, collect all field values per field
qual_field_analysis = {}
for cid in qualitative_comps:
    placements = placements_by_comp.get(cid, [])
    if not placements:
        continue
    field_values = defaultdict(set)
    for p in placements:
        for field, value in p.items():
            if value and value.strip():
                field_values[field].add(value.strip())
    qual_field_analysis[cid] = {
        'placements_count': len(placements),
        'field_unique_values': {f: len(vals) for f, vals in field_values.items()},
        'fields_with_variation': {f: len(vals) for f, vals in field_values.items() if len(vals) > 1},
        'immutable_fields': {f: list(vals)[0] for f, vals in field_values.items() if len(vals) == 1},
    }

print(f'\nAnalyzed {len(qual_field_analysis)} QUALITATIVE components with placements')

# ============================================================================
# 4. Aggregate: which fields are MOST OFTEN immutable across QUALITATIVE components
# ============================================================================
print()
print('=' * 70)
print('=== 4. Aggregated: which fields are usually immutable per QUALITATIVE component ===')
print('=' * 70)

# For each CSV column, count how many QUALITATIVE components have it as immutable
column_immutable_count = Counter()
column_varying_count = Counter()
column_total_count = Counter()

for cid, analysis in qual_field_analysis.items():
    for field, unique_count in analysis['field_unique_values'].items():
        column_total_count[field] += 1
        if unique_count == 1:
            column_immutable_count[field] += 1
        elif unique_count > 1:
            column_varying_count[field] += 1

print(f'\n{"CSV Column":<40} {"Total":<8} {"Immutable":<10} {"Varying":<10} {"Status"}')
print('-' * 80)
for col in sorted(column_total_count.keys(), key=lambda x: -column_total_count[x]):
    total = column_total_count[col]
    immutable = column_immutable_count[col]
    varying = column_varying_count[col]
    if immutable == total:
        status = '⚠ ALWAYS IMMUTABLE (remove from CSV)'
    elif varying == total:
        status = '✓ ALWAYS VARYING (keep in CSV)'
    elif immutable > varying:
        status = f'⚠ mostly immutable ({immutable}/{total})'
    else:
        status = f'~ mixed ({varying} varying, {immutable} immutable)'
    print(f'  {col:<40} {total:<8} {immutable:<10} {varying:<10} {status}')

# ============================================================================
# 5. Show sample analysis for one QUALITATIVE component
# ============================================================================
print()
print('=' * 70)
print('=== 5. Sample: comp021 (spine — QUALITATIVE) ===')
print('=' * 70)

sample_cid = 'comp021'
if sample_cid in qual_field_analysis:
    analysis = qual_field_analysis[sample_cid]
    print(f'Component: {sample_cid}')
    print(f'Placements count: {analysis["placements_count"]}')
    print(f'\nFields that VARY across models (KEEP in CSV):')
    for field, unique_count in analysis['fields_with_variation'].items():
        if field not in ('model_id', 'component_id'):  # these are FK, always vary
            print(f'  {field}: {unique_count} unique values')
    print(f'\nFields that are IMMUTABLE (REMOVE from CSV — lookup from reg_components):')
    for field, val in analysis['immutable_fields'].items():
        if field not in ('model_id', 'component_id'):
            print(f'  {field}: {str(val)[:60]}')

# ============================================================================
# 6. Summary of fields to remove from CSV (immutable for QUALITATIVE components)
# ============================================================================
print()
print('=' * 70)
print('=== 6. Summary: fields ALWAYS IMMUTABLE for QUALITATIVE components ===')
print('=' * 70)

always_immutable = []
for col in column_total_count:
    if column_immutable_count[col] == column_total_count[col] and col not in ('model_id', 'component_id'):
        always_immutable.append((col, column_immutable_count[col]))

print(f'\nFields that are IMMUTABLE for ALL QUALITATIVE components ({len(always_immutable)}):')
for col, cnt in sorted(always_immutable, key=lambda x: -x[1]):
    print(f'  {col}: immutable in {cnt} components')

# Save analysis to JSON for later use
analysis_output = {
    'qualitative_components_count': len(qualitative_comps),
    'qualitative_components_with_placements': len(qual_field_analysis),
    'always_immutable_fields': [c[0] for c in always_immutable],
    'field_analysis_summary': {
        col: {
            'total_components': column_total_count[col],
            'immutable_in': column_immutable_count[col],
            'varying_in': column_varying_count[col],
        }
        for col in column_total_count
    },
    'per_component_analysis': {
        cid: {
            'placements_count': a['placements_count'],
            'fields_with_variation': a['fields_with_variation'],
            'immutable_fields': a['immutable_fields'],
        }
        for cid, a in qual_field_analysis.items()
    },
}

with open('/home/z/my-project/scripts/qualitative_analysis.json', 'w') as f:
    json.dump(analysis_output, f, indent=2, ensure_ascii=False)
print(f'\nAnalysis saved to /home/z/my-project/scripts/qualitative_analysis.json')
