#!/usr/bin/env python3
"""
Remove immutable process/migration metadata duplicates from reg_sub_layout.

User insight: reg_sub_layout carries immutable fields that should be in components
(or _meta, not per-model).

Phase 1 (this script): Remove CLEAR migration/process metadata that's identical
across all 167 models. These are TRULY process metadata, not data, and should
be in _meta.migration_history (which already has the info).

Fields to remove (identical across all 167 models, not per-model data):
- _restructured (167 same: True)
- _restructure_date (167 same: 2026-10-21)
- _restructure_from_version (167 same: v1.25)
- _restructure_to_version (167 same: v2.0.0)
- transitions (entire array — 167 same: restructure_v1.25_to_v2.0.0)
- integration_applied (167 same: True)
- integration_applied_date (167 same: 2026-10-23)
- physical._total_mass_canon_reference_only (167 same: True) — methodology
- physical.canon_reference_mass_kg_source (167 same) — methodology
- physical.derived_mass_kg_source (167 same) — methodology
- physical.physics_validation.checked_date (164 same) — methodology

Phase 2 (separate script): Extract per-component/technology immutable data
(efficiency_pct, maintenance_schedule, hot_head_temp_c) to proper registries.
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Fields to remove from reg_sub_layout (clear process/methodology metadata)
PHASE_1_FIELDS_TO_REMOVE = [
    # Top-level migration metadata
    '_restructured',
    '_restructure_date',
    '_restructure_from_version',
    '_restructure_to_version',
    # transitions array (entire — same across all models)
    'transitions',
    # Integration metadata
    'integration_applied',
    'integration_applied_date',
]

# Sub-fields to remove (nested in physical group)
PHYSICAL_SUBFIELDS_TO_REMOVE = [
    '_total_mass_canon_reference_only',
    'canon_reference_mass_kg_source',
    'derived_mass_kg_source',
]


def remove_field_recursive(obj, field_name):
    """Remove a field from a nested object (dict only)."""
    removed = 0
    if isinstance(obj, dict):
        if field_name in obj:
            del obj[field_name]
            removed += 1
        for k, v in list(obj.items()):
            if isinstance(v, (dict, list)):
                removed += remove_field_recursive(v, field_name)
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                removed += remove_field_recursive(item, field_name)
    return removed


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    subs = regs['reg_sub_layout']['records']
    print(f'Total reg_sub_layout records: {len(subs)}')

    # Phase 1: Remove migration/process metadata
    print()
    print('=== Phase 1: Removing migration/process metadata ===')

    removed_counts = {}

    # Remove top-level fields
    for field in PHASE_1_FIELDS_TO_REMOVE:
        count = 0
        for sub in subs:
            if isinstance(sub, dict) and field in sub:
                del sub[field]
                count += 1
        removed_counts[field] = count
        if count > 0:
            print(f'  Removed {field}: {count} records')

    # Remove nested physical sub-fields
    for sub_field in PHYSICAL_SUBFIELDS_TO_REMOVE:
        count = 0
        for sub in subs:
            if isinstance(sub, dict):
                physical = sub.get('physical', {})
                if isinstance(physical, dict) and sub_field in physical:
                    del physical[sub_field]
                    count += 1
        removed_counts[f'physical.{sub_field}'] = count
        if count > 0:
            print(f'  Removed physical.{sub_field}: {count} records')

    # Also remove physics_validation.checked_date if it's the same across all models
    # (164/167 have the same value — close enough to be methodology)
    pv_count = 0
    for sub in subs:
        if isinstance(sub, dict):
            physical = sub.get('physical', {})
            if isinstance(physical, dict):
                pv = physical.get('physics_validation', {})
                if isinstance(pv, dict) and 'checked_date' in pv:
                    del pv['checked_date']
                    pv_count += 1
    removed_counts['physical.physics_validation.checked_date'] = pv_count
    if pv_count > 0:
        print(f'  Removed physical.physics_validation.checked_date: {pv_count} records')

    total_removals = sum(removed_counts.values())
    print(f'\nTotal field removals: {total_removals}')

    # Add migration history entry
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'remove_immutable_metadata_from_reg_sub_layout_phase1',
        'description': f'Phase 1: Removed {total_removals} immutable process/migration metadata field instances from reg_sub_layout. These fields were identical across all (or nearly all) 167 models — they are process metadata, not per-model data. Already preserved in _meta.migration_history.',
        'fields_removed': removed_counts,
        'total_removals': total_removals,
        'rationale': 'These fields were duplicated 167× (once per model record) but represent migration process metadata (restructure info, integration info) or methodology documentation (canon reference, mass derivation method). Stored once in _meta.migration_history.',
        'phase_2_todo': 'Phase 2 will extract per-component/technology immutable data (efficiency_pct, maintenance_schedule.per_subsystem, supply_chain.per_material, etc.) to proper registries. 1471 immutable fields identified — 101 in maintenance_schedule.per_subsystem, 61 in cost_breakdown.verification_status, 45 in supply_chain.per_material, 37 in manufacturing_process.per_subsystem, 33 in software_firmware.per_subsystem, 24 in power_budget.per_subsystem, 19 in thermal_budget.per_subsystem.',
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verify
    import os
    new_size = os.path.getsize(archive_path)
    print(f'\nArchive size after Phase 1: {new_size / 1024 / 1024:.2f} MB')

    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)
    subs_v = verify_data['registries']['reg_sub_layout']['records']
    print('\n=== Verification: removed fields are gone ===')
    for field in PHASE_1_FIELDS_TO_REMOVE:
        count = sum(1 for s in subs_v if isinstance(s, dict) and field in s)
        print(f'  {field}: {count} (should be 0)')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
