#!/usr/bin/env python3
"""
Execute 3 tasks:
1. Merge reg_dgp_data.json (1.23 MB) into archive.json
2. Delete 34 .bak.json backup files (~957 MB on disk)
3. Deduplicate transitions[26] between reg_evolution and reg_sub_layout.evolution

Task 1: reg_dgp_data.json is a JSON file (not CSV) with _meta, templates, profiles.
  It's NOT directly referenced from reg_dgp records (data_external=False, profile_data embedded).
  Store as nested JSON object in archive.json._external_data.reg_dgp_data.

Task 2: 34 .bak.json files are backup snapshots from previous operations.
  They're not part of archive.json — just delete from filesystem.

Task 3: transitions are duplicated:
  - reg_sub_layout.evolution.transitions[26]: simpler version (no changes/changes_count)
  - reg_evolution.transitions[26]: full version (with changes detail)
  → Remove from reg_sub_layout.evolution, keep only in reg_evolution (has more detail).
"""

import json
import sys
import os
import shutil
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
DGP_DATA_PATH = '/home/z/my-project/repo_structure/archive/current/reg_dgp_data.json'
BAK_DIR = '/home/z/my-project/repo_structure/archive/current'


def main():
    archive_path = Path(ARCHIVE_PATH)

    # ========================================================================
    # Task 1: Merge reg_dgp_data.json into archive.json
    # ========================================================================
    print('=' * 70)
    print('=== Task 1: Merge reg_dgp_data.json into archive.json ===')
    print('=' * 70)

    dgp_data_path = Path(DGP_DATA_PATH)
    if not dgp_data_path.exists():
        print(f'  reg_dgp_data.json NOT FOUND — skipping')
    else:
        dgp_size = os.path.getsize(dgp_data_path)
        print(f'  reg_dgp_data.json: {dgp_size / 1024 / 1024:.2f} MB')

        with dgp_data_path.open('r', encoding='utf-8') as f:
            dgp_data = json.load(f)

        print(f'  Type: {type(dgp_data).__name__}')
        if isinstance(dgp_data, dict):
            print(f'  Keys: {list(dgp_data.keys())}')
            for k in dgp_data:
                v = dgp_data[k]
                if isinstance(v, dict):
                    print(f'    {k}: dict ({len(v)} keys)')
                elif isinstance(v, list):
                    print(f'    {k}: list[{len(v)}]')
                else:
                    print(f'    {k}: {str(v)[:60]}')

        # Load archive
        print(f'\n  Loading archive.json...')
        with archive_path.open('r', encoding='utf-8') as f:
            data = json.load(f)

        archive_size_before = os.path.getsize(archive_path)
        print(f'  Archive size before: {archive_size_before / 1024 / 1024:.2f} MB')

        # Store as nested JSON object (not string — it's JSON, not CSV)
        if '_external_data' not in data:
            data['_external_data'] = {}
        data['_external_data']['reg_dgp_data'] = dgp_data
        data['_external_data']['_description'] = (
            'External JSON data files merged into archive.json for self-containment. '
            'Each key is a data file name, value is the parsed JSON content.'
        )

        # Save archive
        print(f'  Writing archive.json with merged data...')
        with archive_path.open('w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
            f.write('\n')

        archive_size_after = os.path.getsize(archive_path)
        print(f'  Archive size after: {archive_size_after / 1024 / 1024:.2f} MB')
        print(f'  Size increase: +{(archive_size_after - archive_size_before) / 1024 / 1024:.2f} MB')

        # Delete separate file
        print(f'  Deleting {dgp_data_path.name}...')
        dgp_data_path.unlink()
        print(f'  Deleted: {not dgp_data_path.exists()}')

    # ========================================================================
    # Task 2: Delete .bak.json files
    # ========================================================================
    print()
    print('=' * 70)
    print('=== Task 2: Delete .bak.json backup files ===')
    print('=' * 70)

    bak_dir = Path(BAK_DIR)
    bak_files = list(bak_dir.glob('*.bak.json'))
    print(f'  Found {len(bak_files)} .bak.json files')

    total_bak_size = sum(f.stat().st_size for f in bak_files)
    print(f'  Total size: {total_bak_size / 1024 / 1024:.0f} MB')

    deleted_count = 0
    deleted_size = 0
    for bak_file in bak_files:
        sz = bak_file.stat().st_size
        bak_file.unlink()
        deleted_count += 1
        deleted_size += sz

    print(f'  Deleted: {deleted_count} files')
    print(f'  Freed: {deleted_size / 1024 / 1024:.0f} MB')

    # Also delete any other non-essential files in the directory
    # (keep only archive.json)
    remaining_files = [f for f in bak_dir.iterdir() if f.is_file() and f.name != 'archive.json']
    if remaining_files:
        print(f'\n  Other files in directory (keeping):')
        for f in remaining_files:
            print(f'    {f.name}: {f.stat().st_size / 1024:.0f} KB')

    # ========================================================================
    # Task 3: Deduplicate transitions between reg_evolution and reg_sub_layout
    # ========================================================================
    print()
    print('=' * 70)
    print('=== Task 3: Deduplicate transitions[26] ===')
    print('=' * 70)

    # Reload archive (after Task 1 changes)
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    subs = data['registries']['reg_sub_layout']['records']
    evos = data['registries']['reg_evolution']['records']

    # Verify duplication
    print('  Verifying transitions duplication...')
    dup_count = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        ident = sub.get('identity', {})
        model_id = ident.get('model_id')
        sub_trans = sub.get('evolution', {}).get('transitions', [])
        if not sub_trans:
            continue
        # Find matching reg_evolution record
        evo = next((e for e in evos if isinstance(e, dict) and e.get('model_id') == model_id), None)
        if evo and evo.get('transitions'):
            dup_count += 1

    print(f'  Records with transitions in both registries: {dup_count}')

    # Remove transitions from reg_sub_layout.evolution (keep in reg_evolution which has more detail)
    removed_trans = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        evo = sub.get('evolution', {})
        if isinstance(evo, dict) and 'transitions' in evo:
            # Add reference before removing
            ident = sub.get('identity', {})
            model_id = ident.get('model_id', '')
            evo['transitions_ref'] = f'reg_evolution[model_id={model_id}].transitions'
            del evo['transitions']
            removed_trans += 1
        if isinstance(evo, dict) and 'transitions_count' in evo:
            del evo['transitions_count']

    print(f'  Removed transitions from {removed_trans} reg_sub_layout records')
    print(f'  Added transitions_ref pointing to reg_evolution')

    # Calculate size savings
    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'merge_dgp_delete_baks_dedup_transitions',
        'description': 'Three tasks: (1) Merged reg_dgp_data.json (1.23 MB) into archive.json._external_data.reg_dgp_data as nested JSON object. (2) Deleted 34 .bak.json backup files (~957 MB freed from disk). (3) Deduplicated transitions[26] — removed from reg_sub_layout.evolution (simpler version), kept only in reg_evolution (full version with changes detail). Added transitions_ref field pointing to reg_evolution.',
        'task_1_merge_dgp_data': {
            'file_merged': 'reg_dgp_data.json',
            'size_mb': 1.23,
            'stored_at': '_external_data.reg_dgp_data',
            'file_deleted': True,
        },
        'task_2_delete_backups': {
            'files_deleted': deleted_count,
            'size_freed_mb': round(deleted_size / 1024 / 1024),
        },
        'task_3_dedup_transitions': {
            'records_cleaned': removed_trans,
            'source': 'reg_sub_layout.evolution.transitions (simpler version)',
            'kept_in': 'reg_evolution.transitions (full version with changes/changes_count/detailed_changes_source)',
            'reference_added': 'reg_sub_layout.evolution.transitions_ref → reg_evolution[model_id].transitions',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\n  Writing archive.json...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    final_size = os.path.getsize(archive_path)
    print(f'  Final archive size: {final_size / 1024 / 1024:.2f} MB')

    # ========================================================================
    # Verification
    # ========================================================================
    print()
    print('=' * 70)
    print('=== Verification ===')
    print('=' * 70)

    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Task 1 verify
    ext_data = verify_data.get('_external_data', {})
    has_dgp = 'reg_dgp_data' in ext_data
    print(f'Task 1: reg_dgp_data in _external_data: {has_dgp}')
    if has_dgp:
        dgp = ext_data['reg_dgp_data']
        print(f'  Keys: {list(dgp.keys()) if isinstance(dgp, dict) else type(dgp)}')
    print(f'  reg_dgp_data.json exists: {dgp_data_path.exists()} (should be False)')

    # Task 2 verify
    remaining_baks = list(bak_dir.glob('*.bak.json'))
    print(f'Task 2: .bak.json files remaining: {len(remaining_baks)} (should be 0)')

    # Task 3 verify
    subs_v = verify_data['registries']['reg_sub_layout']['records']
    has_trans = sum(1 for s in subs_v if isinstance(s, dict) and 'transitions' in s.get('evolution', {}))
    has_ref = sum(1 for s in subs_v if isinstance(s, dict) and 'transitions_ref' in s.get('evolution', {}))
    print(f'Task 3: reg_sub_layout records with transitions: {has_trans} (should be 0)')
    print(f'  reg_sub_layout records with transitions_ref: {has_ref}')

    # reg_evolution still has transitions
    evos_v = verify_data['registries']['reg_evolution']['records']
    evo_has_trans = sum(1 for e in evos_v if isinstance(e, dict) and 'transitions' in e)
    print(f'  reg_evolution records with transitions: {evo_has_trans} (preserved)')

    # FK integrity
    mat_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['technologies']['records']}
    broken = 0
    total_fk = 0
    for c in verify_data['registries']['reg_components']['records']:
        fk = c.get('inherited_params', {}).get('fk_references', {})
        if isinstance(fk, dict):
            for mid in fk.get('material_ids', []):
                total_fk += 1
                if mid not in mat_ids:
                    broken += 1
            for tid in fk.get('technology_ids', []):
                total_fk += 1
                if tid not in tec_ids:
                    broken += 1
    print(f'\nFK integrity: {total_fk} refs, {broken} broken')

    # Directory listing
    print(f'\n=== archive/current/ directory after cleanup ===')
    for f in sorted(bak_dir.iterdir()):
        if f.is_file():
            print(f'  {f.name}: {f.stat().st_size / 1024:.0f} KB')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
