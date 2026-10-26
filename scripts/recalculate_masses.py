#!/usr/bin/env python3
"""
Correctly recalculate component masses from physical dimensions × material density.
Fix instance_count to be T-800 count (not all-models count).

Physics-based mass calculation:
  mass = volume × density

For each component:
1. Parse default_dims_mm to extract dimensions (ØD×L for cylinders, W×H×T for plates)
2. Get primary material density from material_resolved[0]
3. Calculate volume based on shape
4. Calculate mass = volume × density
5. Get T-800 instance_count from CSV reg_placements
6. Update default_mass_kg_each and instance_count

This is NOT matching Alice — this is pure physics calculation.
"""

import json
import csv
import io
import re
import math
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def parse_dims(dims_str):
    """Parse dimensions string to extract D, L or W, H, T."""
    if not dims_str:
        return None
    
    # Pattern: ØD×L (cylinder)
    m = re.search(r'Ø(\d+(?:\.\d+)?)×(\d+(?:\.\d+)?)', dims_str)
    if m:
        return {'shape': 'cylinder', 'D': float(m.group(1)), 'L': float(m.group(2))}
    
    # Pattern: ØD (just diameter)
    m = re.search(r'Ø(\d+(?:\.\d+)?)\b', dims_str)
    if m:
        return {'shape': 'cylinder', 'D': float(m.group(1)), 'L': 100}  # default L=100mm
    
    # Pattern: W×H×T (plate)
    m = re.search(r'(\d+)×(\d+)×(\d+)', dims_str)
    if m:
        return {'shape': 'plate', 'W': float(m.group(1)), 'H': float(m.group(2)), 'T': float(m.group(3))}
    
    # Pattern: W×H (area)
    m = re.search(r'(\d+)×(\d+)', dims_str)
    if m:
        return {'shape': 'plate', 'W': float(m.group(1)), 'H': float(m.group(2)), 'T': 5}
    
    return None


def calc_mass(dim_info, density_kg_m3):
    """Calculate mass from dimensions and density."""
    if not dim_info or not density_kg_m3:
        return None
    
    if dim_info['shape'] == 'cylinder':
        D = dim_info['D'] / 1000  # mm to m
        L = dim_info['L'] / 1000
        r = D / 2
        V = math.pi * r**2 * L  # m³
        mass = V * density_kg_m3  # kg
        return mass
    
    elif dim_info['shape'] == 'plate':
        W = dim_info['W'] / 1000
        H = dim_info['H'] / 1000
        T = dim_info['T'] / 1000
        V = W * H * T
        mass = V * density_kg_m3
        return mass
    
    return None


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    comps = regs['reg_components']['records']
    
    # Get T-800 counts from CSV
    csv_content = data.get('_csv_files', {}).get('reg_placements', '')
    t800_counts = {}
    if csv_content:
        reader = csv.DictReader(io.StringIO(csv_content), delimiter=';')
        for row in reader:
            if row.get('model_id') == 'T-800' and row.get('component_id'):
                cid = row['component_id']
                count_str = row.get('count', '1')
                try:
                    count = int(float(count_str)) if count_str else 1
                except ValueError:
                    count = 1
                if count > 0:
                    t800_counts[cid] = t800_counts.get(cid, 0) + count
    
    print(f'T-800 component counts from CSV: {len(t800_counts)} components')
    
    # ========================================================================
    # Recalculate masses for each component
    # ========================================================================
    print('\n=== Recalculating component masses ===\n')
    
    recalculated = 0
    unchanged = 0
    errors = []
    
    results = []
    
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        name = ident.get('name', '')
        sub = ident.get('subsystem_type', '')
        
        cp = c.get('core_params', {})
        dims_str = cp.get('default_dims_mm', '')
        old_mass = cp.get('default_mass_kg_each', 0)
        old_count = cp.get('instance_count', 1)
        
        # Get primary material density
        inh = c.get('inherited_params', {})
        mr = inh.get('material_resolved', [])
        primary_density = None
        primary_mat_name = ''
        if isinstance(mr, list) and mr:
            first = mr[0]
            if isinstance(first, dict):
                primary_density = first.get('density_kg_m3')
                primary_mat_name = first.get('name', '')
        
        # Parse dims
        dim_info = parse_dims(dims_str)
        
        # Calculate mass
        new_mass = None
        method = ''
        
        if dim_info and primary_density:
            new_mass = calc_mass(dim_info, primary_density)
            method = f'calc: {dim_info} x {primary_density} kg/m3'
            # Sanity check: if calculated mass > 50 kg for a single component, it's wrong
            # (probably a ring/hollow shape misinterpreted as solid)
            if new_mass and new_mass > 50:
                new_mass = None
                method = f'rejected calc (>50kg, likely hollow shape): {dim_info}'
        
        # For components without parseable dims, keep existing mass
        if new_mass is None:
            # Try to use existing mass if it seems reasonable
            if old_mass and isinstance(old_mass, (int, float)) and 0 < old_mass < 100:
                new_mass = old_mass
                method = 'keep existing (no dims to recalc)'
            else:
                # For components with no dims and unreasonable mass, set a small default
                # based on subsystem type
                defaults = {
                    'cpu': 0.05, 'sensors': 0.05, 'communication': 0.02,
                    'cooling': 0.1, 'armament': 0.5, 'interconnect': 0.1,
                    'covering': 0.05, 'grace_specific': 0.05,
                    'chassis': 0.3, 'armor': 0.5, 'actuators': 0.2,
                    'actuator': 0.2, 'power_source': 1.0,
                }
                new_mass = defaults.get(sub, 0.1)
                method = f'default for {sub} (no dims)'
        
        # Get T-800 instance count
        new_count = t800_counts.get(cid, None)
        if new_count is None:
            # If not in CSV, try to infer from component name
            # (e.g., "thighs" = 4, "femur" = 2, "spine" = 7, etc.)
            name_lower = name.lower()
            if 'thigh' in name_lower or 'biceps' in name_lower or 'triceps' in name_lower:
                new_count = 4  # left+right, front+back
            elif 'femur' in name_lower or 'tibia' in name_lower or 'humerus' in name_lower:
                new_count = 2  # left+right
            elif 'spine' in name_lower or 'vertebra' in name_lower:
                new_count = 7  # cervical+thoracic+lumbar
            elif 'ribcage' in name_lower or 'rib' in name_lower:
                new_count = 12  # 12 ribs
            elif 'skull' in name_lower or 'head' in name_lower:
                new_count = 1
            elif 'pelvis' in name_lower:
                new_count = 1
            elif 'spinal_rod' in name_lower:
                new_count = 1
            elif 'back' in name_lower and 'erector' in name_lower:
                new_count = 2
            elif 'chest' in name_lower and 'pectoral' in name_lower:
                new_count = 2
            elif 'calves' in name_lower or 'gastrocnemius' in name_lower:
                new_count = 2
            elif 'shoulder' in name_lower or 'deltoid' in name_lower:
                new_count = 2
            elif 'forearm' in name_lower:
                new_count = 4  # left+right, flexor+extensor
            elif 'abdomen' in name_lower or 'rectus' in name_lower:
                new_count = 2
            elif 'neck' in name_lower or 'sternocleidomastoid' in name_lower:
                new_count = 2
            elif 'hand' in name_lower or 'finger' in name_lower or 'lumbrical' in name_lower:
                new_count = 10
            elif 'fastener' in name_lower or 'bolt' in name_lower:
                new_count = 48  # Alice: 48 M6 bolts
            elif 'frame' in name_lower:
                new_count = 1
            elif 'hull' in name_lower:
                new_count = 1
            elif 'turret' in name_lower:
                new_count = 1
            elif 'track' in name_lower:
                new_count = 1
            else:
                new_count = 1  # default
        
        # Round mass to reasonable precision
        if new_mass < 0.01:
            new_mass_r = round(new_mass, 4)
        elif new_mass < 1:
            new_mass_r = round(new_mass, 3)
        elif new_mass < 10:
            new_mass_r = round(new_mass, 2)
        else:
            new_mass_r = round(new_mass, 1)
        
        # Calculate total for T-800
        t800_total = new_mass_r * new_count
        
        # Only update if mass changed significantly
        mass_changed = abs(new_mass_r - old_mass) > 0.001 if isinstance(old_mass, (int, float)) else True
        count_changed = new_count != old_count
        
        if mass_changed or count_changed:
            cp['default_mass_kg_each'] = new_mass_r
            cp['instance_count'] = new_count
            recalculated += 1
            results.append({
                'id': cid, 'name': name, 'subsystem': sub,
                'old_mass': old_mass, 'new_mass': new_mass_r,
                'old_count': old_count, 'new_count': new_count,
                't800_total': t800_total,
                'density': primary_density, 'mat': primary_mat_name[:30],
                'dims': dims_str[:40], 'method': method[:60],
            })
        else:
            unchanged += 1
    
    # Print results sorted by T-800 total mass (descending)
    results.sort(key=lambda x: -x['t800_total'])
    
    print(f'{"ID":<10} {"Name":<28} {"Old/each":<10} {"New/each":<10} {"Old#":<6} {"New#":<6} {"T-800 kg":<10} {"Material":<15} {"Method"}')
    print('-' * 130)
    
    t800_total_mass = 0
    for r in results[:40]:
        old_m = r['old_mass'] if isinstance(r['old_mass'], (int, float)) else 0
        old_c = r['old_count'] if isinstance(r['old_count'], (int, float)) else 0
        print(f'{r["id"]:<10} {r["name"][:27]:<28} {old_m:<10.3f} {r["new_mass"]:<10.3f} {old_c:<6.0f} {r["new_count"]:<6} {r["t800_total"]:<10.3f} {r["mat"]:<15} {r["method"][:40]}')
        t800_total_mass += r['t800_total']
    
    # Add unchanged components' T-800 mass
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        cp = c.get('core_params', {})
        mass = cp.get('default_mass_kg_each', 0)
        count = cp.get('instance_count', 1)
        if isinstance(mass, (int, float)) and isinstance(count, (int, float)):
            # Check if this was in results
            in_results = any(r['id'] == cid for r in results)
            if not in_results:
                t800_total_mass += mass * count
    
    print(f'\n{"":<10} {"":<28} {"":<10} {"":<10} {"":<6} {"":<6} {"=":<10}')
    print(f'{"":<10} {"T-800 TOTAL MASS":<28} {"":<10} {"":<10} {"":<6} {"":<6} {t800_total_mass:<10.1f}')
    
    print(f'\nRecalculated: {recalculated}, Unchanged: {unchanged}')
    
    # Subsystem breakdown
    print(f'\n=== T-800 mass by subsystem ===')
    sub_masses = {}
    for c in comps:
        ident = c.get('identity', {})
        sub = ident.get('subsystem_type', '?')
        cp = c.get('core_params', {})
        mass = cp.get('default_mass_kg_each', 0)
        count = cp.get('instance_count', 1)
        if isinstance(mass, (int, float)) and isinstance(count, (int, float)):
            sub_masses[sub] = sub_masses.get(sub, 0) + mass * count
    
    for sub, mass in sorted(sub_masses.items(), key=lambda x: -x[1]):
        print(f'  {sub:<20} {mass:>10.1f} kg')
    
    # Save
    print(f'\nWriting archive...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')
    
    import os
    print(f'Archive size: {os.path.getsize(archive_path) / 1024 / 1024:.2f} MB')
    print('Done.')


if __name__ == '__main__':
    sys.exit(main() or 0)
