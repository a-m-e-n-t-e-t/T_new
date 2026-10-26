#!/usr/bin/env python3
"""
Analyze current hierarchy and propose the new 3-level structure:

Proposed hierarchy:
  models → subsystems (with instance count)
    subsystems → QUANTITATIVE components (direct FK + count)
    subsystems → QUALITATIVE components (via reg_sub_layout variant + count)

Analysis:
1. What's in the current `subsystems` registry?
2. What's in the current `models` registry? (does it reference subsystems?)
3. What's the current reg_components instance_count distribution?
4. Map: which components belong to which subsystem?
5. Which are QUANTITATIVE (direct ref) vs QUALITATIVE (sub_layout variant)?
"""
import json
import csv
import io
from collections import defaultdict

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']

print('=' * 80)
print('=== CURRENT HIERARCHY ANALYSIS ===')
print('=' * 80)

# ============================================================================
# 1. Subsystems registry
# ============================================================================
print('\n[1] Subsystems registry (current)')
subs = regs['subsystems']['records']
print(f'  Total: {len(subs)} records')
for s in subs:
    ident = s.get('identity', {})
    sid = ident.get('id', '')
    name = ident.get('name', '')
    cat = ident.get('category', '')
    cp = s.get('core_params', {})
    print(f'  {sid}: {name} (category={cat})')
    # Check if subsystem references any components
    if 'component_refs' in s:
        print(f'    HAS component_refs (new field)')
    print(f'    core_params keys: {list(cp.keys())[:8]}')

# ============================================================================
# 2. Models registry — does it reference subsystems?
# ============================================================================
print('\n[2] Models registry (current)')
mdls = regs['models']['records']
print(f'  Total: {len(mdls)} records')
m0 = mdls[0]
print(f'  Sample (T-800) keys: {list(m0.keys())}')
# Check if models have subsystem references
has_subsystem_ref = 'subsystems' in m0 or 'subsystem_refs' in m0
print(f'  Has subsystem references: {has_subsystem_ref}')

# ============================================================================
# 3. Component → subsystem_type mapping
# ============================================================================
print('\n[3] Component → subsystem_type mapping')
comps = regs['reg_components']['records']
comp_by_sub = defaultdict(list)
for c in comps:
    ident = c.get('identity', {})
    sub_type = ident.get('subsystem_type', '?')
    cls = c.get('additional_params', {}).get('classification', {})
    st = cls.get('scaling_type', '?')
    cp = c.get('core_params', {})
    count = cp.get('instance_count', 0)
    mass = cp.get('default_mass_kg_each', 0)
    comp_by_sub[sub_type].append({
        'id': ident.get('id', ''),
        'name': ident.get('name', ''),
        'scaling_type': st,
        'instance_count': count,
        'mass_each': mass,
        't800_mass': mass * count if isinstance(mass, (int, float)) and isinstance(count, (int, float)) else 0,
    })

# Map subsystem_type to subsystem registry ID
sub_type_to_sub_id = {
    'chassis': 'sub001',
    'armor': 'sub003',
    'cpu': 'sub004',
    'actuators': 'sub005',
    'actuator': 'sub005',
    'communication': 'sub006',
    'armament': 'sub007',
    'sensors': 'sub008',
    'cooling': 'sub009',
    'covering': 'sub010',
    'interconnect': 'sub011',
    'power_source': 'sub002',
    'grace_specific': 'sub013',
    'camouflage': 'sub012',
}

print(f'\n  {"Subsystem Type":<20} {"Sub ID":<8} {"Total Comps":<12} {"QUANT":<8} {"QUAL":<8} {"UNUSED":<8} {"T-800 mass"}')
print('-' * 80)
for sub_type in sorted(comp_by_sub.keys()):
    comp_list = comp_by_sub[sub_type]
    quants = [c for c in comp_list if c['scaling_type'] == 'QUANTITATIVE' and c['instance_count'] > 0]
    quals = [c for c in comp_list if c['scaling_type'] == 'QUALITATIVE']
    unused = [c for c in comp_list if c['scaling_type'] == 'UNUSED' or c['instance_count'] == 0]
    t800_mass = sum(c['t800_mass'] for c in comp_list)
    sub_id = sub_type_to_sub_id.get(sub_type, '?')
    print(f'  {sub_type:<20} {sub_id:<8} {len(comp_list):<12} {len(quants):<8} {len(quals):<8} {len(unused):<8} {t800_mass:.1f} kg')

# ============================================================================
# 4. Proposed new hierarchy
# ============================================================================
print('\n[4] PROPOSED NEW HIERARCHY')
print('=' * 80)
print("""
NEW 3-LEVEL STRUCTURE:

Level 1: MODELS
  - identity: id, name, category, manufacturer
  - subsystem_refs: [{subsystem_id, instance_count}]  ← NEW
    e.g., T-800: [
      {subsystem_id: "sub001", count: 1},  // chassis
      {subsystem_id: "sub003", count: 1},  // armor
      {subsystem_id: "sub005", count: 1},  // actuators
      {subsystem_id: "sub002", count: 1},  // power_source
      ...
    ]

Level 2: SUBSYSTEMS
  - identity: id, name, category
  - quantitative_components: [{component_id, count}]  ← NEW
    e.g., sub001 (chassis): [
      {component_id: "comp010", count: 2},  // femur L+R
      {component_id: "comp013", count: 2},  // humerus L+R
      {component_id: "comp022", count: 2},  // tibia L+R
      {component_id: "comp021", count: 7},  // spine vertebrae
      {component_id: "comp009", count: 12}, // ball_socket_joints
      ...
    ]
  - qualitative_components: [{component_id, default_count}]  ← NEW
    e.g., sub005 (actuators): [
      {component_id: "comp061", count: 4},   // McKibben thighs
      {component_id: "comp062", count: 2},   // McKibben back
      {component_id: "comp090", count: 2},  // SMA knees
      {component_id: "comp100", count: 1},  // HALVE left knee
      ...
    ]
  - qualitative_variant_ref: "reg_sub_layout"  ← points to where per-model variants live

Level 3: REG_COMPONENTS (unchanged)
  - identity: id, name, subsystem_type, scaling_type
  - core_params: default_mass_kg_each, default_dims_mm, etc.
  - QUANTITATIVE: same component, count varies per subsystem
  - QUALITATIVE: component varies per model (via reg_sub_layout scale_factor)

KEY DIFFERENCE FROM CURRENT:
  - Models DON'T contain component placements directly
  - Subsystems OWN their component composition
  - QUANTITATIVE: subsystem → component (direct FK + count)
  - QUALITATIVE: subsystem → reg_sub_layout → component (per-model variant + count)
  - reg_sub_layout stores ONLY per-model variants (scale_factor) for QUALITATIVE
  - reg_components instance_count moves to subsystems.quantitative_components.count
""")

# ============================================================================
# 5. Show what the new subsystems structure would look like
# ============================================================================
print('[5] NEW subsystems structure (preview)')

for sub_type in ['chassis', 'armor', 'actuators', 'power_source']:
    comp_list = comp_by_sub[sub_type]
    quants = [c for c in comp_list if c['scaling_type'] == 'QUANTITATIVE' and c['instance_count'] > 0]
    quals = [c for c in comp_list if c['scaling_type'] == 'QUALITATIVE']
    sub_id = sub_type_to_sub_id.get(sub_type, '?')
    
    print(f'\n  --- {sub_id} ({sub_type}) ---')
    print(f'  quantitative_components ({len(quants)}):')
    for c in quants[:10]:
        print(f'    {c["id"]}: {c["name"][:25]} × {c["instance_count"]} ({c["mass_each"]} kg each = {c["t800_mass"]:.3f} kg)')
    if len(quants) > 10:
        print(f'    ... +{len(quants)-10} more')
    print(f'  qualitative_components ({len(quals)}):')
    for c in quals[:10]:
        print(f'    {c["id"]}: {c["name"][:25]} × {c["instance_count"]} ({c["mass_each"]} kg each = {c["t800_mass"]:.3f} kg)')
    if len(quals) > 10:
        print(f'    ... +{len(quals)-10} more')
