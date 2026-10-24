#!/usr/bin/env python3
"""
Verify comp061-070 McKibben actuator engineering reality at 7 MPa hydraulic.

For a real hydraulic McKibben PAM:
- Pressure: 4-7 MPa (typical, IEEE ROBIO 2009 Sangian et al)
- Force: F = P × π × r² × k where k ≈ 0.5-0.7 (weave coefficient)
- Density: ~0.3-0.5 g/cm³ (braided Kevlar sleeve + bladder, real-world commercial PAMs)
- For ØD×L mm: V_cylinder = π × (D/2)² × L  (mm³)
              V_cm³ = V_cylinder / 1000
              ρ = mass_g / V_cm³  (realistic range: 0.1-1.5 g/cm³)

This script verifies all comp061-070 components are realistic for 7 MPa hydraulic.
"""

import json
import re
import math
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
PRESSURE_MPA = 7.0  # The 7 MPa hydraulic McKibben (engineering truth in archive)
WEAVE_K = 0.67      # Weave coefficient (typical for McKibben braided sleeve)


def main():
    archive_path = Path(ARCHIVE_PATH)
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)
    regs = data['registries']

    print('=== comp061-070 McKibben actuator verification (7 MPa hydraulic) ===\n')
    header = f"{'ID':<8} {'Part':<35} {'D×L mm':<14} {'Mass g':<8} {'V_cm³':<10} {'ρ g/cm³':<10} {'F_kN':<8}"
    print(header)
    print('-' * len(header))

    issues = []
    for r in regs['reg_components']['records']:
        ident = r.get('identity', {})
        cid = ident.get('id', '')
        if cid not in ('comp061', 'comp062', 'comp063', 'comp064', 'comp065',
                       'comp066', 'comp067', 'comp068', 'comp069', 'comp070'):
            continue
        defaults = r.get('defaults', {})
        dims = defaults.get('default_dims_mm', '')
        mass_kg = defaults.get('default_mass_kg_each', 0)
        name = ident.get('name', '')
        m = re.search(r'Ø(\d+(?:\.\d+)?)×(\d+(?:\.\d+)?)', dims)
        if not m:
            issues.append((cid, name, 'cannot parse dims'))
            continue
        D = float(m.group(1))
        L = float(m.group(2))
        r_mm = D / 2
        vol_mm3 = math.pi * (r_mm ** 2) * L
        vol_cm3 = vol_mm3 / 1000
        density = (mass_kg * 1000) / vol_cm3 if vol_cm3 > 0 else 0
        # Force at 7 MPa, k=0.67
        F_N = PRESSURE_MPA * 1e6 * math.pi * (D / 2 / 1000) ** 2 * WEAVE_K
        F_kN = F_N / 1000
        dims_str = f"Ø{D}×{L}"
        print(f"{cid:<8} {name[:35]:<35} {dims_str:<14} {mass_kg*1000:<8.1f} {vol_cm3:<10.2f} {density:<10.3f} {F_kN:<8.3f}")
        # Flag issues
        if density < 0.1 or density > 1.5:
            issues.append((cid, name, f"density {density:.3f} g/cm³ outside [0.1,1.5]"))
        if F_kN < 0.05:
            issues.append((cid, name, f"force {F_kN:.3f} kN too low (<50 N)"))
        if F_kN > 50:
            issues.append((cid, name, f"force {F_kN:.3f} kN too high (>50 kN)"))

    print()
    print(f"=== Issues found: {len(issues)} ===")
    for cid, name, msg in issues:
        print(f"  {cid} ({name}): {msg}")

    # Now check subsystem_layout pressure consistency
    print()
    print('=== Pressure consistency in subsystem_layout[4] (actuators) ===')
    sub_layout = regs['reg_sub_layout']
    mckib_pat = re.compile(r'[Mm]c[Kk]ibben|Мак-Киб|аккиб', re.IGNORECASE)
    mpa_pat = re.compile(r'(\d+(?:\.\d+)?)\s*MPa', re.IGNORECASE)

    rec_count = 0
    pressure_dist = {}
    for i, r in enumerate(sub_layout['records']):
        sl = r.get('subsystem_layout', [])
        for j, layout in enumerate(sl):
            if layout.get('subsystem') != 'actuators':
                continue
            layout_str = json.dumps(layout, ensure_ascii=False)
            if not mckib_pat.search(layout_str):
                continue
            rec_count += 1
            # Find pressures in dims_mm, source, formula
            for field in ('dims_mm', 'source', 'formula'):
                val = layout.get(field, '')
                if isinstance(val, str):
                    for m in mpa_pat.finditer(val):
                        p = m.group(1)
                        pressure_dist[(field, p)] = pressure_dist.get((field, p), 0) + 1

    print(f"Records with McKibben in subsystem_layout actuators: {rec_count}")
    print()
    print("Pressure value distribution by field:")
    for (field, p), count in sorted(pressure_dist.items()):
        print(f"  {field}: {p} MPa × {count}")

    # Check subsystem_layout formula uses 7e6 (7 MPa)
    print()
    print('=== subsystem_layout formula values ===')
    formula_count = 0
    for i, r in enumerate(sub_layout['records']):
        sl = r.get('subsystem_layout', [])
        for j, layout in enumerate(sl):
            if layout.get('subsystem') != 'actuators':
                continue
            formula = layout.get('formula', '')
            if '7e6' in formula or '7 MPa' in formula or '7MPa' in formula:
                formula_count += 1
            elif '21e6' in formula or '21 MPa' in formula:
                print(f"  rec[{i}] layout[{j}] uses 21 MPa in formula: {formula}")
    print(f"  Records using 7 MPa in formula: {formula_count}")


if __name__ == '__main__':
    sys.exit(main() or 0)
