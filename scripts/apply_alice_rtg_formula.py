#!/usr/bin/env python3
"""Implement Alice's RTG mass formula from iteration 513.

Per dialog iteration #513 (2026-10-23):
  Alice v10.1 uses: rtg_mass = power_required_W / (0.56 × efficiency) × system_overhead
  Where:
    - Pu-238 specific power: 0.56 W/g (thermal)
    - Stirling efficiency: 37%
    - System overhead: 6× (casing + TEG + radiator)

For T-800 (782W): 782 / (0.56 × 0.37) × 6 = 22.6 kg total RTG system
For T-1000 (less power): proportionally less Pu-238 → less mass

This REPLACES the previous approach (rtg_mass = model_mass × 10%) with
Alice's power-requirement-driven approach.
"""
import json
import re
from collections import defaultdict

ARCHIVE = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Alice's RTG formula constants (per iteration 513)
PU238_SPECIFIC_POWER_W_PER_G = 0.56  # thermal watts per gram of Pu-238
STIRLING_EFFICIENCY = 0.37  # 37%
SYSTEM_OVERHEAD = 6  # casing + TEG + radiator multiplier

def compute_rtg_mass_kg(power_required_W):
    """Alice's formula: returns total RTG system mass in kg."""
    if not power_required_W or power_required_W <= 0:
        return None
    pu238_mass_g = power_required_W / (PU238_SPECIFIC_POWER_W_PER_G * STIRLING_EFFICIENCY)
    pu238_mass_kg = pu238_mass_g / 1000
    total_rtg_mass_kg = pu238_mass_kg * SYSTEM_OVERHEAD
    return round(total_rtg_mass_kg, 2)

def compute_rtg_power_W(rtg_mass_kg):
    """Inverse: from RTG mass, compute electrical power output."""
    if not rtg_mass_kg or rtg_mass_kg <= 0:
        return None
    pu238_mass_kg = rtg_mass_kg / SYSTEM_OVERHEAD
    pu238_mass_g = pu238_mass_kg * 1000
    power_thermal_W = pu238_mass_g * PU238_SPECIFIC_POWER_W_PER_G
    power_electrical_W = power_thermal_W * STIRLING_EFFICIENCY
    return round(power_electrical_W, 2)

d = json.load(open(ARCHIVE))
layouts = d['registries']['reg_sub_layout']['records']
comps = d['registries']['reg_components']['records']

# Find comp183 (NextGen RTG) and update its scaling metadata
for c in comps:
    cid = c.get('id') or c.get('identity', {}).get('id', '')
    if cid == 'comp183':
        defaults = c.setdefault('defaults', {})
        defaults['scaling'] = 'power_requirement_driven'
        defaults['scaling_formula'] = 'rtg_mass = power_required_W / (0.56 × 0.37) × 6'
        defaults['scaling_constants'] = {
            'pu238_specific_power_W_per_g': PU238_SPECIFIC_POWER_W_PER_G,
            'stirling_efficiency': STIRLING_EFFICIENCY,
            'system_overhead': SYSTEM_OVERHEAD,
            'source': 'Alice v10.1 (1-10.html, iteration 513, 2026-10-23)',
            'note': 'Power-requirement-driven: bigger power need → more Pu-238 → more mass'
        }
        defaults['_alice_formula_applied'] = '2026-10-24 (iteration 513 implementation)'
        # Clear the static default_mass_kg_each (mass is per-model)
        defaults['default_mass_kg_each'] = None
        break

# Walk all layouts and update comp183 placements with Alice's formula
n_updated = 0
sample_updates = []
for lay in layouts:
    mid = lay.get('model_id') or lay.get('identity', {}).get('model_id', '?')
    # Get model's CONSUMED power (exclude power_source which generates)
    # Sum total_power_W per subsystem, EXCLUDING power_source
    total_consumed_W = 0.0
    for sub in lay.get('subsystem_layout', []):
        sname = sub.get('subsystem', '?')
        if sname == 'power_source':
            continue  # power_source GENERATES, doesn't consume
        try:
            p = float(sub.get('total_power_W') or 0)
        except (TypeError, ValueError):
            p = 0
        total_consumed_W += p
    
    # Compute Alice's RTG mass for this model
    new_rtg_mass = compute_rtg_mass_kg(total_consumed_W)
    new_rtg_power = compute_rtg_power_W(new_rtg_mass) if new_rtg_mass else None
    
    # Find comp183 placements in this layout and update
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
            # Update placement with Alice's formula values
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
                'applied_date': '2026-10-24'
            }
            n_updated += 1
            if len(sample_updates) < 10:
                sample_updates.append({
                    'model': mid, 'consumed_W': total_consumed_W,
                    'old_mass': old_mass, 'new_mass': new_rtg_mass,
                    'old_power': old_power, 'new_power': new_rtg_power
                })

# Save
with open(ARCHIVE, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

# Also update v1.81 snapshot
import shutil
shutil.copy(ARCHIVE, '/home/z/my-project/repo_structure/archive/v1.81/archive.json')

# Report
print("=" * 80)
print("ALICE's RTG MASS FORMULA APPLIED (iteration 513)")
print("=" * 80)
print(f"Formula: rtg_mass = power_required_W / (0.56 × 0.37) × 6")
print(f"  Pu-238 specific power: 0.56 W/g")
print(f"  Stirling efficiency: 37%")
print(f"  System overhead: 6×")
print()
print(f"Updated {n_updated} comp183 placements in reg_sub_layout")
print()
print("Sample updates:")
print(f"  {'Model':<14} {'ConsW':>8} {'Old mass':>10} {'New mass':>10} {'Old power':>10} {'New power':>10}")
print("  " + "-" * 70)
for u in sample_updates:
    print(f"  {u['model']:<14} {u['consumed_W']:>8.1f} {str(u['old_mass']):>10} {str(u['new_mass']):>10} {str(u['old_power']):>10} {str(u['new_power']):>10}")
