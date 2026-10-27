#!/usr/bin/env python3
"""Fix 2 unimplemented items from restored iterations:

1. Iteration 520: Mark canon fields as canon_reference_only
   - Layouts have derived_mass_kg/derived_power_W/derived_heat_W (engineering truth)
   - But total_mass (canon) is NOT marked as canon_reference_only
   - Need to add _total_mass_canon_reference_only = True flag to all 167 layouts
   - Also add canon_reference_mass_kg field (copy of total_mass for clarity)

2. Iteration 524: Fix NHA-10 canon mass typo
   - canon_reference_mass_kg shows 10511132.0 kg (still the typo!)
   - Should be 10511 kg (4 extra zeros removed)
"""
import json
import re
import shutil
from collections import Counter

ARCHIVE = '/home/z/my-project/repo_structure/archive/current/archive.json'

d = json.load(open(ARCHIVE))
layouts = d['registries']['reg_sub_layout']['records']

# === Fix 1: Mark canon as reference_only ===
n_marked = 0
for lay in layouts:
    phys = lay.get('physical', {})
    # Get current total_mass (canon value)
    total_mass_raw = phys.get('total_mass') or lay.get('total_mass')
    if total_mass_raw is not None:
        # Mark as canon_reference_only
        phys['_total_mass_canon_reference_only'] = True
        phys['canon_reference_mass_kg'] = total_mass_raw
        phys['canon_reference_mass_kg_source'] = 'canon (films/wiki) — informational only, not engineering truth'
        # Ensure derived fields exist
        if 'derived_mass_kg' not in phys:
            # Compute derived mass from subsystems
            em = 0.0
            for sub in lay.get('subsystem_layout', []):
                try: em += float(sub.get('total_mass_kg') or 0)
                except: pass
            phys['derived_mass_kg'] = round(em, 3)
            phys['derived_mass_kg_source'] = 'Σ subsystems.total_mass_kg (engineering-derived)'
        # Mark per-subsystem canon fields
        for sub in lay.get('subsystem_layout', []):
            if sub.get('mass_kg') is not None:
                sub['_mass_kg_canon_reference_only'] = True
            if sub.get('base_mass_kg') is not None:
                sub['_base_mass_kg_canon_reference_only'] = True
        n_marked += 1

print(f"Fix 1: Marked {n_marked} layouts with canon_reference_only flag")
print(f"  _total_mass_canon_reference_only=True added to physical")
print(f"  canon_reference_mass_kg field added (copy of total_mass)")
print(f"  Per-subsystem _mass_kg_canon_reference_only=True for mass_kg/base_mass_kg")
print()

# === Fix 2: Fix NHA-10 canon mass typo ===
n_fixed = 0
for lay in layouts:
    mid = lay.get('model_id') or lay.get('identity', {}).get('model_id', '?')
    if mid != 'NHA-10':
        continue
    phys = lay.get('physical', {})
    canon_raw = phys.get('canon_reference_mass_kg') or phys.get('total_mass')
    print(f"Fix 2: NHA-10 canon mass check")
    print(f"  Current canon_reference_mass_kg: {canon_raw}")
    
    # If it's still the typo (10511132 or similar)
    if isinstance(canon_raw, str):
        m = re.search(r'(\d+(?:\.\d+)?)', canon_raw)
        if m:
            canon_num = float(m.group(1))
            if canon_num > 100000:  # clearly the typo
                new_canon = canon_num / 1000  # Remove 3 extra zeros (10511132 → 10511)
                new_canon_str = f"{int(new_canon)} кг"
                phys['canon_reference_mass_kg'] = new_canon_str
                phys['total_mass'] = new_canon_str
                phys['_nha10_typo_fixed'] = f'canon total_mass {canon_num} → {int(new_canon)} (3 extra zeros removed)'
                n_fixed += 1
                print(f"  ✓ Fixed: {canon_num} → {int(new_canon)} kg")
    elif isinstance(canon_raw, (int, float)) and canon_raw > 100000:
        new_canon = canon_raw / 1000
        phys['canon_reference_mass_kg'] = f"{int(new_canon)} кг"
        phys['total_mass'] = f"{int(new_canon)} кг"
        phys['_nha10_typo_fixed'] = f'canon total_mass {canon_raw} → {int(new_canon)} (3 extra zeros removed)'
        n_fixed += 1
        print(f"  ✓ Fixed: {canon_raw} → {int(new_canon)} kg")

if n_fixed == 0:
    # Check if already fixed
    canon_raw = lay.get('physical', {}).get('canon_reference_mass_kg')
    print(f"  Already fixed or no typo found: canon = {canon_raw}")
print()

# Save
with open(ARCHIVE, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=1)
shutil.copy(ARCHIVE, '/home/z/my-project/repo_structure/archive/v1.81/archive.json')
print(f"✓ Archive saved (current/ and v1.81/)")

# === Verify ===
print()
print("=" * 70)
print("ПРОВЕРКА ПОСЛЕ ФИКСА")
print("=" * 70)
# Check Fix 1
n_marked_after = sum(1 for lay in layouts 
    if lay.get('physical', {}).get('_total_mass_canon_reference_only'))
print(f"Layouts с _total_mass_canon_reference_only: {n_marked_after}/{len(layouts)}")

# Check Fix 2
for lay in layouts:
    if lay.get('identity', {}).get('model_id') == 'NHA-10':
        phys = lay.get('physical', {})
        print(f"NHA-10 canon total_mass: {phys.get('total_mass')}")
        print(f"NHA-10 canon_reference_mass_kg: {phys.get('canon_reference_mass_kg')}")
        print(f"NHA-10 derived_mass_kg: {phys.get('derived_mass_kg')}")
        break
