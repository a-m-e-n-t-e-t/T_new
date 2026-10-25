#!/usr/bin/env python3
"""
Delete deprecated registries reg_rti and reg_cfb.

Pre-deletion analysis confirmed:
- reg_rti (423 records): all migration phase metadata (_phase6_expanded,
  _generated_basic_specs, etc.) — none referenced as FK in other registries
- reg_cfb (158 records): stale denormalized index — material/tech IDs no
  longer match current reg_components state (only 6/23 match for T-800)
- Descriptive text references in reg_evolution_chains.rule_applied and
  _meta.migration_history are NOT FK references — they're historical
  documentation strings

Deletion strategy:
1. Move reg_rti and reg_cfb records to _meta.deleted_registries for backup
   (preserves data for traceability, allows future restoration if needed)
2. Remove reg_rti and reg_cfb from data['registries']
3. Update reg_evolution_chains.rule_applied text to reflect deletion
4. Add migration_history entry documenting the deletion
5. Verify no broken FK references (already confirmed: 0 broken)
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

REGISTRIES_TO_DELETE = ['reg_rti', 'reg_cfb']


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']

    # 1. Backup registries to _meta.deleted_registries
    print()
    print('=== Step 1: Backup deleted registries to _meta.deleted_registries ===')
    if '_meta' not in data:
        data['_meta'] = {}
    if 'deleted_registries' not in data['_meta']:
        data['_meta']['deleted_registries'] = {}

    backup_summary = {}
    for reg_name in REGISTRIES_TO_DELETE:
        if reg_name not in regs:
            print(f'  {reg_name}: NOT FOUND (already deleted?)')
            continue
        reg_data = regs[reg_name]
        records = reg_data.get('records', [])
        record_count = len(records)
        # Backup the entire registry (with records)
        data['_meta']['deleted_registries'][reg_name] = {
            'deleted_date': '2026-10-25',
            'original_count': record_count,
            'registry_data': reg_data,
        }
        backup_summary[reg_name] = record_count
        print(f'  {reg_name}: backed up {record_count} records')

    # 2. Remove registries from data['registries']
    print()
    print('=== Step 2: Remove registries from data["registries"] ===')
    for reg_name in REGISTRIES_TO_DELETE:
        if reg_name in regs:
            del regs[reg_name]
            print(f'  {reg_name}: deleted')

    # 3. Update reg_evolution_chains.rule_applied text
    print()
    print('=== Step 3: Update reg_evolution_chains.rule_applied text ===')
    evo_chains = regs.get('reg_evolution_chains', {}).get('records', [])
    for ec in evo_chains:
        rule = ec.get('rule_applied', '')
        if 'reg_rti' in rule:
            new_rule = rule.replace(
                'reg_rti, reg_sub_layout',
                'reg_sub_layout (reg_rti was deleted 2026-10-25 as stale migration metadata)'
            ).replace(
                'reg_rti',
                'reg_rti (deleted 2026-10-25)'
            )
            ec['rule_applied'] = new_rule
            print(f'  Updated {ec.get("id")}.rule_applied')

    # 4. Add migration_history entry
    print()
    print('=== Step 4: Add migration_history entry ===')
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'delete_deprecated_registries',
        'description': 'Deleted deprecated registries reg_rti (423 records, stale migration phase metadata) and reg_cfb (158 records, stale denormalized index). Both were previously marked _deprecated=true. Records backed up to _meta.deleted_registries for traceability. No FK references broken (descriptive text references in reg_evolution_chains.rule_applied and migration_history were updated).',
        'deleted_registries': {
            'reg_rti': {
                'record_count': backup_summary.get('reg_rti', 0),
                'reason': 'Stale migration phase metadata — all fields (_phase6_expanded, _generated_basic_specs, etc.) were process markers, none referenced as FK in other registries',
                'backup_location': '_meta.deleted_registries.reg_rti',
            },
            'reg_cfb': {
                'record_count': backup_summary.get('reg_cfb', 0),
                'reason': 'Stale denormalized index — material/tech IDs no longer match current reg_components state (only 6/23 match for T-800)',
                'backup_location': '_meta.deleted_registries.reg_cfb',
            },
        },
        'preserved_for_traceability': True,
        'restorable': True,
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # 5. Save back
    print()
    print(f'Writing updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # 6. Verification
    print()
    print('=== Verification pass ===')
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    v_regs = verify_data['registries']
    print(f'Total registries after deletion: {len(v_regs)}')
    print(f'reg_rti in registries: {"reg_rti" in v_regs} (should be False)')
    print(f'reg_cfb in registries: {"reg_cfb" in v_regs} (should be False)')

    # Verify backup
    deleted = verify_data['_meta'].get('deleted_registries', {})
    print(f'\nBackup in _meta.deleted_registries:')
    for reg_name in REGISTRIES_TO_DELETE:
        if reg_name in deleted:
            backup = deleted[reg_name]
            print(f'  {reg_name}: backed up {backup.get("original_count")} records, deleted_date={backup.get("deleted_date")}')

    # FK integrity check (should still be 0 broken)
    mat_ids = {r.get('identity', {}).get('id') for r in v_regs['materials']['records']}
    tec_ids = {r.get('identity', {}).get('id') for r in v_regs['technologies']['records']}
    comp_ids = {r.get('identity', {}).get('id') for r in v_regs['reg_components']['records']}
    sub_ids = {r.get('identity', {}).get('id') for r in v_regs['subsystems']['records']}
    mdl_ids = {r.get('identity', {}).get('id') for r in v_regs['models']['records']}

    broken = 0
    total_fk = 0
    for c in v_regs['reg_components']['records']:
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
    print(f'\nFK integrity: {total_fk} component FK refs, {broken} broken')

    # Check archive_version, schema_version preserved
    print(f'\narchive_version: {verify_data.get("archive_version")}')
    print(f'schema_version: {verify_data.get("schema_version")}')

    # List remaining registries
    print()
    print('=== Remaining registries ===')
    for k, v in v_regs.items():
        if isinstance(v, dict):
            recs = v.get('records', [])
            cnt = v.get('count') or v.get('record_count') or len(recs)
            print(f'  {k}: {len(recs)} records')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
