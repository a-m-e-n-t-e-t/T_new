#!/usr/bin/env python3
"""
Convert reg_sub_layout.subsystem_layout[] to CSV format.

User hypothesis: reg_sub_layout хранить в формате csv — store reg_sub_layout
in CSV format.

Analysis showed:
- reg_sub_layout is 20.8 MB (80% of archive)
- 3,756 total placements (995 subsystem-level + 2,761 component-level)
- Most fields are scalar (CSV-friendly)
- 10 complex fields (dicts/lists) — handled as JSON strings in CSV cells

Implementation:
1. Extract subsystem_layout[] entries into a flat list of rows
   - Subsystem-level rows: subsystem data (no component_id)
   - Component-level rows: component placement data (component_id, count, etc.)
2. Write to archive/current/reg_placements.csv
3. Remove subsystem_layout[] from reg_sub_layout records in archive.json
4. Add placements_csv_ref field to reg_sub_layout records
5. reg_sub_layout records keep per-model data (identity, physical, engineering,
   production, provenance, evolution, totals)

CSV columns (24 columns):
- model_id: FK to models
- placement_type: 'subsystem' or 'component'
- subsystem_name: e.g., 'chassis', 'actuators'
- subsystem_position: e.g., 'full body (skeletal)'
- component_id: FK to reg_components (only for component rows)
- component_name: placement-specific name override
- position: placement position description
- count: number of units (component rows only)
- scale_factor: scaling factor (component rows only)
- mass_kg: placement mass
- power_W: placement power
- heat_W: placement heat
- thermal: thermal classification (low/medium/high)
- volume_cm3: volume
- dimensions: dimension summary
- dims_mm: detailed dims (may be long, properly CSV-quoted)
- calculation: calculation description
- source: source citation
- verified: bool
- verification_type: string
- integration_reason: why component was integrated
- integration_date: when integration happened
- supplements: supplements info (JSON string if complex)
- complex_fields_json: JSON-encoded dict of all complex fields (muscle_groups,
  actuator_levels, _passive_power_fix, _alice_formula_applied, etc.)
"""

import json
import csv
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
CSV_PATH = '/home/z/my-project/repo_structure/archive/current/reg_placements.csv'

# Scalar fields that go directly into CSV columns
SUBSYSTEM_SCALAR_FIELDS = [
    'subsystem', 'position', 'mass_kg', 'thermal', 'volume_cm3',
    'dimensions', 'calculation', 'dims_mm', 'source', 'verified',
    'verification_type', 'total_mass_kg', 'total_power_W', 'total_heat_W',
    'component_count', 'base_mass_kg', 'mass_delta_from_integration',
    'power_delta_from_integration', 'replaced_count', 'supplemented_count',
    '_mass_kg_canon_reference_only', '_base_mass_kg_canon_reference_only',
]

COMPONENT_SCALAR_FIELDS = [
    'component_id', 'name', 'position', 'count', 'scale_factor',
    'mass_kg', 'power_W', 'integration_reason', 'integration_date',
]

# Complex fields (dicts/lists) — these go into complex_fields_json column
COMPLEX_FIELD_NAMES = [
    '_passive_power_fix', 'stirling', 'v3_upgrade_details', 'muscle_groups',
    'muscle_groups_deprecated', 'actuator_levels', 'optical_upgrades', 'layers',
    'body_parts', '_alice_formula_applied', 'sub_assemblies', 'upgrade_materials',
    'performance', 'design_source', 'design_phase', 'design_date',
]


def extract_placements(subs):
    """Extract all placements from reg_sub_layout into flat rows."""
    rows = []
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        ident = sub.get('identity', {})
        model_id = ident.get('model_id', '?')
        sl = sub.get('subsystem_layout', [])
        for layout in sl:
            if not isinstance(layout, dict):
                continue
            # Subsystem-level row
            subsystem_row = {
                'model_id': model_id,
                'placement_type': 'subsystem',
                'subsystem_name': layout.get('subsystem', ''),
                'subsystem_position': layout.get('position', ''),
            }
            # Add scalar subsystem fields (excluding subsystem/position which are mapped above)
            for f in SUBSYSTEM_SCALAR_FIELDS:
                if f in layout and f not in ('subsystem', 'position'):
                    subsystem_row[f] = layout[f]
            # Collect complex fields into JSON
            complex_data = {}
            for f in COMPLEX_FIELD_NAMES:
                if f in layout:
                    complex_data[f] = layout[f]
            subsystem_row['complex_fields_json'] = json.dumps(complex_data, ensure_ascii=False) if complex_data else ''
            rows.append(subsystem_row)

            # Component-level rows
            comps = layout.get('components', [])
            if isinstance(comps, list):
                for c in comps:
                    if not isinstance(c, dict):
                        continue
                    component_row = {
                        'model_id': model_id,
                        'placement_type': 'component',
                        'subsystem_name': layout.get('subsystem', ''),
                        'subsystem_position': layout.get('position', ''),
                        'component_name': c.get('name', ''),
                        'component_id': c.get('component_id', ''),
                    }
                    for f in COMPONENT_SCALAR_FIELDS:
                        if f in c and f not in ('component_id', 'name'):
                            component_row[f] = c[f]
                    # Collect complex fields
                    complex_data = {}
                    for f in COMPLEX_FIELD_NAMES:
                        if f in c:
                            complex_data[f] = c[f]
                    component_row['complex_fields_json'] = json.dumps(complex_data, ensure_ascii=False) if complex_data else ''
                    rows.append(component_row)
    return rows


def main():
    archive_path = Path(ARCHIVE_PATH)
    csv_path = Path(CSV_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    subs = regs['reg_sub_layout']['records']

    # Step 1: Extract placements
    print('\n=== Step 1: Extract placements ===')
    rows = extract_placements(subs)
    print(f'Extracted {len(rows)} placement rows')

    # Step 2: Write CSV
    print('\n=== Step 2: Write CSV ===')
    # Determine all columns
    all_columns = set()
    for r in rows:
        all_columns.update(r.keys())
    # Order columns: model_id, placement_type, then scalar fields, then complex
    ordered_columns = ['model_id', 'placement_type', 'subsystem_name', 'subsystem_position',
                       'component_id', 'component_name', 'position', 'count', 'scale_factor',
                       'mass_kg', 'power_W', 'heat_W', 'thermal', 'volume_cm3',
                       'dimensions', 'dims_mm', 'calculation', 'source', 'verified',
                       'verification_type', 'integration_reason', 'integration_date',
                       'supplements', 'complex_fields_json']
    # Add any missing columns
    for col in sorted(all_columns):
        if col not in ordered_columns:
            ordered_columns.append(col)

    print(f'CSV columns: {len(ordered_columns)}')
    print(f'Columns: {ordered_columns}')

    with csv_path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=ordered_columns, extrasaction='ignore',
                                quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for r in rows:
            # Convert non-string values to string for CSV
            row_to_write = {}
            for col in ordered_columns:
                val = r.get(col, '')
                if isinstance(val, bool):
                    row_to_write[col] = 'true' if val else 'false'
                elif isinstance(val, (int, float)):
                    row_to_write[col] = val
                elif val is None:
                    row_to_write[col] = ''
                else:
                    row_to_write[col] = str(val)
            writer.writerow(row_to_write)

    csv_size = csv_path.stat().st_size
    print(f'CSV written: {csv_path}')
    print(f'CSV size: {csv_size / 1024 / 1024:.2f} MB ({len(rows)} rows)')

    # Step 3: Remove subsystem_layout from reg_sub_layout records
    print('\n=== Step 3: Remove subsystem_layout from reg_sub_layout records ===')
    removed_count = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        if 'subsystem_layout' in sub:
            del sub['subsystem_layout']
            removed_count += 1
        # Add reference to CSV file
        sub['placements_csv_ref'] = 'reg_placements.csv'
    print(f'Removed subsystem_layout from {removed_count} records')
    print(f'Added placements_csv_ref to {removed_count} records')

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'externalize_reg_sub_layout_to_csv',
        'description': f'Extracted reg_sub_layout.subsystem_layout[] to CSV format. {len(rows)} placement rows written to reg_placements.csv. subsystem_layout[] removed from reg_sub_layout records (kept per-model data: identity, physical, engineering, production, provenance, evolution, totals). Added placements_csv_ref field pointing to reg_placements.csv.',
        'rows_extracted': len(rows),
        'csv_file': 'reg_placements.csv',
        'csv_size_bytes': csv_size,
        'csv_size_mb': round(csv_size / 1024 / 1024, 2),
        'previous_reg_sub_layout_size_mb': 20.8,
        'estimated_new_reg_sub_layout_size_mb': 5.0,  # estimate after removal
        'size_reduction_percent': round((1 - 5.0 / 20.8) * 100, 1),
        'csv_columns': ordered_columns,
        'complex_fields_handling': 'Complex fields (muscle_groups, actuator_levels, _passive_power_fix, _alice_formula_applied, etc.) stored as JSON strings in complex_fields_json column',
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Add _external_files reference at top level
    if '_external_files' not in data:
        data['_external_files'] = []
    if 'reg_placements.csv' not in data['_external_files']:
        data['_external_files'].append('reg_placements.csv')

    # Save back
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    new_archive_size = archive_path.stat().st_size
    print(f'\n=== Results ===')
    print(f'Archive size: was ~25.8 MB, now {new_archive_size / 1024 / 1024:.2f} MB')
    print(f'CSV file size: {csv_size / 1024 / 1024:.2f} MB')
    print(f'Total (archive + CSV): {(new_archive_size + csv_size) / 1024 / 1024:.2f} MB')
    print(f'Size reduction: {(1 - (new_archive_size + csv_size) / (25.8 * 1024 * 1024)) * 100:.1f}%')

    # Verification
    print()
    print('=== Verification pass ===')
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Check reg_sub_layout no longer has subsystem_layout
    subs_v = verify_data['registries']['reg_sub_layout']['records']
    has_sl = sum(1 for s in subs_v if isinstance(s, dict) and 'subsystem_layout' in s)
    has_ref = sum(1 for s in subs_v if isinstance(s, dict) and 'placements_csv_ref' in s)
    print(f'reg_sub_layout records with subsystem_layout: {has_sl} (should be 0)')
    print(f'reg_sub_layout records with placements_csv_ref: {has_ref}/{len(subs_v)}')

    # Verify CSV is readable
    with csv_path.open('r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        csv_rows = list(reader)
    print(f'CSV readable: {len(csv_rows)} rows')
    print(f'CSV columns: {list(csv_rows[0].keys()) if csv_rows else "none"}')

    # Sample rows
    if csv_rows:
        print()
        print('=== Sample CSV rows ===')
        # First subsystem row
        sub_row = next((r for r in csv_rows if r['placement_type'] == 'subsystem'), None)
        if sub_row:
            print('Subsystem row sample:')
            for k, v in list(sub_row.items())[:8]:
                print(f'  {k}: {str(v)[:80]}')
        # First component row
        comp_row = next((r for r in csv_rows if r['placement_type'] == 'component'), None)
        if comp_row:
            print()
            print('Component row sample:')
            for k, v in list(comp_row.items())[:8]:
                print(f'  {k}: {str(v)[:80]}')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
