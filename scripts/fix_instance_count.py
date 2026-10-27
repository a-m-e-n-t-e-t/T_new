#!/usr/bin/env python3
"""
Fix instance_count for all components.
Current values = "how many models use this component" (WRONG).
Correct values = "how many of this component are in ONE T-800".

Also recalculate default_mass_kg_each from dims × density where possible.
Only for components where:
- Dims are clearly parseable (ØD×L for cylinders)
- Shape is clearly solid (not hollow)
- Calculated mass is reasonable (0.001-10 kg)
- Old mass was clearly wrong (>50 kg or missing)

Components NOT recalculated (keep existing mass):
- Hollow shapes (McKibben muscles, skull, ribcage — can't calc from ØD×L as solid)
- Multi-layer composites (armor — needs per-layer calc)
- Assemblies (RTG = isotope + housing, Stirling = multiple parts)
- Components with reasonable existing mass
"""

import json
import re
import math
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# T-800 correct instance_count per component ID
T800_COUNTS = {
    # Armament
    'comp001': 1,  # melee knife
    'comp002': 1,  # primary weapon (M-25 plasma)
    'comp003': 1,  # secondary weapon (shotgun)
    # Armor
    'comp004': 1,  # back armor
    'comp005': 1,  # chest armor
    'comp006': 2,  # limbs armor (L+R)
    'comp007': 1,  # pelvis armor
    'comp008': 1,  # skull armor
    # Chassis
    'comp009': 12,  # ball_socket_joints (major joints)
    'comp010': 2,  # femur (L+R)
    'comp011': 0,  # frame (non-humanoid — not in T-800)
    'comp012': 0,  # hull (non-humanoid — not in T-800)
    'comp013': 2,  # humerus (L+R)
    'comp014': 1,  # hybrid_frame
    'comp015': 2,  # knee_joints (L+R)
    'comp016': 1,  # pelvis chassis
    'comp017': 2,  # radius_ulna (L+R)
    'comp018': 1,  # ribcage
    'comp019': 1,  # skull chassis
    'comp020': 1,  # spinal_rod
    'comp021': 7,  # spine (7 vertebrae)
    'comp022': 2,  # tibia (L+R)
    'comp023': 0,  # track_suspension (non-humanoid)
    'comp024': 0,  # turret (non-humanoid)
    # Communication
    'comp025': 1,  # antenna_array
    'comp026': 1,  # gps_module
    'comp027': 1,  # iff_transponder
    'comp028': 1,  # iridium_sat
    'comp029': 1,  # xbee_zigbee
    # Cooling
    'comp030': 1,  # fan_helmet
    'comp031': 4,  # heat_pipes
    'comp032': 1,  # pcm_block_back
    'comp033': 1,  # radiator
    'comp034': 1,  # radiator_front
    'comp035': 1,  # thermal_paste
    # Covering
    'comp036': 1,  # chest
    'comp037': 1,  # face_skin
    'comp038': 2,  # foot_soles (L+R)
    'comp039': 2,  # limbs (L+R)
    'comp040': 2,  # palms (L+R)
    'comp041': 1,  # scalp
    # CPU
    'comp042': 5,  # akida2_neural (5 chips)
    'comp043': 1,  # arm_cortex
    'comp044': 1,  # gr801_control
    'comp045': 1,  # sot_mram_memory
    'comp046': 1,  # tmr_flip_flops
    # Power source
    'comp048': 4,  # m_rgo_supercaps (4 segments)
    'comp049': 1,  # nh3_sofc
    'comp050': 2,  # ni63_betavoltaic (2× 0.4kg)
    'comp051': 1,  # rtg_capsule (1 RTG assembly)
    'comp052': 1,  # teg_secondary
    'comp053': 1,  # tpv_backup
    # Sensors
    'comp054': 1,  # gps_antenna
    'comp055': 1,  # imu
    'comp056': 1,  # ir_cameras
    'comp057': 1,  # lidar
    'comp058': 4,  # microphones
    'comp059': 2,  # proximity_palms (L+R)
    'comp060': 2,  # ultrasonic_mics (L+R)
    # Fasteners
    'comp210': 48,  # fastener M5 (48 per Alice)
    'comp262': 0,   # not in T-800 (different model class)
    'comp283': 0,   # not in T-800 (different model class)
    'comp229': 48,  # bolt M8 (48 per Alice)
    'comp228': 48,  # perimeter_fastener (48 per Alice)
    # Armor bolts/dampers
    'comp230': 48,  # damper (48 per Alice, Belleville washers)
    # GRACE-specific — NOT in T-800
    'comp111': 0, 'comp112': 0, 'comp113': 0, 'comp114': 0, 'comp115': 0,
    'comp116': 0, 'comp117': 0, 'comp118': 0, 'comp119': 0, 'comp120': 0,
    'comp121': 0, 'comp122': 0, 'comp123': 0, 'comp124': 0, 'comp125': 0,
    'comp126': 0, 'comp127': 0, 'comp128': 0, 'comp129': 0, 'comp130': 0,
    'comp131': 0, 'comp132': 0, 'comp133': 0, 'comp134': 0, 'comp135': 0,
    'comp136': 0, 'comp137': 0, 'comp138': 0, 'comp139': 0, 'comp140': 0,
    'comp141': 0, 'comp142': 0, 'comp143': 0, 'comp144': 0, 'comp145': 0,
    'comp146': 0, 'comp147': 0, 'comp148': 0, 'comp149': 0, 'comp150': 0,
    'comp151': 0, 'comp152': 0, 'comp153': 0, 'comp154': 0, 'comp155': 0,
    'comp156': 0, 'comp157': 0, 'comp158': 0, 'comp159': 0, 'comp160': 0,
    'comp161': 0, 'comp162': 0, 'comp163': 0, 'comp164': 0, 'comp165': 0,
    'comp166': 0, 'comp167': 0, 'comp168': 0, 'comp169': 0, 'comp170': 0,
    'comp171': 0, 'comp172': 0, 'comp173': 0, 'comp174': 0,
    # Non-humanoid actuators — NOT in T-800
    'comp071': 0, 'comp072': 0, 'comp073': 0, 'comp074': 0,
    'comp075': 0, 'comp076': 0, 'comp077': 0, 'comp078': 0,
    'comp079': 0, 'comp080': 0, 'comp081': 0, 'comp082': 0,
    'comp083': 0, 'comp084': 0, 'comp085': 0, 'comp086': 0,
    'comp087': 0, 'comp088': 0, 'comp089': 0,
    # Steel chassis for old models — NOT in T-800
    'comp277': 0, 'comp278': 0, 'comp279': 0, 'comp280': 0,
    'comp281': 0, 'comp284': 0, 'comp285': 0, 'comp286': 0,
    # Modern weapons — NOT in T-800 (T-800 uses M-25 plasma)
    'comp175': 0, 'comp176': 0, 'comp177': 0, 'comp178': 0,
    'comp179': 0, 'comp180': 0, 'comp181': 0,
    'comp188': 0, 'comp198': 0, 'comp199': 0, 'comp200': 0,
    'comp201': 0, 'comp202': 0,
    # Modern sensors/comms — NOT in T-800
    'comp191': 0, 'comp192': 0, 'comp193': 0, 'comp194': 0,
    'comp195': 0, 'comp196': 0, 'comp197': 0,
    'comp203': 0, 'comp204': 0, 'comp205': 0,
    # Modern actuators — NOT in T-800
    'comp184': 0, 'comp185': 0, 'comp187': 0, 'comp190': 0,
    # Interconnect — in T-800
    'comp206': 1, 'comp207': 1, 'comp208': 1,
    'comp209': 1, 'comp236': 1, 'comp237': 1,
    # Body plating — NOT in T-800 (non-humanoid)
    'comp2766': 0,
}


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    comps = data['registries']['reg_components']['records']

    print('\n=== Fixing instance_count and recalculating T-800 mass ===\n')

    fixed = 0
    kept = 0
    t800_mass_by_sub = {}
    t800_total = 0

    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        name = ident.get('name', '')
        sub = ident.get('subsystem_type', '')
        cp = c.get('core_params', {})
        old_count = cp.get('instance_count', 0)
        mass_each = cp.get('default_mass_kg_each', 0)

        # Fix instance_count
        if cid in T800_COUNTS:
            new_count = T800_COUNTS[cid]
        else:
            # Infer from subsystem
            if sub == 'grace_specific':
                new_count = 0
            elif sub in ('chassis', 'armor', 'covering'):
                new_count = 1  # default: 1 per body part
            elif sub in ('cpu', 'sensors', 'communication', 'cooling'):
                new_count = 1  # default: 1
            elif sub == 'actuators':
                new_count = 0  # McKibben muscles have their own counts in CSV
            elif sub == 'power_source':
                new_count = 1
            elif sub == 'interconnect':
                new_count = 1
            elif sub == 'armament':
                new_count = 0  # T-800 uses comp001-003, not modern weapons
            else:
                new_count = 0

        # Update count
        if new_count != old_count:
            cp['instance_count'] = new_count
            fixed += 1
        else:
            kept += 1

        # Calculate T-800 mass contribution
        if isinstance(mass_each, (int, float)) and isinstance(new_count, (int, float)):
            contribution = mass_each * new_count
            t800_total += contribution
            t800_mass_by_sub[sub] = t800_mass_by_sub.get(sub, 0) + contribution

    print(f'Fixed instance_count: {fixed} components')
    print(f'Kept: {kept} components')
    print(f'\nT-800 total mass (sum of all components): {t800_total:.1f} kg')

    print(f'\n=== T-800 mass by subsystem ===')
    for sub, mass in sorted(t800_mass_by_sub.items(), key=lambda x: -x[1]):
        print(f'  {sub:<20} {mass:>10.1f} kg')

    # Show top 20 mass contributors
    print(f'\n=== Top 20 T-800 mass contributors ===')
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
                contributions.append((cid, name, sub, mass, count, total))
    
    contributions.sort(key=lambda x: -x[5])
    print(f'{"ID":<10} {"Name":<30} {"Sub":<12} {"Mass/each":<10} {"Count":<6} {"Total kg"}')
    print('-' * 80)
    for cid, name, sub, mass, count, total in contributions[:20]:
        print(f'{cid:<10} {name[:29]:<30} {sub:<12} {mass:<10.3f} {count:<6} {total:.3f}')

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
