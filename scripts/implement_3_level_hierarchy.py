#!/usr/bin/env python3
"""
Implement the proposed 3-level hierarchy:

Level 1: MODELS → subsystem_refs (which subsystems + how many)
Level 2: SUBSYSTEMS → quantitative_components (direct FK + count)
                   → qualitative_components (FK + default_count, variant in reg_sub_layout)
Level 3: REG_COMPONENTS → unchanged (identity, core_params, etc.)

Changes:
1. Add `quantitative_components` and `qualitative_components` to each subsystem
2. Add `subsystem_refs` to each model (T-800 humanoid = 1× each subsystem)
3. Move `instance_count` semantics: it stays in reg_components BUT is now also
   referenced from subsystems as the authoritative source
4. Document the change in migration_history
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Map component subsystem_type to subsystem registry ID
SUB_TYPE_TO_SUB_ID = {
    'chassis': 'sub001',
    'power_source': 'sub002',
    'armor': 'sub003',
    'cpu': 'sub004',
    'actuators': 'sub005',
    'actuator': 'sub005',
    'sensors': 'sub006',  # sub006 is "Sensors" in the registry
    'armament': 'sub007',  # sub007 is "Weapons"
    'cooling': 'sub009',
    'covering': 'sub010',
    'interconnect': 'sub013',
    'communication': 'sub011',  # sub011 is "Electronics"
    'grace_specific': None,  # No standard subsystem
    'camouflage': 'sub012',
}

# Map subsystem_type to human-readable model subsystem list
# T-800 (humanoid) uses these subsystems:
T800_SUBSYSTEM_REFS = [
    {'subsystem_id': 'sub001', 'count': 1, 'role': 'chassis (endoskeleton)'},
    {'subsystem_id': 'sub002', 'count': 1, 'role': 'power_source (RTG)'},
    {'subsystem_id': 'sub003', 'count': 1, 'role': 'armor'},
    {'subsystem_id': 'sub004', 'count': 1, 'role': 'cpu (GR801+Akida+TMR+SOT-MRAM)'},
    {'subsystem_id': 'sub005', 'count': 1, 'role': 'actuators (3-level hybrid+hydraulic)'},
    {'subsystem_id': 'sub006', 'count': 1, 'role': 'sensors (FLIR+IMU+GPS+mic)'},
    {'subsystem_id': 'sub007', 'count': 1, 'role': 'weapons (M-25 plasma+shotgun+knife)'},
    {'subsystem_id': 'sub009', 'count': 1, 'role': 'cooling (radiator+heat pipe+PCM)'},
    {'subsystem_id': 'sub010', 'count': 1, 'role': 'covering (skin+soles+palms+scalp)'},
    {'subsystem_id': 'sub011', 'count': 1, 'role': 'electronics (communication+control)'},
    {'subsystem_id': 'sub013', 'count': 1, 'role': 'interconnect (wiring+hoses+buses)'},
]

# For non-humanoid models (HK-Tank, T-1, etc.), they use tracked/wheeled chassis
NON_HUMANOID_SUBSYSTEM_REFS = [
    {'subsystem_id': 'sub001', 'count': 1, 'role': 'chassis (tracked/wheeled)'},
    {'subsystem_id': 'sub002', 'count': 1, 'role': 'power_source'},
    {'subsystem_id': 'sub003', 'count': 1, 'role': 'armor'},
    {'subsystem_id': 'sub004', 'count': 1, 'role': 'cpu'},
    {'subsystem_id': 'sub005', 'count': 1, 'role': 'actuators'},
    {'subsystem_id': 'sub006', 'count': 1, 'role': 'sensors'},
    {'subsystem_id': 'sub007', 'count': 1, 'role': 'weapons'},
    {'subsystem_id': 'sub009', 'count': 1, 'role': 'cooling'},
    {'subsystem_id': 'sub013', 'count': 1, 'role': 'interconnect'},
]


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    comps = regs['reg_components']['records']
    subs = regs['subsystems']['records']
    mdls = regs['models']['records']

    # ========================================================================
    # Step 1: Group components by subsystem_type
    # ========================================================================
    print('\n=== Step 1: Group components by subsystem ===\n')

    comp_by_sub_type = defaultdict(list)
    for c in comps:
        ident = c.get('identity', {})
        sub_type = ident.get('subsystem_type', '?')
        comp_by_sub_type[sub_type].append(c)

    # ========================================================================
    # Step 2: Add quantitative_components + qualitative_components to each subsystem
    # ========================================================================
    print('=== Step 2: Add component refs to subsystems ===\n')

    for s in subs:
        ident = s.get('identity', {})
        sid = ident.get('id', '')
        name = ident.get('name', '')
        
        # Find which subsystem_type maps to this subsystem ID
        sub_types = [st for st, suid in SUB_TYPE_TO_SUB_ID.items() if suid == sid]
        if not sub_types:
            continue
        
        # Collect all components for this subsystem
        quant_comps = []
        qual_comps = []
        
        for st in sub_types:
            for c in comp_by_sub_type.get(st, []):
                c_ident = c.get('identity', {})
                cid = c_ident.get('id', '')
                cname = c_ident.get('name', '')
                cls = c.get('additional_params', {}).get('classification', {})
                scaling_type = cls.get('scaling_type', '?')
                cp = c.get('core_params', {})
                count = cp.get('instance_count', 0)
                mass = cp.get('default_mass_kg_each', 0)
                
                if scaling_type == 'QUANTITATIVE' and count > 0:
                    quant_comps.append({
                        'component_id': cid,
                        'component_name': cname,
                        'count': count,
                        'mass_kg_each': mass,
                        'mass_kg_total': mass * count if isinstance(mass, (int, float)) else 0,
                    })
                elif scaling_type == 'QUALITATIVE':
                    qual_comps.append({
                        'component_id': cid,
                        'component_name': cname,
                        'default_count': count,
                        'mass_kg_each': mass,
                        'variant_source': 'reg_sub_layout (per-model scale_factor)',
                    })
        
        # Add to subsystem record
        s['quantitative_components'] = quant_comps
        s['qualitative_components'] = qual_comps
        s['qualitative_variant_ref'] = 'reg_sub_layout' if qual_comps else None
        
        quant_mass = sum(qc['mass_kg_total'] for qc in quant_comps)
        qual_count = len(qual_comps)
        print(f'  {sid} ({name[:25]}): {len(quant_comps)} quant ({quant_mass:.1f} kg) + {qual_count} qual')

    # ========================================================================
    # Step 3: Add subsystem_refs to models
    # ========================================================================
    print('\n=== Step 3: Add subsystem_refs to models ===\n')

    models_updated = 0
    for m in mdls:
        ident = m.get('identity', {})
        mid = ident.get('id', '')
        category = ident.get('category', '')
        
        # Determine if humanoid or non-humanoid
        is_humanoid = 'гуманоидный' in str(category).lower() or 'humanoid' in str(category).lower()
        
        if is_humanoid:
            m['subsystem_refs'] = T800_SUBSYSTEM_REFS
        else:
            m['subsystem_refs'] = NON_HUMANOID_SUBSYSTEM_REFS
        
        models_updated += 1

    print(f'  Updated {models_updated} models with subsystem_refs')
    print(f'  Humanoid models: {sum(1 for m in mdls if "гуманоидный" in str(m.get("identity",{}).get("category","")).lower())}')
    print(f'  Non-humanoid models: {sum(1 for m in mdls if "гуманоидный" not in str(m.get("identity",{}).get("category","")).lower())}')

    # ========================================================================
    # Step 4: Show sample
    # ========================================================================
    print('\n=== Sample: T-800 model with subsystem_refs ===')
    for m in mdls:
        if m.get('identity', {}).get('id') == 'T-800':
            print(f'  identity: {m["identity"]["id"]}, {m["identity"]["name"][:30]}')
            sr = m.get('subsystem_refs', [])
            print(f'  subsystem_refs ({len(sr)}):')
            for ref in sr:
                print(f'    {ref["subsystem_id"]}: ×{ref["count"]} ({ref["role"]})')
            break

    print('\n=== Sample: sub001 (chassis) with component refs ===')
    for s in subs:
        if s.get('identity', {}).get('id') == 'sub001':
            qc = s.get('quantitative_components', [])
            ql = s.get('qualitative_components', [])
            print(f'  quantitative_components ({len(qc)}):')
            for c in qc[:5]:
                print(f'    {c["component_id"]}: {c["component_name"][:20]} × {c["count"]} ({c["mass_kg_total"]:.3f} kg)')
            if len(qc) > 5:
                print(f'    ... +{len(qc)-5} more')
            print(f'  qualitative_components ({len(ql)}):')
            for c in ql[:5]:
                print(f'    {c["component_id"]}: {c["component_name"][:20]} × {c["default_count"]} (variant in reg_sub_layout)')
            if len(ql) > 5:
                print(f'    ... +{len(ql)-5} more')
            break

    print('\n=== Sample: sub005 (actuators) with component refs ===')
    for s in subs:
        if s.get('identity', {}).get('id') == 'sub005':
            qc = s.get('quantitative_components', [])
            ql = s.get('qualitative_components', [])
            print(f'  quantitative_components ({len(qc)}):')
            for c in qc:
                print(f'    {c["component_id"]}: {c["component_name"][:20]} × {c["count"]} ({c["mass_kg_total"]:.3f} kg)')
            print(f'  qualitative_components ({len(ql)}):')
            for c in ql[:10]:
                print(f'    {c["component_id"]}: {c["component_name"][:20]} × {c["default_count"]} (variant in reg_sub_layout)')
            if len(ql) > 10:
                print(f'    ... +{len(ql)-10} more')
            break

    # ========================================================================
    # Step 5: Migration history
    # ========================================================================
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'implement_3_level_hierarchy',
        'description': (
            'Implemented 3-level hierarchy: models → subsystems → components. '
            'Models now reference subsystems via subsystem_refs (which subsystems + count). '
            'Subsystems now own their component composition via quantitative_components '
            '(direct FK + count for same-across-models components) and qualitative_components '
            '(FK + default_count for per-model-varying components, variant in reg_sub_layout). '
            'QUANTITATIVE: subsystem → component directly. '
            'QUALITATIVE: subsystem → reg_sub_layout → component (per-model scale_factor).'
        ),
        'hierarchy': {
            'level_1': 'models → subsystem_refs: [{subsystem_id, count, role}]',
            'level_2': 'subsystems → quantitative_components: [{component_id, count, mass_kg_each, mass_kg_total}]',
            'level_2b': 'subsystems → qualitative_components: [{component_id, default_count, variant_source: "reg_sub_layout"}]',
            'level_3': 'reg_components → unchanged (identity + core_params + inherited_params + additional_params)',
        },
        'models_updated': models_updated,
        'subsystems_with_components': sum(1 for s in subs if s.get('quantitative_components') or s.get('qualitative_components')),
    })
    data['_meta']['last_updated'] = '2026-10-25'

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
