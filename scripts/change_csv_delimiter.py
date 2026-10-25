#!/usr/bin/env python3
"""
Change CSV delimiter from ',' to ';' in the internal CSV stored in archive.json.

User suggestion: 'возможно для csv нужно сделать разделителем ";" кажется такой
формат тоже поддерживается' — maybe use ';' as delimiter, that format is also
supported.

Analysis:
- Current CSV uses ',' delimiter — many data fields contain commas
  (e.g., "Ti-MMC + WC-Co + CP-Ti", "Steel 45, ГОСТ 1050")
- When a field contains the delimiter, it must be quoted with double quotes
- Semicolons are rarer in the data, so fewer fields need quoting
- Result: smaller CSV string, more readable

Implementation:
1. Read CSV content from archive.json (_csv_files.reg_placements)
2. Parse with ',' delimiter
3. Re-serialize with ';' delimiter (using csv module with delimiter=';')
4. Compare sizes (old vs new)
5. Store new ';' delimited CSV back in archive.json
6. Update _csv_files._description to note delimiter is ';'
"""

import json
import csv
import io
import sys
import os
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    archive_size_before = os.path.getsize(archive_path)
    print(f'Archive size before: {archive_size_before / 1024 / 1024:.2f} MB')

    # Get CSV content
    csv_files = data.get('_csv_files', {})
    csv_content = csv_files.get('reg_placements', '')
    if not csv_content:
        print('ERROR: No CSV content found in _csv_files.reg_placements', file=sys.stderr)
        sys.exit(1)

    old_csv_size = len(csv_content)
    print(f'\nCurrent CSV (comma-delimited):')
    print(f'  Size: {old_csv_size:,} characters')

    # Count how many fields contain commas (these need quoting in comma-CSV)
    # vs how many contain semicolons (these would need quoting in semicolon-CSV)
    reader = csv.reader(io.StringIO(csv_content), delimiter=',')
    rows = list(reader)
    print(f'  Rows: {len(rows)}')
    if rows:
        print(f'  Columns: {len(rows[0])}')

    # Count fields with commas vs fields with semicolons
    fields_with_comma = 0
    fields_with_semicolon = 0
    fields_with_newline = 0
    fields_with_quote = 0
    total_fields = 0

    for row in rows:
        for field in row:
            total_fields += 1
            if ',' in field:
                fields_with_comma += 1
            if ';' in field:
                fields_with_semicolon += 1
            if '\n' in field or '\r' in field:
                fields_with_newline += 1
            if '"' in field:
                fields_with_quote += 1

    print(f'\nField analysis ({total_fields:,} total fields):')
    print(f'  Fields containing comma (need quoting in ","-CSV): {fields_with_comma:,}')
    print(f'  Fields containing semicolon (need quoting in ";"-CSV): {fields_with_semicolon:,}')
    print(f'  Fields containing newline: {fields_with_newline:,}')
    print(f'  Fields containing double quote: {fields_with_quote:,}')

    # Re-serialize with ';' delimiter
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';', quoting=csv.QUOTE_MINIMAL,
                        lineterminator='\n')
    for row in rows:
        writer.writerow(row)

    new_csv_content = output.getvalue()
    new_csv_size = len(new_csv_content)

    print(f'\nNew CSV (semicolon-delimited):')
    print(f'  Size: {new_csv_size:,} characters')
    print(f'  Size reduction: {old_csv_size - new_csv_size:,} characters ({(1 - new_csv_size/old_csv_size)*100:.1f}%)')

    # Verify the new CSV is parseable
    reader2 = csv.reader(io.StringIO(new_csv_content), delimiter=';')
    rows2 = list(reader2)
    print(f'  Rows (verify): {len(rows2)}')
    if rows2:
        print(f'  Columns (verify): {len(rows2[0])}')

    # Verify data integrity — compare a few rows
    if rows and rows2:
        sample_row_old = rows[1] if len(rows) > 1 else rows[0]
        sample_row_new = rows2[1] if len(rows2) > 1 else rows2[0]
        match = sample_row_old == sample_row_new
        print(f'  Data integrity (row 1 match): {match}')
        if not match:
            print(f'    Old: {sample_row_old[:5]}')
            print(f'    New: {sample_row_new[:5]}')

    # Store new CSV content
    print(f'\nStoring semicolon-delimited CSV in archive.json...')
    csv_files['reg_placements'] = new_csv_content
    csv_files['_description'] = (
        'CSV-formatted data stored as string values inside archive.json for '
        'self-containment. Delimiter: semicolon (;). Quoting: minimal (QUOTE_MINIMAL). '
        'Line terminator: \\n. Each key is a CSV dataset name, value is the raw CSV '
        'content. To extract: write the string value to a .csv file. To parse: use '
        'csv.reader with delimiter=";".'
    )
    csv_files['_delimiter'] = ';'
    csv_files['_quoting'] = 'QUOTE_MINIMAL'
    csv_files['_line_terminator'] = '\\n'

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'change_csv_delimiter_to_semicolon',
        'description': f'Changed CSV delimiter from comma (,) to semicolon (;) for reg_placements data stored in _csv_files.reg_placements. Semicolons are rarer in the data ({fields_with_semicolon} fields with semicolons vs {fields_with_comma} fields with commas), so fewer fields need CSV quoting. Size: {old_csv_size:,} → {new_csv_size:,} chars ({(1-new_csv_size/old_csv_size)*100:.1f}% reduction).',
        'old_delimiter': ',',
        'new_delimiter': ';',
        'old_csv_size_chars': old_csv_size,
        'new_csv_size_chars': new_csv_size,
        'size_reduction_chars': old_csv_size - new_csv_size,
        'size_reduction_percent': round((1 - new_csv_size/old_csv_size) * 100, 2),
        'fields_with_comma': fields_with_comma,
        'fields_with_semicolon': fields_with_semicolon,
        'total_fields': total_fields,
        'quoting': 'QUOTE_MINIMAL',
        'line_terminator': '\\n',
        'parse_instruction': 'csv.reader(io.StringIO(content), delimiter=";")',
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    archive_size_after = os.path.getsize(archive_path)
    print(f'\n=== Results ===')
    print(f'Archive size: {archive_size_before / 1024 / 1024:.2f} MB → {archive_size_after / 1024 / 1024:.2f} MB')
    print(f'Change: {(archive_size_after - archive_size_before) / 1024:.1f} KB')

    # FK integrity check
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)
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
    print(f'FK integrity: {total_fk} refs, {broken} broken')

    # Show sample of new CSV
    print(f'\n=== Sample new CSV (first 3 rows, semicolon-delimited) ===')
    for i, row in enumerate(rows2[:4]):
        print(f'  Row {i}: {";".join(row[:5])[:120]}...')

    # Show how to parse
    print(f'\n=== How to parse semicolon-delimited CSV from archive ===')
    print(f'  import json, csv, io')
    print(f'  data = json.load(open("archive.json"))')
    print(f'  content = data["_csv_files"]["reg_placements"]')
    print(f'  reader = csv.reader(io.StringIO(content), delimiter=";")')
    print(f'  rows = list(reader)')

    print(f'\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
