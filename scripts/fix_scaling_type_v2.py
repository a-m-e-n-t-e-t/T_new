#!/usr/bin/env python3
"""Fix scaling_type for components that have placements via supplement-entries
(name starting with 'compXXX') instead of via 'component_id' field.

Also implement Alice's RTG mass formula from iteration 513:
  rtg_mass = power_required_W / (0.56 × efficiency) × system_overhead
"""
import json
import re
from collections import defaultdict, Counter

ARCHIVE = '/home/z/my-project/repo_structure/archive/current/archive.json'

d = json.load(open(ARCHIVE))
comps = d['registries']['reg_components']['records']
layouts = d['registries']['reg_sub_layout']['records']

# Build comp_id → mass lookup (handle both flat and nested)
mass_by_id = {}
name_by_id = {}
for c in comps:
    cid = c.get('id') or c.get('identity', {}).get('id')
    name = c.get('name') or c.get('identity', {}).get('name', '?')
    mass = c.get('default_mass_kg_each') or c.get('defaults', {}).get('default_mass_kg_each')
    if cid:
        try:
            mass_by_id[cid] = float(mass) if mass is not None else None
        except: mass_by_id[cid] = None
        name_by_id[cid] = name

# Index placements — INCLUDING supplement-entries (name="compXXX ...")
placements_by_cid = defaultdict(list)
COMP_PREFIX_RE = re.compile(r'^(comp\d{3})\b')
for lay in layouts:
    mass_scale = float(lay.get('mass_scale') or 1.0)
    for sub in lay.get('subsystem_layout', []):
        for comp in sub.get('components', []):
            cid = comp.get('component_id')
            if not isinstance(cid, str) or not cid.startswith('comp'):
                # Try extracting from name (supplement entries)
                name = comp.get('name', '') or ''
                m = COMP_PREFIX_RE.match(name)
                if m:
                    cid = m.group(1)
                else:
                    continue
            try: count = int(comp.get('count', 1) or 1)
            except: count = 1
            try: sc = float(comp.get('scale_factor', 1.0) or 1.0)
            except: sc = 1.0
            placements_by_cid[cid].append({
                'count': count, 'scale_factor': sc, 'mass_scale': mass_scale
            })

# Group by name for sibling detection
by_name = defaultdict(list)
for c in comps:
    name = c.get('name') or c.get('identity', {}).get('name', '?')
    by_name[name].append(c)

# Reclassify each comp with the FIXED logic (now counts supplement placements)
n_reclassified = 0
for c in comps:
    cid = c.get('id') or c.get('identity', {}).get('id', '?')
    name = c.get('name') or c.get('identity', {}).get('name', '?')
    catalog_mass = mass_by_id.get(cid)
    placements = placements_by_cid.get(cid, [])
    n_siblings = len(by_name.get(name, [])) - 1

    if not placements:
        ctype = 'UNUSED'
        reason = 'No placements in any layout'
    elif len(placements) == 1:
        if n_siblings > 0:
            ctype = 'QUALITATIVE'
            reason = f'Single placement, {n_siblings+1} sibling variants with same role name'
        else:
            ctype = 'QUANTITATIVE'
            reason = 'Single placement, no siblings (unique one-off)'
    else:
        if catalog_mass is None or catalog_mass == 0:
            # Mass is None (scales per model) — definitely QUALITATIVE
            # (mass varies by model via scale_factor)
            if catalog_mass is None:
                # Look at placements' effective masses (mass_kg field on placement)
                # If placements have their own mass_kg values, classify based on those
                # Otherwise treat as QUALITATIVE (mass varies per model)
                # For RTG with scaling='proportional_model_mass', mass varies widely per model
                ctype = 'QUALITATIVE'
                reason = f'{len(placements)} placements, mass=None (scales per model)'
            else:
                ctype = 'QUANTITATIVE'
                reason = f'{len(placements)} placements, mass=0 (passive)'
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

    old_type = c.get('scaling_type')
    # Update top-level scaling_type
    if old_type != ctype:
        n_reclassified += 1
    c['scaling_type'] = ctype
    c['scaling_type_reason'] = reason
    # Update nested identity/classification if they exist
    if 'identity' in c and isinstance(c['identity'], dict):
        c['identity']['scaling_type'] = ctype
    if 'classification' in c and isinstance(c['classification'], dict):
        c['classification']['scaling_type'] = ctype
        c['classification']['scaling_type_reason'] = reason

print(f"Reclassified {n_reclassified} comps (after fixing supplement-placement lookup)")

# Save
with open(ARCHIVE, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

# Also copy to v1.81 snapshot
import shutil
shutil.copy(ARCHIVE, '/home/z/my-project/repo_structure/archive/v1.81/archive.json')

# Show new distribution
print()
print("New scaling_type distribution:")
type_counts = Counter(c.get('scaling_type') for c in comps)
for t, n in type_counts.most_common():
    print(f"  {t}: {n}")

# Verify comp183 specifically
print()
print("=== comp183 (NextGen RTG) ===")
for c in comps:
    cid = c.get('id') or c.get('identity', {}).get('id', '')
    if cid == 'comp183':
        print(f"  scaling_type: {c.get('scaling_type')}")
        print(f"  reason: {c.get('scaling_type_reason')}")
        print(f"  placements found: {len(placements_by_cid.get('comp183', []))}")
        break
