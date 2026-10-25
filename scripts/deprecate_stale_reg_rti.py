#!/usr/bin/env python3
"""
Mark reg_rti as deprecated based on stale migration phase metadata analysis.

Analysis findings:
- reg_rti has 423 records, all created on 2026-10-20 (single batch operation)
- 6 field types, all start with `_` (migration process metadata):
  - _phase6_expanded (132): marked which records had phase 6 expansion applied
  - _generated_basic_specs (130): marked which records had basic specs generated
  - specs_needs_web_verification (95): tracked which specs needed verification
  - unverified_fields (39): tracked unverified fields
  - unverified_reason (26): tracked why fields were unverified
  - physics_verification_needs_real_check (1): tracked physics verification
- None of these fields are referenced in current models or tech_analogues
- All migration phases are complete, data has been moved to proper fields
- reg_rti is STALE migration process metadata, preserved for traceability

Mark as deprecated with _deprecated=true at record and registry level.

Other findings (NOT changed):
- reg_ext "external" (158 records): per-model source URL index. NOT a duplicate
  of sources registry (which is a global catalog). 219 URLs total, 186 in sources
  registry, 33 unique URLs not in sources. JUSTIFIED — keep as-is.
- tech_analogues (158 records): NOT a duplicate of reg_sub_layout. tech_analogues
  provides summary data for subsystems that reg_sub_layout is missing (155/167
  reg_sub_layout records are incomplete — missing subsystems like armor, covering,
  sensors, cpu, power_source, actuators). JUSTIFIED — keep as-is.
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']

    # Mark reg_rti as deprecated
    print()
    print('=== Marking reg_rti as deprecated ===')
    rti_recs = regs.get('reg_rti', {}).get('records', [])
    print(f'Total reg_rti records: {len(rti_recs)}')

    marked = 0
    for r in rti_recs:
        r['_deprecated'] = True
        r['_deprecated_reason'] = (
            'Stale migration phase metadata created 2026-10-20. All 6 field types '
            '(_phase6_expanded, _generated_basic_specs, specs_needs_web_verification, '
            'unverified_fields, unverified_reason, physics_verification_needs_real_check) '
            'are migration process markers — none are referenced in current models/'
            'tech_analogues/reg_components. Migration phases are complete, data has '
            'been moved to proper fields. Preserved for traceability only.'
        )
        marked += 1

    # Mark at registry level
    regs['reg_rti']['_deprecated'] = True
    regs['reg_rti']['_deprecated_reason'] = (
        'Stale migration phase metadata. All 423 records are process markers from '
        '2026-10-20 migration. None are referenced in current records. Migration '
        'is complete — proper data is in materials.verified, technologies.verified, '
        'reg_components.additional_params.provenance, etc. Use those fields instead.'
    )
    regs['reg_rti']['_deprecated_date'] = '2026-10-25'

    print(f'Marked deprecated: {marked} records')

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'deprecate_stale_reg_rti',
        'description': 'Marked reg_rti (423 records) as deprecated. Stale migration phase metadata (_phase6_expanded, _generated_basic_specs, etc.) — none referenced in current records. Migration phases are complete, proper data is in materials/technologies/components provenance fields.',
        'records_marked_deprecated': marked,
        'justified_registries_preserved': {
            'reg_ext_external_158': 'Per-model source URL index (not duplicate of sources registry — 33/219 URLs are unique, not in sources catalog)',
            'tech_analogues_158': 'NOT a duplicate of reg_sub_layout — provides summary data for subsystems that reg_sub_layout is missing (155/167 reg_sub_layout records are incomplete)',
        },
        'analysis_summary': {
            'reg_rti_423': {
                'verdict': 'STALE — deprecated',
                'reason': 'Migration phase metadata, none referenced in current records',
                'fields': ['_phase6_expanded (132)', '_generated_basic_specs (130)',
                           'specs_needs_web_verification (95)', 'unverified_fields (39)',
                           'unverified_reason (26)', 'physics_verification_needs_real_check (1)'],
                'moved_date': '2026-10-20 (single batch)',
            },
            'reg_ext_external_158': {
                'verdict': 'JUSTIFIED — keep',
                'reason': 'Per-model source URL index, not duplicate of sources registry',
                'unique_urls': '33/219 URLs not in sources registry',
            },
            'tech_analogues_158': {
                'verdict': 'JUSTIFIED — keep',
                'reason': 'Complements reg_sub_layout (which is incomplete — 155/167 records missing subsystems)',
                'subsystems_missing_in_reg_sub_layout': {
                    'armor': 146, 'covering': 145, 'sensors': 145, 'cpu': 122,
                    'power_source': 122, 'actuators': 116, 'armament': 50,
                },
            },
        },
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

    rti_v = verify_data['registries']['reg_rti']
    print(f'reg_rti registry _deprecated: {rti_v.get("_deprecated")}')
    print(f'reg_rti records deprecated: {sum(1 for r in rti_v.get("records", []) if r.get("_deprecated") is True)}/{len(rti_v.get("records", []))}')

    # FK integrity check
    mat_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['technologies']['records']}
    broken = 0
    total_fk = 0
    for c in verify_data['registries']['reg_components']['records']:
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

    # Confirm reg_ext external and tech_analogues are NOT changed
    ext_v = verify_data['registries']['reg_ext']
    ext_dep = ext_v.get('_deprecated', False)
    print(f'reg_ext _deprecated: {ext_dep} (should be False/missing — kept)')

    tan_v = verify_data['registries']['tech_analogues']
    tan_dep = tan_v.get('_deprecated', False)
    print(f'tech_analogues _deprecated: {tan_dep} (should be False/missing — kept)')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
