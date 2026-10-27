#!/usr/bin/env python3
"""
Merge reg_placements.csv into archive.json as an internal CSV string field.

User question: 'is it possible to store data in CSV format inside the archive,
if yes merge the files'

Answer: YES. JSON strings can contain any characters (newlines as \\n, quotes
as \\"), so CSV content can be stored as a single string value inside the JSON
archive. This makes the archive self-contained (single file).

Implementation:
1. Read reg_placements.csv content as a string
2. Store it in archive.json as data._csv_files.reg_placements (string field)
3. Update reg_sub_layout.placements_csv_ref from "reg_placements.csv" to
   "internal:_csv_files.reg_placements"
4. Remove the separate reg_placements.csv file
5. Update _external_files list (remove reg_placements.csv)

This makes the archive fully self-contained while preserving CSV format.
The CSV can be extracted back to a file if needed by reading the string value
and writing it to a .csv file.
"""

import json
import sys
import os
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
CSV_PATH = '/home/z/my-project/repo_structure/archive/current/reg_placements.csv'


def main():
    archive_path = Path(ARCHIVE_PATH)
    csv_path = Path(CSV_PATH)

    # Check CSV exists
    if not csv_path.exists():
        print(f'ERROR: CSV file not found at {csv_path}', file=sys.stderr)
        sys.exit(1)

    csv_size = os.path.getsize(csv_path)
    print(f'CSV file: {csv_path}')
    print(f'CSV size: {csv_size / 1024 / 1024:.2f} MB ({csv_size:,} bytes)')

    # Read CSV content as string
    print(f'\nReading CSV content...')
    with csv_path.open('r', encoding='utf-8') as f:
        csv_content = f.read()

    print(f'CSV content length: {len(csv_content):,} characters')
    print(f'CSV lines: {csv_content.count(chr(10)):,}')

    # Load archive.json
    print(f'\nLoading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    archive_size_before = os.path.getsize(archive_path)
    print(f'Archive size before: {archive_size_before / 1024 / 1024:.2f} MB')

    # Store CSV content as internal string field
    print(f'\nStoring CSV content as internal string field...')
    if '_csv_files' not in data:
        data['_csv_files'] = {}
    data['_csv_files']['reg_placements'] = csv_content
    data['_csv_files']['_description'] = (
        'CSV-formatted data stored as string values inside archive.json for '
        'self-containment. Each key is a CSV dataset name, value is the raw CSV '
        'content (with newlines and quotes properly JSON-escaped). To extract: '
        'write the string value to a .csv file.'
    )

    # Update reg_sub_layout.placements_csv_ref
    subs = data['registries']['reg_sub_layout']['records']
    updated_refs = 0
    for sub in subs:
        if isinstance(sub, dict):
            if sub.get('placements_csv_ref') == 'reg_placements.csv':
                sub['placements_csv_ref'] = 'internal:_csv_files.reg_placements'
                updated_refs += 1
    print(f'Updated placements_csv_ref in {updated_refs} records (→ "internal:_csv_files.reg_placements")')

    # Update _external_files list
    if '_external_files' in data:
        if 'reg_placements.csv' in data['_external_files']:
            data['_external_files'].remove('reg_placements.csv')
        if 'internal:_csv_files.reg_placements' not in data['_external_files']:
            data['_external_files'].append('internal:_csv_files.reg_placements')
        print(f'Updated _external_files: {data["_external_files"]}')

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'merge_csv_into_archive',
        'description': f'Merged reg_placements.csv ({csv_size:,} bytes, {csv_content.count(chr(10)):,} lines) into archive.json as internal CSV string field at _csv_files.reg_placements. Archive is now self-contained (single file). Deleted separate reg_placements.csv file.',
        'csv_size_bytes': csv_size,
        'csv_lines': csv_content.count('\n'),
        'storage_location': '_csv_files.reg_placements',
        'placements_csv_ref_updated': updated_refs,
        'archive_self_contained': True,
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save archive.json
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    archive_size_after = os.path.getsize(archive_path)
    print(f'Archive size after: {archive_size_after / 1024 / 1024:.2f} MB')
    print(f'Size increase: +{(archive_size_after - archive_size_before) / 1024 / 1024:.2f} MB (CSV content embedded)')

    # Delete separate CSV file
    print(f'\nDeleting separate CSV file: {csv_path}')
    csv_path.unlink()
    print(f'CSV file deleted: {not csv_path.exists()}')

    # Verify
    print(f'\n=== Verification ===')
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Check CSV content is stored
    csv_stored = verify_data.get('_csv_files', {}).get('reg_placements', '')
    print(f'CSV content stored in archive: {len(csv_stored) > 0}')
    print(f'Stored CSV length: {len(csv_stored):,} characters')
    print(f'First 200 chars: {csv_stored[:200]}')

    # Check placements_csv_ref updated
    refs_updated = sum(1 for s in verify_data['registries']['reg_sub_layout']['records']
                        if isinstance(s, dict) and s.get('placements_csv_ref') == 'internal:_csv_files.reg_placements')
    print(f'records with updated placements_csv_ref: {refs_updated}/{len(verify_data["registries"]["reg_sub_layout"]["records"])}')

    # Check _external_files
    print(f'_external_files: {verify_data.get("_external_files", [])}')

    # Check CSV file is gone
    print(f'Separate CSV file exists: {csv_path.exists()} (should be False)')

    # FK integrity check
    mat_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['technologies']['records']}
    comp_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['reg_components']['records']}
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

    # Show how to extract CSV back
    print(f'\n=== How to extract CSV back to file ===')
    print(f'  import json')
    print(f'  with open("archive.json") as f:')
    print(f'      data = json.load(f)')
    print(f'  csv_content = data["_csv_files"]["reg_placements"]')
    print(f'  with open("reg_placements.csv", "w") as f:')
    print(f'      f.write(csv_content)')

    print(f'\nFinal archive size: {archive_size_after / 1024 / 1024:.2f} MB (self-contained)')
    print('Done.')


if __name__ == '__main__':
    sys.exit(main() or 0)
