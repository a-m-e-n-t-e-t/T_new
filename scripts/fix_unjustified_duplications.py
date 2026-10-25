#!/usr/bin/env python3
"""
Fix unjustified duplications across registries.

Identified unjustified duplications:
1. Materials: `properties` group duplicates top-level fields (62/122 materials).
   - properties.vickers_gpa == top-level vickers_gpa
   - properties.tensile_strength_mpa == top-level tensile_strength_mpa
   - properties.protection_level, sources, used_in_models, used_in_count — all dupes
   FIX: Remove the `properties` group entirely.

2. Technologies: `specifications` group duplicates top-level fields (49/189 technologies).
   - specifications.neurons, synapses, power_W, lifetime_years, sources — all dupes
   FIX: Remove the `specifications` group entirely.

3. Components: `scaling_type` appears in 3 places (identity, core_params, classification).
   `scaling_type_reason` appears in 2 places (core_params, classification).
   FIX: Keep scaling_type and scaling_type_reason ONLY in additional_params.classification.
   Remove from identity and core_params.

4. reg_sub_layout: 3 records have `source` field in BOTH identity and provenance.
   FIX: Remove `source` from identity, keep in provenance.

5. reg_cfb: Stale denormalized index — material_ids/technology_ids don't match current
   state of reg_components (only 6/23 match for T-800).
   FIX: Mark reg_cfb as deprecated (don't remove entirely, but mark _deprecated=true
   with reason).
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def fix_materials_properties(regs):
    """Remove unjustified `properties` group from materials (duplicates top-level)."""
    mats = regs['materials']['records']
    fixed = 0
    for m in mats:
        if 'properties' in m:
            props = m.get('properties', {})
            if isinstance(props, dict) and len(props) > 0:
                # Check if any key in properties is also at top-level (duplication)
                dups = [k for k in props.keys() if k in m]
                if dups:
                    fixed += 1
            # Remove the properties group regardless (it's all duplications)
            del m['properties']
    return fixed


def fix_technologies_specifications(regs):
    """Remove unjustified `specifications` group from technologies (duplicates top-level)."""
    tecs = regs['technologies']['records']
    fixed = 0
    for t in tecs:
        if 'specifications' in t:
            specs = t.get('specifications', {})
            if isinstance(specs, dict) and len(specs) > 0:
                dups = [k for k in specs.keys() if k in t]
                if dups:
                    fixed += 1
            del t['specifications']
    return fixed


def fix_components_scaling_type(regs):
    """Remove scaling_type from identity and core_params (keep only in classification)."""
    comps = regs['reg_components']['records']
    fixed_identity = 0
    fixed_core = 0
    fixed_core_reason = 0
    for c in comps:
        # Remove scaling_type from identity
        ident = c.get('identity', {})
        if isinstance(ident, dict) and 'scaling_type' in ident:
            del ident['scaling_type']
            fixed_identity += 1
        # Remove scaling_type and scaling_type_reason from core_params
        cp = c.get('core_params', {})
        if isinstance(cp, dict):
            if 'scaling_type' in cp:
                del cp['scaling_type']
                fixed_core += 1
            if 'scaling_type_reason' in cp:
                del cp['scaling_type_reason']
                fixed_core_reason += 1
    return fixed_identity, fixed_core, fixed_core_reason


def fix_reg_sub_layout_source(regs):
    """Remove `source` field from identity (keep in provenance)."""
    subs = regs['reg_sub_layout']['records']
    fixed = 0
    for s in subs:
        if not isinstance(s, dict):
            continue
        ident = s.get('identity', {})
        if isinstance(ident, dict) and 'source' in ident:
            del ident['source']
            fixed += 1
    return fixed


def mark_reg_cfb_deprecated(regs):
    """Mark reg_cfb as deprecated (stale denormalized index)."""
    cfb_recs = regs.get('reg_cfb', {}).get('records', [])
    if not cfb_recs:
        return 0
    for r in cfb_recs:
        r['_deprecated'] = True
        r['_deprecated_reason'] = (
            'Stale denormalized index created 2026-10-20 by automated keyword '
            'extraction from model text. Material_ids/technology_ids no longer '
            'match current state of reg_components FK references (only 6/23 match '
            'for T-800 as of 2026-10-25). Use reg_components.inherited_params.'
            'fk_references for current FK resolution instead.'
        )
    # Add deprecated marker at registry level
    regs['reg_cfb']['_deprecated'] = True
    regs['reg_cfb']['_deprecated_reason'] = (
        'Stale denormalized index. Material/tech IDs no longer match current '
        'reg_components state. Use reg_components FK references instead.'
    )
    return len(cfb_recs)


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']

    print()
    print('=' * 60)
    print('=== Fixing unjustified duplications ===')
    print('=' * 60)

    # 1. Materials: remove `properties` group
    print('\n[1] Materials: removing `properties` group (duplicates top-level)...')
    fixed_mats = fix_materials_properties(regs)
    print(f'    Fixed: {fixed_mats} materials')

    # 2. Technologies: remove `specifications` group
    print('\n[2] Technologies: removing `specifications` group (duplicates top-level)...')
    fixed_tecs = fix_technologies_specifications(regs)
    print(f'    Fixed: {fixed_tecs} technologies')

    # 3. Components: remove scaling_type/scaling_type_reason from identity and core_params
    print('\n[3] Components: removing scaling_type from identity and core_params...')
    fixed_id, fixed_core, fixed_core_r = fix_components_scaling_type(regs)
    print(f'    Removed scaling_type from identity: {fixed_id}')
    print(f'    Removed scaling_type from core_params: {fixed_core}')
    print(f'    Removed scaling_type_reason from core_params: {fixed_core_r}')

    # 4. reg_sub_layout: remove `source` from identity
    print('\n[4] reg_sub_layout: removing `source` from identity (keep in provenance)...')
    fixed_sub = fix_reg_sub_layout_source(regs)
    print(f'    Fixed: {fixed_sub} records')

    # 5. reg_cfb: mark as deprecated
    print('\n[5] reg_cfb: marking as deprecated (stale denormalized index)...')
    fixed_cfb = mark_reg_cfb_deprecated(regs)
    print(f'    Marked deprecated: {fixed_cfb} records')

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'fix_unjustified_duplications',
        'description': 'Removed unjustified data duplications across registries. Materials: removed `properties` group (was duplicating top-level fields). Technologies: removed `specifications` group (was duplicating top-level fields). Components: removed scaling_type from identity and core_params (kept only in classification, was triplicated). reg_sub_layout: removed `source` from identity (kept in provenance, was duplicated for 3 records). reg_cfb: marked as deprecated (stale denormalized index, material/tech IDs no longer match current reg_components state).',
        'fixes': {
            'materials_removed_properties_group': fixed_mats,
            'technologies_removed_specifications_group': fixed_tecs,
            'components_removed_scaling_type_from_identity': fixed_id,
            'components_removed_scaling_type_from_core_params': fixed_core,
            'components_removed_scaling_type_reason_from_core_params': fixed_core_r,
            'reg_sub_layout_removed_source_from_identity': fixed_sub,
            'reg_cfb_marked_deprecated': fixed_cfb,
        },
        'justified_duplications_preserved': [
            'reg_ext (316 records): tech_analogues_backup_v1 (158 records) — intentional pre-migration backup',
            'reg_ext (316 records): sources (158 records) — externalized sources registry',
            'reg_dgp (174 records): externalized degradation data (large data externalized for performance)',
            'reg_rti (423 records): runtime/intermediate migration metadata (_phase6_expanded, _generated_basic_specs, etc.)',
            'reg_vrd (30 records): versioned verification snapshots (intentional version history)',
            'Component name duplicates (chest, limbs, pelvis, skull, fastener, controller, bearing, mounting_bracket): different model-class instances with same name+material but different masses — justified Alice v10.1 function-driven design',
            'reg_tre (640 records): tree decomposition structure where same material/component legitimately referenced from multiple model nodes',
        ],
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verification
    print()
    print('=== Verification pass ===')
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Check no material has properties group
    mats_v = verify_data['registries']['materials']['records']
    mats_with_props = sum(1 for m in mats_v if 'properties' in m)
    print(f'Materials with `properties` group remaining: {mats_with_props}')

    # Check no technology has specifications group
    tecs_v = verify_data['registries']['technologies']['records']
    tecs_with_specs = sum(1 for t in tecs_v if 'specifications' in t)
    print(f'Technologies with `specifications` group remaining: {tecs_with_specs}')

    # Check no component has scaling_type in identity or core_params
    comps_v = verify_data['registries']['reg_components']['records']
    st_in_ident = sum(1 for c in comps_v if 'scaling_type' in c.get('identity', {}))
    st_in_core = sum(1 for c in comps_v if 'scaling_type' in c.get('core_params', {}))
    st_in_class = sum(1 for c in comps_v if 'scaling_type' in c.get('additional_params', {}).get('classification', {}))
    print(f'Components with scaling_type in identity: {st_in_ident} (should be 0)')
    print(f'Components with scaling_type in core_params: {st_in_core} (should be 0)')
    print(f'Components with scaling_type in classification: {st_in_class} (preserved)')

    # Check reg_sub_layout
    subs_v = verify_data['registries']['reg_sub_layout']['records']
    src_in_ident = sum(1 for s in subs_v if isinstance(s, dict) and 'source' in s.get('identity', {}))
    print(f'reg_sub_layout records with source in identity: {src_in_ident} (should be 0)')

    # Check reg_cfb deprecated
    cfb_v = verify_data['registries']['reg_cfb']['records']
    cfb_dep = sum(1 for r in cfb_v if r.get('_deprecated') is True)
    print(f'reg_cfb records marked deprecated: {cfb_dep}/{len(cfb_v)}')

    # FK integrity check
    mat_ids = {r.get('id') for r in mats_v}
    tec_ids = {r.get('id') for r in tecs_v}
    broken = 0
    total_fk = 0
    for c in comps_v:
        fk = c.get('inherited_params', {}).get('fk_references', {})
        if isinstance(fk, dict):
            mid = fk.get('material_id')
            tid = fk.get('technology_id')
            if mid:
                total_fk += 1
                if mid not in mat_ids:
                    broken += 1
            if tid:
                total_fk += 1
                if tid not in tec_ids:
                    broken += 1
    print(f'\nFK integrity: {total_fk} refs, {broken} broken')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
