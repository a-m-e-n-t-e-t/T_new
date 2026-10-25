#!/usr/bin/env python3
"""
Deep analysis: Find reg_sub_layout fields that duplicate reg_components immutable data.

Focus: engineering.power_budget.per_subsystem and thermal_budget.per_subsystem
might contain per-component fields (efficiency_pct, heat_generation_W) that should
be in reg_components only.
"""
import json
from collections import defaultdict

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']
subs = regs['reg_sub_layout']['records']
comps = regs['reg_components']['records']

# ============================================================================
# 1. Show engineering.power_budget.per_subsystem structure for T-800
# ============================================================================
print('=' * 70)
print('=== 1. T-800 engineering.power_budget.per_subsystem ===')
print('=' * 70)

sub_t800 = next((s for s in subs if isinstance(s, dict) and s.get('identity', {}).get('model_id') == 'T-800'), None)
if sub_t800:
    eng = sub_t800.get('engineering', {})
    pb = eng.get('power_budget', {})
    per_subsystem = pb.get('per_subsystem', {})
    if isinstance(per_subsystem, dict):
        print(f'Subsystems in power_budget.per_subsystem: {list(per_subsystem.keys())}')
        # Show power_source subsystem detail
        ps = per_subsystem.get('power_source', {})
        if isinstance(ps, dict):
            print(f'\npower_source detail:')
            for k, v in ps.items():
                if isinstance(v, dict):
                    print(f'  {k}: dict ({list(v.keys())[:5]})')
                elif isinstance(v, list):
                    print(f'  {k}: list[{len(v)}]')
                else:
                    print(f'  {k}: {str(v)[:120]}')

# ============================================================================
# 2. Show thermal_budget.per_subsystem
# ============================================================================
print()
print('=' * 70)
print('=== 2. T-800 engineering.thermal_budget.per_subsystem ===')
print('=' * 70)

if sub_t800:
    eng = sub_t800.get('engineering', {})
    tb = eng.get('thermal_budget', {})
    per_subsystem = tb.get('per_subsystem', {})
    if isinstance(per_subsystem, dict):
        print(f'Subsystems in thermal_budget.per_subsystem: {list(per_subsystem.keys())}')
        # Show power_source detail
        ps = per_subsystem.get('power_source', {})
        if isinstance(ps, dict):
            print(f'\npower_source detail:')
            for k, v in ps.items():
                if isinstance(v, dict):
                    print(f'  {k}: dict ({list(v.keys())[:5]})')
                elif isinstance(v, list):
                    print(f'  {k}: list[{len(v)}]')
                else:
                    print(f'  {k}: {str(v)[:120]}')

# ============================================================================
# 3. Check if efficiency_pct in reg_sub_layout matches reg_components
# ============================================================================
print()
print('=' * 70)
print('=== 3. Compare efficiency_pct across models ===')
print('=' * 70)

# Get Stirling engine component's efficiency_pct
stirling_comp = next((c for c in comps if c.get('identity', {}).get('id') == 'comp182'), None)
stirling_eff = None
if stirling_comp:
    evolution = stirling_comp.get('additional_params', {}).get('evolution', {})
    if isinstance(evolution, dict):
        layered = evolution.get('layered_design', {})
        if isinstance(layered, dict):
            perf = layered.get('performance', {})
            if isinstance(perf, dict):
                stirling_eff = perf.get('efficiency_pct')
                stirling_carnot = perf.get('carnot_efficiency_pct')
                stirling_real = perf.get('real_efficiency_pct')
print(f'reg_components[comp182 Stirling v3] efficiency_pct: {stirling_eff}')
print(f'  carnot_efficiency_pct: {stirling_carnot}')
print(f'  real_efficiency_pct: {stirling_real}')

# Get efficiency_pct for power_source subsystem across multiple models
print()
print('reg_sub_layout power_source efficiency_pct across models:')
eff_values = []
for sub in subs:
    if not isinstance(sub, dict):
        continue
    ident = sub.get('identity', {})
    model_id = ident.get('model_id', '?')
    eng = sub.get('engineering', {})
    pb = eng.get('power_budget', {})
    per_sub = pb.get('per_subsystem', {})
    ps = per_sub.get('power_source', {}) if isinstance(per_sub, dict) else {}
    if isinstance(ps, dict):
        eff = ps.get('efficiency_pct')
        if eff is not None:
            eff_values.append((model_id, eff))

print(f'Found {len(eff_values)} models with efficiency_pct in power_budget.per_subsystem.power_source')
for mid, eff in eff_values[:15]:
    print(f'  {mid}: efficiency_pct = {eff}')

# Check if all values are the same (would indicate duplicate of component data)
if eff_values:
    unique_vals = set(e for _, e in eff_values)
    print(f'\nUnique efficiency_pct values: {unique_vals}')
    if len(unique_vals) == 1:
        print(f'  → ALL SAME — this is likely a DUPLICATE of reg_components immutable data!')
    else:
        print(f'  → DIFFERENT values — per-model aggregate (justified)')

# ============================================================================
# 4. Check heat_generation_W duplication
# ============================================================================
print()
print('=' * 70)
print('=== 4. Check heat_generation_W duplication ===')
print('=' * 70)

# Sample heat_generation_W for power_source across models
heat_values = []
for sub in subs:
    if not isinstance(sub, dict):
        continue
    ident = sub.get('identity', {})
    model_id = ident.get('model_id', '?')
    eng = sub.get('engineering', {})
    tb = eng.get('thermal_budget', {})
    per_sub = tb.get('per_subsystem', {})
    ps = per_sub.get('power_source', {}) if isinstance(per_sub, dict) else {}
    if isinstance(ps, dict):
        heat = ps.get('heat_generation_W')
        if heat is not None:
            heat_values.append((model_id, heat))

print(f'Found {len(heat_values)} models with heat_generation_W in power_source')
for mid, heat in heat_values[:15]:
    print(f'  {mid}: heat_generation_W = {heat}')

if heat_values:
    unique_vals = set(heat_values[:15])
    print(f'\nUnique heat values: {len(unique_vals)}')

# ============================================================================
# 5. Summary of immutable vs derived fields
# ============================================================================
print()
print('=' * 70)
print('=== 5. Immutable vs derived fields in reg_sub_layout ===')
print('=' * 70)

# Fields that are IMMUTABLE (per-component) — should NOT be in reg_sub_layout
immutable_fields_to_check = [
    'efficiency_pct',
    'carnot_efficiency_pct',
    'real_efficiency_pct',
    'operating_temp_c',
    'baseline_power_W',
    'baseline_pu238_kg',
    'baseline_cost_usd',
    'baseline_capsules_count',
    'spec_url',
    'specification',
]

print('Immutable per-component fields (should be ONLY in reg_components):')
for field in immutable_fields_to_check:
    # Check if field exists in reg_sub_layout
    found_in_sub = 0
    found_in_comp = 0
    for s in subs:
        blob = json.dumps(s, ensure_ascii=False)
        if f'"{field}"' in blob:
            found_in_sub += 1
    for c in comps:
        blob = json.dumps(c, ensure_ascii=False)
        if f'"{field}"' in blob:
            found_in_comp += 1
    status = ''
    if found_in_sub > 0 and found_in_comp > 0:
        status = '⚠ DUPLICATED (in both)'
    elif found_in_sub > 0:
        status = '⚠ ONLY in reg_sub_layout (should move to reg_components)'
    elif found_in_comp > 0:
        status = '✓ only in reg_components'
    else:
        status = '— not present'
    print(f'  {field}: sub={found_in_sub}, comp={found_in_comp} {status}')
