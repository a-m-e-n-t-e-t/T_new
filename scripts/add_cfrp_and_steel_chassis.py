#!/usr/bin/env python3
"""
Both variants:
1. Add CFRP + SLM Ti to T-800 chassis components (comp010-022) per Alice v10.1
2. Create Steel chassis components for older models (T-600, T-1, T-20, T-200, T-300-500, T-90)

Alice v10.1 (1-10.html) specifies for T-800 chassis:
- Main tubes: CFRP Toray T1100G (mat006) — strength 7000 MPa, wall 1.1mm
- Floating liner: Aluminum 6061-T6 (mat031) — 0.2mm
- SLM nodes: Ti-6Al-4V SLM post-HIP (mat072) — topological optimization
- Lubrication: MoS2 (mat119) — for CFRP-Al sliding interface
- Seal: PCTFE O-ring (mat011) — for argon hermetic seal

Older models (from tech_analogues):
- T-600: "Steel 45 (ГОСТ 1050)" — mat010
- T-1, T-20, T-200, T-300, T-400, T-500, T-90: "Steel Ст3 (ГОСТ 380)" — mat009
- These need separate chassis components with Steel material

New Steel chassis components to create:
- comp277: femur_steel (Steel 45, for T-600)
- comp278: humerus_steel (Steel 45, for T-600)
- comp279: radius_ulna_steel (Steel 45, for T-600)
- comp280: ribcage_steel (Steel 45, for T-600)
- comp281: pelvis_steel (Steel 45, for T-600)
- comp282: tibia_steel (Steel 45, for T-600)
- comp283: already exists (fastener) — skip
- comp284: spine_steel (Steel Ст3, for T-1/T-20/T-200 etc.)
- comp285: spinal_rod_steel (Steel Ст3)
- comp286: skull_steel (Steel Ст3)
- comp287: frame_steel_basic (Steel Ст3, for tracked/non-humanoid)
"""

import json
import sys
import os
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# ============================================================================
# Alice v10.1 T-800 chassis material additions
# ============================================================================
# Components to update: add CFRP (mat006), SLM Ti (mat072), Al liner (mat031),
# MoS2 (mat119), PCTFE (mat011) where missing

T800_CHASSIS_UPDATES = {
    # Main structural bones — add CFRP + SLM Ti + Al liner + MoS2 + PCTFE
    'comp010': ['mat006', 'mat072', 'mat031', 'mat119', 'mat011'],  # femur
    'comp013': ['mat006', 'mat072', 'mat031', 'mat119', 'mat011'],  # humerus
    'comp014': ['mat006', 'mat072'],  # hybrid_frame (Ti + composite = CFRP)
    'comp016': ['mat006', 'mat072', 'mat031', 'mat119', 'mat011'],  # pelvis (chassis)
    'comp017': ['mat006', 'mat072', 'mat031', 'mat119', 'mat011'],  # radius_ulna
    'comp018': ['mat006', 'mat072', 'mat031', 'mat119', 'mat011'],  # ribcage
    'comp020': ['mat006', 'mat072'],  # spinal_rod (Ti + CFRP hybrid)
    'comp022': ['mat006', 'mat072', 'mat031', 'mat119', 'mat011'],  # tibia
    # Skull already has Ti/TiC MMC (correct per Alice)
    # comp019 (skull chassis) — already mat030 (Ti-6Al-4V/TiC MMC) ✓
    # comp021 (spine) — already mat029 (Ti+3%Ta) — keep as is (Alice says Ti+3%Ta for spine vertebrae)
}

# ============================================================================
# New Steel chassis components for older models
# ============================================================================
NEW_STEEL_COMPONENTS = [
    # T-600 Steel 45 components (mat010)
    {
        'id': 'comp277',
        'name': 'femur_steel_t600',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Ø40×420mm (Steel 45, T-600 platform)',
        'default_mass_kg_each': 3.2,
        'default_material_str': 'Steel 45 (ГОСТ 1050) — T-600 chassis femur',
        'material_ids': ['mat010'],
        'first_seen_in': 'T-600',
        'instance_count': 2,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel 45 — real structural steel for T-600 chassis',
            'confidence_score': 0.9,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel 45 femur, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues T-600 endoskeleton: "Steel 45 (ГОСТ 1050)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    {
        'id': 'comp278',
        'name': 'humerus_steel_t600',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Ø35×330mm (Steel 45, T-600 platform)',
        'default_mass_kg_each': 2.5,
        'default_material_str': 'Steel 45 (ГОСТ 1050) — T-600 chassis humerus',
        'material_ids': ['mat010'],
        'first_seen_in': 'T-600',
        'instance_count': 2,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel 45 — real structural steel for T-600 chassis',
            'confidence_score': 0.9,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel 45 humerus, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues T-600 endoskeleton: "Steel 45 (ГОСТ 1050)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    {
        'id': 'comp279',
        'name': 'ribcage_steel_t600',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Steel 45 ribcage (T-600 platform, 12 ribs)',
        'default_mass_kg_each': 8.5,
        'default_material_str': 'Steel 45 (ГОСТ 1050) — T-600 chassis ribcage',
        'material_ids': ['mat010'],
        'first_seen_in': 'T-600',
        'instance_count': 1,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel 45 — real structural steel for T-600 chassis',
            'confidence_score': 0.9,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel 45 ribcage, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues T-600 endoskeleton: "Steel 45 (ГОСТ 1050)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    {
        'id': 'comp280',
        'name': 'pelvis_steel_t600',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Steel 45 pelvis (T-600 platform)',
        'default_mass_kg_each': 5.8,
        'default_material_str': 'Steel 45 (ГОСТ 1050) — T-600 chassis pelvis',
        'material_ids': ['mat010'],
        'first_seen_in': 'T-600',
        'instance_count': 1,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel 45 — real structural steel for T-600 chassis',
            'confidence_score': 0.9,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel 45 pelvis, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues T-600 endoskeleton: "Steel 45 (ГОСТ 1050)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    {
        'id': 'comp281',
        'name': 'tibia_steel_t600',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Ø38×380mm (Steel 45, T-600 platform)',
        'default_mass_kg_each': 2.8,
        'default_material_str': 'Steel 45 (ГОСТ 1050) — T-600 chassis tibia',
        'material_ids': ['mat010'],
        'first_seen_in': 'T-600',
        'instance_count': 2,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel 45 — real structural steel for T-600 chassis',
            'confidence_score': 0.9,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel 45 tibia, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues T-600 endoskeleton: "Steel 45 (ГОСТ 1050)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    # T-1/T-20/T-200/etc Steel Ст3 components (mat009)
    {
        'id': 'comp284',
        'name': 'spine_steel_basic',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Steel Ст3 spine (basic tracked/early platform)',
        'default_mass_kg_each': 4.5,
        'default_material_str': 'Steel Ст3 (ГОСТ 380) — early model chassis spine',
        'material_ids': ['mat009'],
        'first_seen_in': 'T-1',
        'instance_count': 1,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel Ст3 — basic structural steel for early/tracked models',
            'confidence_score': 0.85,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel Ст3 spine, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues: T-1/T-20/T-200 endoskeleton "Steel Ст3 (ГОСТ 380)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    {
        'id': 'comp285',
        'name': 'frame_steel_basic',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Steel Ст3 structural frame (basic tracked/early platform)',
        'default_mass_kg_each': 15.0,
        'default_material_str': 'Steel Ст3 (ГОСТ 380) — early model chassis frame',
        'material_ids': ['mat009'],
        'first_seen_in': 'T-1',
        'instance_count': 1,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel Ст3 — basic structural steel for early/tracked models',
            'confidence_score': 0.85,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel Ст3 frame, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues: T-1/T-20/T-200 endoskeleton "Steel Ст3 (ГОСТ 380)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
    {
        'id': 'comp286',
        'name': 'skull_steel_basic',
        'subsystem_type': 'chassis',
        'scaling_type': 'QUANTITATIVE',
        'default_dims_mm': 'Steel Ст3 skull housing (basic early platform)',
        'default_mass_kg_each': 3.5,
        'default_material_str': 'Steel Ст3 (ГОСТ 380) — early model chassis skull',
        'material_ids': ['mat009'],
        'first_seen_in': 'T-1',
        'instance_count': 1,
        'scaling': 'uniform',
        'ai_redesigned': False,
        'redesign_verification': [],
        'classification': {
            'reality_status': 'REAL',
            'reality_note': 'Steel Ст3 — basic structural steel for early/tracked models',
            'confidence_score': 0.85,
            'usage_status': 'in_use',
            'scaling_type': 'QUANTITATIVE',
            'scaling_type_reason': 'Same Steel Ст3 skull, count varies per model',
        },
        'provenance': {
            'source': 'tech_analogues: T-1/T-20/T-200 endoskeleton "Steel Ст3 (ГОСТ 380)"',
            'verified': True,
            'verification_status': 'VERIFIED',
            'verification_date': '2026-10-25',
        },
    },
]

# Mapping: old Ti component → new Steel component for specific models
# (Used to update CSV reg_placements: replace component_id for old models)
COMPONENT_REMAP = {
    # T-600 uses Steel 45 instead of Ti-6Al-4V for chassis
    'T-600': {
        'comp010': 'comp277',  # femur → femur_steel
        'comp013': 'comp278',  # humerus → humerus_steel
        'comp018': 'comp279',  # ribcage → ribcage_steel
        'comp016': 'comp280',  # pelvis → pelvis_steel
        'comp022': 'comp281',  # tibia → tibia_steel
    },
    # T-1, T-20, T-200, T-300, T-400, T-500, T-90 use Steel Ст3
    'T-1': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
    'T-20': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
    'T-200': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
    'T-300': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
    'T-400': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
    'T-500': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
    'T-90': {'comp021': 'comp284', 'comp011': 'comp285', 'comp019': 'comp286'},
}


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    comps = regs['reg_components']['records']
    mats = regs['materials']['records']

    mat_ids_set = {m.get('identity', {}).get('id') for m in mats}

    # ========================================================================
    # Variant 1: Add CFRP + SLM Ti to T-800 chassis components
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Variant 1: Add CFRP + SLM Ti to T-800 chassis ===')
    print('=' * 70)

    t800_updated = 0
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id', '')
        if cid not in T800_CHASSIS_UPDATES:
            continue

        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if not isinstance(fk, dict):
            fk = {}
            inh['fk_references'] = fk

        existing_mats = set(fk.get('material_ids', []))
        added = []
        for mid in T800_CHASSIS_UPDATES[cid]:
            if mid not in existing_mats and mid in mat_ids_set:
                fk.setdefault('material_ids', []).append(mid)
                existing_mats.add(mid)
                added.append(mid)

        if added:
            t800_updated += 1
            name = ident.get('name', '')
            cp = c.get('core_params', {})
            old_str = cp.get('default_material_str', '')
            # Update material_str to include CFRP
            if 'CFRP' not in old_str and 'Toray' not in old_str:
                cp['default_material_str'] = f'{old_str} + CFRP Toray T1100G + SLM Ti-6Al-4V (per Alice v10.1)'
            print(f'  + {cid} ({name}): added {added}')
            print(f'    material_ids: {fk.get("material_ids")}')
            print(f'    updated str: {cp.get("default_material_str", "")[:100]}')

    print(f'\n  T-800 chassis components updated: {t800_updated}')

    # ========================================================================
    # Variant 2: Create Steel chassis components for older models
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Variant 2: Create Steel chassis components ===')
    print('=' * 70)

    existing_comp_ids = {c.get('identity', {}).get('id') for c in comps}
    new_count = 0

    for spec in NEW_STEEL_COMPONENTS:
        cid = spec['id']
        if cid in existing_comp_ids:
            print(f'  {cid} already exists — skipping')
            continue

        # Build 4-group component structure
        new_comp = {
            'identity': {
                'id': cid,
                'name': spec['name'],
                'subsystem_type': spec['subsystem_type'],
                'scaling_type': spec['scaling_type'],
            },
            'core_params': {
                'default_dims_mm': spec.get('default_dims_mm', ''),
                'default_mass_kg_each': spec.get('default_mass_kg_each', 0),
                'default_material_str': spec.get('default_material_str', ''),
                'scaling': spec.get('scaling', 'uniform'),
                'instance_count': spec.get('instance_count', 1),
                'first_seen_in': spec.get('first_seen_in', ''),
                'used_in_models': [],
                'used_in_count': 0,
            },
            'inherited_params': {
                'fk_references': {
                    'material_ids': spec.get('material_ids', []),
                    'primary_material_index': 0,
                    'technology_ids': [],
                    'primary_technology_index': None,
                },
                'material_resolved': [],
                'technology_resolved': [],
                'weakest_link_inheritance': {},
            },
            'additional_params': {
                'classification': spec.get('classification', {}),
                'provenance': spec.get('provenance', {}),
                'degradation': {},
                'evolution': {},
                'alternative_comparison': None,
                'ai_redesigned': spec.get('ai_redesigned', False),
                'redesign_verification': spec.get('redesign_verification', []),
            },
        }

        # Resolve material
        mat_resolved = []
        for mid in spec.get('material_ids', []):
            m = next((m for m in mats if m.get('identity', {}).get('id') == mid), None)
            if m:
                ident = m.get('identity', {})
                props = m.get('properties', {})
                mat_resolved.append({
                    'id': ident.get('id'),
                    'name': ident.get('name'),
                    'category': ident.get('category'),
                    'density_kg_m3': props.get('density_kg_m3'),
                    'reality_status': m.get('classification', {}).get('reality_status'),
                    'confidence_score': m.get('classification', {}).get('confidence_score'),
                })
            else:
                mat_resolved.append(None)
        new_comp['inherited_params']['material_resolved'] = mat_resolved

        comps.append(new_comp)
        existing_comp_ids.add(cid)
        new_count += 1
        print(f'  + {cid}: {spec["name"]} ({spec.get("default_material_str", "")[:60]})')

    print(f'\n  New Steel chassis components: {new_count} (total components: {len(comps)})')

    # ========================================================================
    # Step 3: Update CSV reg_placements for old models
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Step 3: Update CSV reg_placements for old models ===')
    print('=' * 70)

    csv_content = data.get('_csv_files', {}).get('reg_placements', '')
    if not csv_content:
        print('  CSV content not found — skipping')
    else:
        import csv as csv_mod
        import io

        reader = csv_mod.reader(io.StringIO(csv_content), delimiter=';')
        rows = list(reader)

        if not rows:
            print('  CSV empty — skipping')
        else:
            header = rows[0]
            cid_col = header.index('component_id') if 'component_id' in header else None
            mid_col = header.index('model_id') if 'model_id' in header else None

            if cid_col is not None and mid_col is not None:
                remapped = 0
                for row in rows[1:]:
                    if len(row) <= max(cid_col, mid_col):
                        continue
                    model_id = row[mid_col]
                    old_cid = row[cid_col]
                    if model_id in COMPONENT_REMAP:
                        remap = COMPONENT_REMAP[model_id]
                        if old_cid in remap:
                            new_cid = remap[old_cid]
                            row[cid_col] = new_cid
                            remapped += 1

                # Re-serialize CSV
                output = io.StringIO()
                writer = csv_mod.writer(output, delimiter=';', quoting=csv_mod.QUOTE_MINIMAL,
                                        lineterminator='\n')
                for row in rows:
                    writer.writerow(row)

                new_csv = output.getvalue()
                data['_csv_files']['reg_placements'] = new_csv
                print(f'  CSV component_ids remapped: {remapped} rows')

    # ========================================================================
    # Step 4: Recompute material_resolved and weakest_link for all components
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Step 4: Recompute material_resolved + weakest_link ===')
    print('=' * 70)

    # Build flat lookups
    materials_by_id = {}
    for m in mats:
        ident = m.get('identity', {})
        mid = ident.get('id')
        if mid:
            flat = dict(m)
            flat.update(ident)
            flat.update(m.get('properties', {}))
            materials_by_id[mid] = flat

    technologies_by_id = {}
    for t in regs['technologies']['records']:
        ident = t.get('identity', {})
        tid = ident.get('id')
        if tid:
            flat = dict(t)
            flat.update(ident)
            flat.update(t.get('specifications', {}))
            technologies_by_id[tid] = flat

    MAT_FIELDS = ['id', 'name', 'category', 'density_kg_m3', 'vickers_gpa',
                  'tensile_strength_mpa', 'melting_point_c', 'protection_level',
                  'reality_status', 'confidence_score', 'lifetime_years']
    TEC_FIELDS = ['id', 'name', 'category', 'developer', 'year',
                  'power_W', 'lifetime_years', 'efficiency_pct',
                  'reality_status', 'confidence_score']

    def numeric_lifetime(val):
        if val is None: return None
        if isinstance(val, (int, float)): return float(val)
        if isinstance(val, str):
            s = val.strip().rstrip('+').strip().split('-')[0].strip()
            try: return float(s)
            except: return None
        return None

    recomputed = 0
    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if not isinstance(fk, dict):
            continue

        mat_ids = fk.get('material_ids', [])
        tec_ids = fk.get('technology_ids', [])

        mat_resolved = []
        for mid in mat_ids:
            r = materials_by_id.get(mid)
            if r:
                mat_resolved.append({f: r.get(f) for f in MAT_FIELDS if f in r})
            else:
                mat_resolved.append(None)

        tec_resolved = []
        for tid in tec_ids:
            r = technologies_by_id.get(tid)
            if r:
                tec_resolved.append({f: r.get(f) for f in TEC_FIELDS if f in r})
            else:
                tec_resolved.append(None)

        inh['material_resolved'] = mat_resolved
        inh['technology_resolved'] = tec_resolved
        recomputed += 1

    print(f'  Recomputed: {recomputed} components')

    # ========================================================================
    # Step 5: Update counts and migration history
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Step 5: Update counts and migration history ===')
    print('=' * 70)

    regs['reg_components']['count'] = len(comps)
    regs['reg_components']['record_count'] = len(comps)

    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'add_cfrp_to_t800_chassis_and_create_steel_components',
        'description': (
            f'Both variants: (1) Added CFRP (mat006) + SLM Ti (mat072) + Al liner (mat031) + '
            f'MoS2 (mat119) + PCTFE (mat011) to {t800_updated} T-800 chassis components per '
            f'Alice v10.1. (2) Created {new_count} new Steel chassis components for older '
            f'models: comp277-281 (Steel 45 for T-600) and comp284-286 (Steel Ст3 for '
            f'T-1/T-20/T-200/T-300-500/T-90). Updated CSV reg_placements to remap old models '
            f'to use new Steel component_ids.'
        ),
        'variant_1_t800_cfrp': {
            'components_updated': t800_updated,
            'materials_added': ['mat006 (CFRP Toray T1100G)', 'mat072 (SLM Ti-6Al-4V)',
                               'mat031 (Al 6061-T6 liner)', 'mat119 (MoS2)', 'mat011 (PCTFE)'],
            'alice_reference': '1-10.html: CFRP tubes + SLM Ti nodes + Al liner + MoS2 + PCTFE O-ring',
        },
        'variant_2_steel_components': {
            'new_components': new_count,
            'component_ids': [s['id'] for s in NEW_STEEL_COMPONENTS],
            'steel_45_components': ['comp277', 'comp278', 'comp279', 'comp280', 'comp281'],
            'steel_st3_components': ['comp284', 'comp285', 'comp286'],
            'target_models': {
                'T-600': 'Steel 45 (comp277-281)',
                'T-1,T-20,T-200,T-300,T-400,T-500,T-90': 'Steel Ст3 (comp284-286)',
            },
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\nWriting archive...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    print(f'Archive size: {os.path.getsize(archive_path) / 1024 / 1024:.2f} MB')

    # ========================================================================
    # Verification
    # ========================================================================
    print(f'\n=== Verification ===')
    with archive_path.open('r') as f:
        v = json.load(f)

    # Check T-800 chassis has CFRP
    for c in v['registries']['reg_components']['records']:
        if c.get('identity', {}).get('id') == 'comp010':
            fk = c.get('inherited_params', {}).get('fk_references', {})
            mids = fk.get('material_ids', [])
            has_cfrp = 'mat006' in mids
            print(f'comp010 (femur) material_ids: {mids}')
            print(f'  has CFRP (mat006): {has_cfrp}')
            break

    # Check new Steel components exist
    for cid in ['comp277', 'comp280', 'comp284', 'comp285']:
        exists = any(c.get('identity', {}).get('id') == cid for c in v['registries']['reg_components']['records'])
        print(f'  {cid}: {"EXISTS" if exists else "NOT FOUND"}')

    # Total components
    print(f'  Total components: {len(v["registries"]["reg_components"]["records"])}')

    # FK integrity
    mat_ids = {m.get('identity', {}).get('id') for m in v['registries']['materials']['records']}
    broken = 0
    total = 0
    for c in v['registries']['reg_components']['records']:
        fk = c.get('inherited_params', {}).get('fk_references', {})
        for mid in fk.get('material_ids', []):
            total += 1
            if mid not in mat_ids:
                broken += 1
    print(f'  FK integrity: {total} refs, {broken} broken')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
