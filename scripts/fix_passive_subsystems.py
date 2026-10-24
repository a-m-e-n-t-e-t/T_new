#!/usr/bin/env python3
"""Fix passive subsystems (chassis, armor, covering) that incorrectly have power values.

These subsystems are STRUCTURAL — frame, plates, skin — and should consume ZERO power.
The 700W on chassis is a leftover bug from a previous script.

After fixing, re-apply Alice's RTG formula with corrected consumed power.
"""
import json
import re
import shutil
from collections import defaultdict

ARCHIVE = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Passive subsystems (structural only, no power consumption)
PASSIVE_SUBSYSTEMS = {'chassis', 'armor', 'covering', 'interconnect'}

# Alice's RTG formula constants
PU238_SPECIFIC_POWER_W_PER_G = 0.56
STIRLING_EFFICIENCY = 0.37
SYSTEM_OVERHEAD = 6

def compute_rtg_mass_kg(power_required_W):
    if not power_required_W or power_required_W <= 0:
        return None
    pu238_mass_g = power_required_W / (PU238_SPECIFIC_POWER_W_PER_G * STIRLING_EFFICIENCY)
    return round(pu238_mass_g / 1000 * SYSTEM_OVERHEAD, 2)

def compute_rtg_power_W(rtg_mass_kg):
    if not rtg_mass_kg or rtg_mass_kg <= 0:
        return None
    pu238_mass_kg = rtg_mass_kg / SYSTEM_OVERHEAD
    return round(pu238_mass_kg * 1000 * PU238_SPECIFIC_POWER_W_PER_G * STIRLING_EFFICIENCY, 2)

d = json.load(open(ARCHIVE))
layouts = d['registries']['reg_sub_layout']['records']

# Step 1: Fix passive subsystems' power values
n_fixed = 0
for lay in layouts:
    for sub in lay.get('subsystem_layout', []):
        sname = sub.get('subsystem', '?')
        if sname not in PASSIVE_SUBSYSTEMS:
            continue
        old_p = sub.get('total_power_W')
        old_h = sub.get('total_heat_W')
        # Passive subsystems should have 0 power and 0 heat
        if old_p and float(old_p) > 0:
            sub['_passive_power_fix'] = {'old_total_power_W': old_p, 'old_total_heat_W': old_h, 'reason': f'{sname} is structural (passive) — should not consume power'}
            sub['total_power_W'] = 0.0
            sub['total_heat_W'] = 0.0
            n_fixed += 1

print(f"Step 1: Fixed {n_fixed} passive subsystems (set power/heat to 0)")

# Step 2: Re-apply Alice's RTG formula with corrected consumed power
n_rtg_updated = 0
sample_updates = []
for lay in layouts:
    mid = lay.get('model_id') or lay.get('identity', {}).get('model_id', '?')
    # Compute CONSUMED power (exclude power_source and passive subsystems)
    total_consumed_W = 0.0
    for sub in lay.get('subsystem_layout', []):
        sname = sub.get('subsystem', '?')
        if sname == 'power_source':
            continue  # Generates, doesn't consume
        try:
            p = float(sub.get('total_power_W') or 0)
        except: p = 0
        total_consumed_W += p
    
    new_rtg_mass = compute_rtg_mass_kg(total_consumed_W)
    new_rtg_power = compute_rtg_power_W(new_rtg_mass) if new_rtg_mass else None
    
    # Find comp183 placements and update
    for sub in lay.get('subsystem_layout', []):
        if sub.get('subsystem') != 'power_source':
            continue
        for comp in sub.get('components', []):
            cid = comp.get('component_id')
            name = comp.get('name', '') or ''
            is_comp183 = (cid == 'comp183' or
                         (cid is None and re.match(r'^comp183\b', name)))
            if not is_comp183:
                continue
            old_mass = comp.get('mass_kg')
            old_power = comp.get('power_W')
            comp['mass_kg'] = new_rtg_mass
            comp['power_W'] = new_rtg_power
            comp['_alice_formula_applied'] = {
                'old_mass_kg': old_mass,
                'old_power_W': old_power,
                'new_mass_kg': new_rtg_mass,
                'new_power_W': new_rtg_power,
                'formula': 'rtg_mass = consumed_power_W / 0.2072 × 6 (Alice v10.1)',
                'model_consumed_power_W': round(total_consumed_W, 2),
                'applied_date': '2026-10-24',
                'note': 'Passive subsystems (chassis, armor, covering, interconnect) excluded from power consumption'
            }
            n_rtg_updated += 1
            if len(sample_updates) < 10:
                sample_updates.append({
                    'model': mid, 'consumed_W': total_consumed_W,
                    'new_mass': new_rtg_mass, 'new_power': new_rtg_power
                })

print(f"Step 2: Re-applied Alice's RTG formula to {n_rtg_updated} placements")
print()
print("Sample updates (with chassis=0 fix):")
print(f"  {'Model':<14} {'ConsW':>8} {'New RTG mass':>14} {'New RTG power':>14}")
print("  " + "-" * 55)
for u in sample_updates:
    print(f"  {u['model']:<14} {u['consumed_W']:>8.1f} {str(u['new_mass']):>14} {str(u['new_power']):>14}")

# Save
with open(ARCHIVE, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
shutil.copy(ARCHIVE, '/home/z/my-project/repo_structure/archive/v1.81/archive.json')
print()
print("✓ Archive saved (current/ and v1.81/)")
