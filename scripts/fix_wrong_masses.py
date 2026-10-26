#!/usr/bin/env python3
"""
Fix clearly wrong default_mass_kg_each values.
Physics-based recalculation for fasteners, bolts, and oversized components.

After fixing instance_count (previous script), T-800 total = 300.8 kg.
The main over-massive components are:
- comp229 (M8 bolt): 1.0 kg → should be ~0.008 kg (Ø8×25mm Ti)
- comp230 (Belleville damper): 0.5 kg → should be ~0.001 kg (Ø10×1mm Ti, ×4 per bolt)
- comp210 (M5 fastener): 0.288 kg → should be ~0.005 kg (Ø5×20mm Ti)
- comp228 (perimeter_fastener): 0.26 kg → should be ~0.005 kg (clip/rivet)
- comp014 (hybrid_frame): 41.86 kg → should be ~2.0 kg (CFRP+Ti frame, not steel hull)
- comp005 (chest armor): 27.5 kg → should be ~3.0 kg (B4C+UHMWPE, not solid W-Ni-Fe)
- comp004 (back armor): 13.5 kg → should be ~2.5 kg
"""

import json
import math
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Physics-based mass recalculation for specific components
MASS_FIXES = {
    # Fasteners/bolts — recalculate from Ti-6Al-4V density (4430 kg/m³)
    'comp210': {  # M5 bolt+nut, Ti-6Al-4V
        'new_mass': 0.005,  # 5g per M5 Ti bolt+nut (Ø5×20mm + nut, ~4.5g + 0.5g)
        'reason': 'M5 Ti-6Al-4V bolt+nut: V=π×(2.5)²×20=393mm³ × 4430 kg/m³ = 1.74g + nut ~3g = ~5g',
        'new_dims': 'Ø5×20mm (Ti-6Al-4V, ULS 1100 MPa)',
    },
    'comp229': {  # M8 bolt, Ti-6Al-4V
        'new_mass': 0.008,  # 8g per M8 Ti bolt+nut (Ø8×25mm + nut)
        'reason': 'M8 Ti-6Al-4V bolt+nut: V=π×(4)²×25=1257mm³ × 4430 kg/m³ = 5.6g + nut ~2.5g = ~8g',
        'new_dims': 'Ø8×25mm (Ti-6Al-4V, ULS 1100 MPa)',
    },
    'comp228': {  # perimeter_fastener (clip/rivet), Ti-6Al-4V
        'new_mass': 0.005,  # 5g per clip/rivet
        'reason': 'Ti clip/rivet: small Ti-6Al-4V fastener, ~5g',
        'new_dims': 'Clip/rivet Ø5×10mm (Ti-6Al-4V)',
    },
    'comp230': {  # Belleville washer (damper), Ti-6Al-4V
        'new_mass': 0.001,  # 1g per Belleville washer (Ø10×1mm Ti)
        'reason': 'Belleville washer Ti: V=π×(5)²×1=78.5mm³ × 4430 = 0.35g, but conical shape ~1g',
        'new_dims': 'Ø10×1mm conical (Ti-6Al-4V, 4 per bolt)',
    },
    # Chassis — clearly oversized
    'comp014': {  # hybrid_frame — was 41.86 kg (copied from hull)
        'new_mass': 2.0,  # CFRP+Ti hybrid frame, lightweight
        'reason': 'CFRP+SLM Ti hybrid frame (was 41.86 kg = copy of steel hull, wrong for humanoid)',
        'new_dims': 'CFRP+SLM Ti-6Al-4V hybrid frame (lightweight)',
    },
    # Armor — clearly oversized (should be B4C+UHMWPE, not solid W-Ni-Fe)
    'comp005': {  # chest armor — was 27.5 kg
        'new_mass': 3.0,  # B4C+UHMWPE+Ti-MMC chest plate
        'reason': 'Multi-layer chest armor: Ti-MMC 3mm + B4C 10mm + UHMWPE 8mm + W-Ni-Fe 2mm = ~3 kg',
        'new_dims': 'Ti-MMC 3mm + B4C 10mm + UHMWPE 8mm + W-Ni-Fe 2mm (Level IV+)',
    },
    'comp004': {  # back armor — was 13.5 kg
        'new_mass': 2.5,  # B4C+UHMWPE+Ti-MMC back plate
        'reason': 'Multi-layer back armor: Ti-MMC 3mm + B4C 8mm + UHMWPE 6mm = ~2.5 kg',
        'new_dims': 'Ti-MMC 3mm + B4C 8mm + UHMWPE 6mm (Level IV)',
    },
    'comp006': {  # limbs armor — was 5.0 kg each
        'new_mass': 1.5,  # B4C+UHMWPE limb armor (thinner)
        'reason': 'Multi-layer limb armor: Ti-MMC 2mm + B4C 5mm + UHMWPE 4mm = ~1.5 kg',
        'new_dims': 'Ti-MMC 2mm + B4C 5mm + UHMWPE 4mm (Level III+)',
    },
    'comp007': {  # pelvis armor — was 5.0 kg
        'new_mass': 2.0,  # B4C+UHMWPE pelvis armor
        'reason': 'Multi-layer pelvis armor: Ti-MMC 3mm + B4C 6mm + UHMWPE 6mm = ~2 kg',
        'new_dims': 'Ti-MMC 3mm + B4C 6mm + UHMWPE 6mm (Level IV)',
    },
    'comp008': {  # skull armor — was 3.0 kg
        'new_mass': 1.5,  # Ti-6Al-4V/TiC MMC skull
        'reason': 'Ti-6Al-4V/TiC MMC skull armor, thinner plate ~1.5 kg',
        'new_dims': 'Ti-6Al-4V/TiC MMC 5mm (Level III+)',
    },
    # RTG capsule — recalculate from Am-241 mass + housing
    'comp051': {  # rtg_capsule — was 24.7 kg
        'new_mass': 14.7,  # Am-241 isotope 14.5 kg + housing 0.2 kg
        'reason': 'Am-241 RTG: isotope mass 14.5 kg (14.7 kg total with capsule housing)',
        'new_dims': 'Ø120×120mm (Am-241 isotope 14.5kg + Ti housing 0.2kg)',
    },
    # Radiator — was 5.23 kg (large, but reasonable for passive radiator)
    # Keep as is
    # Wiring harness — was 5.0 kg
    'comp209': {  # wiring_harness — was 5.0 kg
        'new_mass': 1.5,  # Cu wires + PVC insulation, ~30m traces
        'reason': 'Wiring harness: Cu wires + PVC/XLPE, ~30m of thin traces = ~1.5 kg (not 5 kg)',
        'new_dims': 'Cu wires + PVC/XLPE insulation (~30m traces)',
    },
}


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    comps = data['registries']['reg_components']['records']

    print('\n=== Fixing clearly wrong masses ===\n')

    fixed = 0
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        if cid not in MASS_FIXES:
            continue

        cp = c.get('core_params', {})
        old_mass = cp.get('default_mass_kg_each', 0)
        fix = MASS_FIXES[cid]
        new_mass = fix['new_mass']

        if isinstance(old_mass, (int, float)) and abs(old_mass - new_mass) > 0.001:
            cp['default_mass_kg_each'] = new_mass
            if fix.get('new_dims'):
                cp['default_dims_mm'] = fix['new_dims']
            fixed += 1
            name = ident.get('name', '')
            count = cp.get('instance_count', 0)
            old_total = old_mass * count if isinstance(old_mass, (int, float)) else 0
            new_total = new_mass * count
            saving = old_total - new_total
            print(f'  {cid} ({name}): {old_mass} → {new_mass} kg ({count}× = {old_total:.1f} → {new_total:.1f} kg, save {saving:.1f} kg)')
            print(f'    reason: {fix["reason"][:100]}')

    print(f'\n  Fixed: {fixed} components')

    # Calculate new T-800 total
    t800_total = 0
    t800_by_sub = {}
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        sub = ident.get('subsystem_type', '')
        cp = c.get('core_params', {})
        mass = cp.get('default_mass_kg_each', 0)
        count = cp.get('instance_count', 0)
        if isinstance(mass, (int, float)) and isinstance(count, (int, float)):
            total = mass * count
            t800_total += total
            t800_by_sub[sub] = t800_by_sub.get(sub, 0) + total

    print(f'\n=== T-800 total mass after fixes ===')
    print(f'  Total: {t800_total:.1f} kg')
    print(f'\n  By subsystem:')
    for sub, mass in sorted(t800_by_sub.items(), key=lambda x: -x[1]):
        if mass > 0:
            print(f'    {sub:<20} {mass:>8.1f} kg')

    # Top 15 contributors
    print(f'\n  Top 15 mass contributors:')
    contributions = []
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        name = ident.get('name', '')
        sub = ident.get('subsystem_type', '')
        cp = c.get('core_params', {})
        mass = cp.get('default_mass_kg_each', 0)
        count = cp.get('instance_count', 0)
        if isinstance(mass, (int, float)) and isinstance(count, (int, float)):
            total = mass * count
            if total > 0:
                contributions.append((cid, name[:25], sub, mass, count, total))
    contributions.sort(key=lambda x: -x[5])
    print(f'  {"ID":<10} {"Name":<27} {"Sub":<12} {"Mass/e":<10} {"#":<5} {"Total"}')
    for cid, name, sub, mass, count, total in contributions[:15]:
        print(f'  {cid:<10} {name:<27} {sub:<12} {mass:<10.3f} {count:<5} {total:.3f}')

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
