#!/usr/bin/env python3
"""
Fix bolt material: Steel 45 → Ti-6Al-4V per Alice v10.1 (1-10.html).

Alice clearly specifies:
- M6 Ti болты (Ti-6Al-4V, ULS 1100 MPa) for structural CFRP→Ti joints
- M5 Ti болты for armor plate attachment
- Belleville шайбы (Ti, 4 per bolt) for creep compensation

Current archive has mat010 (Steel 45) for all bolts — WRONG.
Should be mat002 (Ti-6Al-4V Grade 5, UTS 1100 MPa).

Also fix mat015 (Belleville Washer): density 7850 (Steel) → 4430 (Ti-6Al-4V).
Alice says "Ti, 4 шт. на болт" — Ti Belleville washers.

Changes:
1. comp210/262/283 (M5 bolt+nut): replace mat010 → mat002 in material_ids
2. comp229 (M8 bolt): replace mat010 → mat002 in material_ids
3. comp228 (perimeter_fastener): replace mat010 → mat002 (Alice says Ti bolts M5 for armor)
4. Update default_material_str: add "(Ti-6Al-4V)" suffix
5. mat015 (Belleville Washer): fix density 7850 → 4430, add Ti-6Al-4V note
6. Recompute material_resolved and weakest_link for affected components
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Components to update: comp_id → (old_mat_id, new_mat_id, new_material_str_suffix)
BOLT_FIXES = {
    'comp210': ('mat010', 'mat002', 'M5 bolt+nut (Ti-6Al-4V, ULS 1100 MPa)'),
    'comp262': ('mat010', 'mat002', 'M5 bolt+nut (Ti-6Al-4V, ULS 1100 MPa)'),
    'comp283': ('mat010', 'mat002', 'M5 bolt+nut (Ti-6Al-4V, ULS 1100 MPa)'),
    'comp229': ('mat010', 'mat002', 'M8 bolt (Ti-6Al-4V, ULS 1100 MPa)'),
    'comp228': ('mat010', 'mat002', 'Clip/rivet (Ti-6Al-4V, per Alice v10.1 armor attachment)'),
}


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    comps = regs['reg_components']['records']
    mats = regs['materials']['records']

    # Build material lookup
    materials_by_id = {}
    for m in mats:
        ident = m.get('identity', {})
        mid = ident.get('id')
        if mid:
            flat = dict(m)
            flat.update(ident)
            flat.update(m.get('properties', {}))
            materials_by_id[mid] = flat

    mat_ids_set = set(materials_by_id.keys())

    # ========================================================================
    # Step 1: Fix bolt material_ids (Steel 45 → Ti-6Al-4V)
    # ========================================================================
    print('\n=== Step 1: Fix bolt material_ids (mat010 → mat002) ===')

    fixed_count = 0
    for c in comps:
        cid = c.get('identity', {}).get('id', '')
        if cid not in BOLT_FIXES:
            continue

        old_mat, new_mat, new_str = BOLT_FIXES[cid]

        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if not isinstance(fk, dict):
            fk = {}
            inh['fk_references'] = fk

        mat_ids = fk.get('material_ids', [])
        changed = False

        # Replace old_mat with new_mat in material_ids
        if old_mat in mat_ids:
            idx = mat_ids.index(old_mat)
            mat_ids[idx] = new_mat
            changed = True
        elif new_mat not in mat_ids:
            # If old_mat not present, just add new_mat
            mat_ids.append(new_mat)
            changed = True

        if changed:
            fk['material_ids'] = mat_ids
            fixed_count += 1
            print(f'  + {cid}: material_ids {old_mat} → {new_mat}: {mat_ids}')

        # Update default_material_str
        cp = c.get('core_params', {})
        old_str = cp.get('default_material_str', '')
        cp['default_material_str'] = new_str
        print(f'    default_material_str: "{old_str}" → "{new_str}"')

    print(f'\n  Fixed {fixed_count} bolt components')

    # ========================================================================
    # Step 2: Fix mat015 (Belleville Washer) — Steel → Ti-6Al-4V
    # ========================================================================
    print('\n=== Step 2: Fix mat015 (Belleville Washer) Steel → Ti ===')

    for m in mats:
        ident = m.get('identity', {})
        if ident.get('id') == 'mat015':
            props = m.get('properties', {})
            old_density = props.get('density_kg_m3')
            props['density_kg_m3'] = 4430  # Ti-6Al-4V density (was 7850 = Steel)
            print(f'  mat015 (Belleville Washer):')
            print(f'    density: {old_density} → {props["density_kg_m3"]} kg/m³ (Ti-6Al-4V)')
            # Update name
            old_name = ident.get('name', '')
            if 'Ti' not in old_name:
                ident['name'] = 'Belleville Washer (Ti-6Al-4V, conical spring)'
                print(f'    name: "{old_name}" → "{ident["name"]}"')
            # Update provenance
            prov = m.get('provenance', {})
            prov['description'] = (
                'Ti-6Al-4V Belleville washer (тарельчатая пружина). '
                'Alice v10.1: "Ti, 4 шт. на болт ретейнера" — компенсация '
                'UHMWPE ползучести (4% за 120 лет → 1.2 мм хода). '
                'Поддерживает натяг 500 Н при ходе ±1 мм.'
            )
            prov['source'] = 'Alice v10.1 HTML 1-10.html (Belleville шайбы Ti) — verified 2026-10-25'
            prov['verified'] = True
            prov['verification_status'] = 'VERIFIED'
            prov['verification_date'] = '2026-10-25'
            print(f'    description updated with Alice v10.1 reference')
            break

    # ========================================================================
    # Step 3: Recompute material_resolved and weakest_link for affected components
    # ========================================================================
    print('\n=== Step 3: Recompute material_resolved + weakest_link ===')

    # Also rebuild materials_by_id after mat015 fix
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

        # Recompute weakest_link
        lifetimes = []
        confidences = []
        realities = []

        degr = c.get('additional_params', {}).get('degradation', {}) or {}
        ln = degr.get('lifetime_years_numeric')
        if ln is not None:
            lifetimes.append(('component', numeric_lifetime(ln)))
        for i, m in enumerate(mat_resolved):
            if m:
                ml = m.get('lifetime_years')
                if ml is not None:
                    lifetimes.append((f'material[{i}]', numeric_lifetime(ml)))
        for i, t in enumerate(tec_resolved):
            if t:
                tl = t.get('lifetime_years')
                if tl is not None:
                    lifetimes.append((f'technology[{i}]', numeric_lifetime(tl)))

        cls = c.get('additional_params', {}).get('classification', {}) or {}
        cc = cls.get('confidence_score')
        if cc is not None:
            confidences.append(('component', cc))
        for i, m in enumerate(mat_resolved):
            if m:
                mc = m.get('confidence_score')
                if mc is not None:
                    confidences.append((f'material[{i}]', mc))
        for i, t in enumerate(tec_resolved):
            if t:
                tc = t.get('confidence_score')
                if tc is not None:
                    confidences.append((f'technology[{i}]', tc))

        rp = {'REAL': 4, 'MODERN_ANALOGUE': 3, 'CANONICAL': 2, 'FICTIONAL': 1,
              'CANON_REFERENCE': 2, 'CANON': 2, 'SPECULATIVE': 1}
        crs = cls.get('reality_status')
        if crs:
            realities.append(('component', crs, rp.get(crs, 0)))
        for i, m in enumerate(mat_resolved):
            if m:
                mrs = m.get('reality_status')
                if mrs:
                    realities.append((f'material[{i}]', mrs, rp.get(mrs, 0)))
        for i, t in enumerate(tec_resolved):
            if t:
                trs = t.get('reality_status')
                if trs:
                    realities.append((f'technology[{i}]', trs, rp.get(trs, 0)))

        wl = {}
        vl = [(s, v) for s, v in lifetimes if v is not None]
        if vl:
            ms, mv = min(vl, key=lambda x: x[1])
            wl['lifetime_years_numeric'] = mv
            wl['lifetime_source'] = ms
            wl['lifetime_components'] = {s: v for s, v in vl}
        else:
            wl['lifetime_years_numeric'] = None
            wl['lifetime_source'] = None
            wl['lifetime_components'] = {}

        vc = [(s, v) for s, v in confidences if v is not None]
        if vc:
            ms, mv = min(vc, key=lambda x: x[1])
            wl['confidence_score'] = mv
            wl['confidence_source'] = ms
            wl['confidence_components'] = {s: v for s, v in vc}
        else:
            wl['confidence_score'] = None
            wl['confidence_source'] = None
            wl['confidence_components'] = {}

        if realities:
            w = min(realities, key=lambda x: x[2])
            wl['reality_status'] = w[1]
            wl['reality_source'] = w[0]
            wl['reality_components'] = {s: rs for s, rs, _ in realities}
        else:
            wl['reality_status'] = None
            wl['reality_source'] = None
            wl['reality_components'] = {}

        inh['weakest_link_inheritance'] = wl
        recomputed += 1

    print(f'  Recomputed: {recomputed} components')

    # ========================================================================
    # Step 4: Migration history
    # ========================================================================
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'fix_bolt_material_to_ti6al4v_per_alice',
        'description': (
            'Fixed bolt material from Steel 45 (mat010) to Ti-6Al-4V (mat002) '
            'per Alice v10.1 HTML 1-10.html. Alice clearly specifies: '
            '"4 болта M6 (Ti-6Al-4V) стягивают" (line 63077), '
            '"Ti болты M5 через броню в обойму" (line 63174), '
            '"4× M6 Ti болт (ULS 1100 МПа)" (line 63061). '
            'Ti-6Al-4V UTS=1100 MPa matches mat002. '
            'Also fixed mat015 (Belleville Washer) density 7850 (Steel) → 4430 (Ti-6Al-4V) '
            'per Alice: "Belleville шайбы (Ti, 4 шт. на болт)" (line 74300).'
        ),
        'components_fixed': fixed_count,
        'old_material': 'mat010 (Steel 45, ГОСТ 1050)',
        'new_material': 'mat002 (Ti-6Al-4V Grade 5, UTS 1100 MPa)',
        'alice_reference': 'Alice v10.1 HTML 1-10.html: lines 63002, 63061, 63077, 63174, 63193, 62221, 74300',
        'mat015_fix': {
            'old_density': 7850,
            'new_density': 4430,
            'reason': 'Alice: "Belleville шайбы (Ti, 4 шт. на болт)" — Ti Belleville washers',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\nWriting archive...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    import os
    print(f'Archive size: {os.path.getsize(archive_path) / 1024 / 1024:.2f} MB')

    # Verify
    print(f'\n=== Verification ===')
    with archive_path.open('r') as f:
        v = json.load(f)

    for cid in BOLT_FIXES:
        for c in v['registries']['reg_components']['records']:
            if c.get('identity', {}).get('id') == cid:
                fk = c.get('inherited_params', {}).get('fk_references', {})
                mids = fk.get('material_ids', [])
                has_002 = 'mat002' in mids
                has_010 = 'mat010' in mids
                cp = c.get('core_params', {})
                ms = cp.get('default_material_str', '')
                print(f'  {cid}: material_ids={mids}, has_mat002={has_002}, has_mat010={has_010}, str="{ms}"')
                break

    # Check mat015
    for m in v['registries']['materials']['records']:
        if m.get('identity', {}).get('id') == 'mat015':
            props = m.get('properties', {})
            print(f'\n  mat015: density={props.get("density_kg_m3")} (should be 4430)')
            print(f'    name={m.get("identity", {}).get("name")}')
            break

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
    print(f'\n  FK integrity: {total} refs, {broken} broken')

    print('Done.')


if __name__ == '__main__':
    sys.exit(main() or 0)
