#!/usr/bin/env python3
"""Add scaling_type field to all components in current/archive.json (and v1.81 snapshot).

Per user request: classify each compXXX by scaling type:
  - QUANTITATIVE (количественный): same comp used in N models, only count varies
  - QUALITATIVE (качественный): comp parameters depend on model (variant per mass)
  - UNUSED: no placements

The archive has FLAT structure (fields at top level, not nested under identity/defaults).
"""
import json
import re
import os
from collections import defaultdict, Counter

ARCHIVE_CURRENT = '/home/z/my-project/repo_structure/archive/current/archive.json'
ARCHIVE_V181 = '/home/z/my-project/repo_structure/archive/v1.81/archive.json'

d = json.load(open(ARCHIVE_CURRENT))
comps = d['registries']['reg_components']['records']
layouts = d['registries']['reg_sub_layout']['records']

# Build comp_id → mass lookup
mass_by_id = {}
for c in comps:
    cid = c.get('id')
    mass = c.get('default_mass_kg_each')
    if cid:
        try:
            mass_by_id[cid] = float(mass) if mass is not None else None
        except (TypeError, ValueError):
            mass_by_id[cid] = None

# Index placements by comp_id
placements_by_cid = defaultdict(list)
for lay in layouts:
    mass_scale = float(lay.get('mass_scale') or 1.0)
    for sub in lay.get('subsystem_layout', []):
        sname = sub.get('subsystem', '?')
        for comp in sub.get('components', []):
            cid = comp.get('component_id')
            if isinstance(cid, str):
                try: count = int(comp.get('count', 1))
                except: count = 1
                try: sc = float(comp.get('scale_factor', 1.0))
                except: sc = 1.0
                placements_by_cid[cid].append({
                    'count': count,
                    'scale_factor': sc,
                    'mass_scale': mass_scale,
                    'subsystem': sname,
                })

# Group comps by name (for sibling detection)
by_name = defaultdict(list)
for c in comps:
    name = c.get('name', '?')
    by_name[name].append(c)

# Classify each comp
classification = {}
for c in comps:
    cid = c.get('id', '?')
    name = c.get('name', '?')
    catalog_mass = mass_by_id.get(cid)
    placements = placements_by_cid.get(cid, [])
    n_siblings = len(by_name.get(name, [])) - 1

    if not placements:
        ctype = 'UNUSED'
        reason = 'No placements in any layout'
    elif len(placements) == 1:
        if n_siblings > 0:
            ctype = 'QUALITATIVE'
            reason = f'Single placement, {n_siblings+1} sibling variants with same role name (model-specific instance)'
        else:
            # Single placement, unique — use QUANTITATIVE (could also be model-specific one-off)
            ctype = 'QUANTITATIVE'
            reason = 'Single placement, no siblings (unique one-off with standard unit mass)'
    else:
        # Multiple placements — check if effective mass varies
        if catalog_mass is None or catalog_mass == 0:
            ctype = 'QUANTITATIVE'
            reason = f'{len(placements)} placements, mass=0/None (passive/structural)'
        else:
            effective = [catalog_mass * p['count'] * p['scale_factor'] * p['mass_scale'] for p in placements]
            mn, mx = min(effective), max(effective)
            mean = sum(effective) / len(effective)
            if mean == 0:
                ctype = 'QUANTITATIVE'; reason = 'All zero effective mass'
            else:
                variation = (mx - mn) / mean
                if variation < 0.01:
                    ctype = 'QUANTITATIVE'
                    reason = f'{len(placements)} placements, same effective mass (var={variation*100:.2f}%)'
                else:
                    ctype = 'QUALITATIVE'
                    reason = f'{len(placements)} placements, effective mass varies (var={variation*100:.1f}%)'

    classification[cid] = (ctype, reason, catalog_mass)
    # Add scaling_type field to the comp (FLAT structure)
    c['scaling_type'] = ctype
    c['scaling_type_reason'] = reason

# Save updated archive
with open(ARCHIVE_CURRENT, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

# Also update v1.81 snapshot to match
with open(ARCHIVE_V181, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

# === Report ===
print("=" * 90)
print("ДОБАВЛЕНО ПОЛЕ scaling_type КО ВСЕМ КОМПОНЕНТАМ")
print("=" * 90)
print()
print(f"Всего компонентов: {len(comps)}")
print()

type_counts = Counter(t for t, _, _ in classification.values())
print("Распределение по типам:")
for t, n in type_counts.most_common():
    print(f"  {t:<14}: {n}")
print()

print("ПРИМЕРЫ ПО ТИПАМ:")
for target_type in ['QUANTITATIVE', 'QUALITATIVE', 'UNUSED']:
    print()
    print(f"--- {target_type} ---")
    examples = []
    for cid, (t, reason, mass) in classification.items():
        if t != target_type: continue
        c = next((c for c in comps if c.get('id') == cid), None)
        if not c: continue
        name = c.get('name', '?')
        sub_type = c.get('subsystem_type', '?')
        n_pl = len(placements_by_cid.get(cid, []))
        examples.append((cid, name, sub_type, mass, n_pl, reason))
    if target_type == 'QUANTITATIVE':
        examples.sort(key=lambda x: -x[4])  # most placements first
    elif target_type == 'QUALITATIVE':
        examples.sort(key=lambda x: -(x[3] or 0))  # largest mass first
    print(f"  {'ID':<10} {'Name':<28} {'Subsys':<16} {'Mass kg':>10} {'N plac':>7}  Reason")
    print("  " + "-" * 100)
    for cid, name, sub_type, mass, n_pl, reason in examples[:15]:
        mass_str = f'{mass:.3f}' if mass is not None else '<none>'
        print(f"  {cid:<10} {name[:28]:<28} {sub_type[:16]:<16} {mass_str:>10} {n_pl:>7}  {reason[:55]}")

# Verify scaling_type is now in the archive
print()
print("=" * 90)
print("ПРОВЕРКА ПОЛЯ В АРХИВЕ")
print("=" * 90)
with open(ARCHIVE_CURRENT) as f:
    d = json.load(f)
comps = d['registries']['reg_components']['records']
with_field = sum(1 for c in comps if 'scaling_type' in c)
print(f"Comps с scaling_type полем: {with_field}/{len(comps)}")
if with_field == len(comps):
    print("✓ Все компоненты имеют scaling_type поле")
elif with_field > 0:
    print(f"⚠️  {len(comps) - with_field} компонентов без scaling_type поля")
else:
    print("✗ НЕТ компонентов с scaling_type")

# Show sample with field
sample = next((c for c in comps if 'scaling_type' in c), None)
if sample:
    print(f"\\nПример компонента с scaling_type:")
    print(json.dumps(sample, indent=2, ensure_ascii=False)[:600])
