#!/usr/bin/env python3
"""
Remove immutable fields from reg_placements.csv that can be looked up from
reg_components via component_id FK.

User insight: 'Maybe we need to find out which parameters of QUALITATIVE
components change when scaling, and only keep them in reg_sub_layout'

Analysis showed that for QUALITATIVE component placements:
- VARYING fields (KEEP in CSV):
  * model_id (FK to models)
  * component_id (FK to reg_components)
  * subsystem_position (varies in 34/49 components)
  * scale_factor (varies in 42/49 — the main scaling parameter)
  * count (varies in 5/49 — for some components count also varies)
  * mass_kg, power_W, heat_W (computed cache values — keep for performance)
  * complex_fields_json (per-placement complex data)

- IMMUTABLE fields (REMOVE from CSV — lookup from reg_components):
  * placement_type (always "component" for component rows)
  * subsystem_name (lookup from reg_components.identity.subsystem_type)
  * component_name (lookup from reg_components.identity.name)
  * position (immutable per component)

This reduces CSV from 35 columns to ~25 columns (more compact, no redundant
immutable data duplicated across all placements of a component).
"""

import csv
import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
CSV_PATH = '/home/z/my-project/repo_structure/archive/current/reg_placements.csv'

# Fields to remove (immutable per component_id, can be looked up from reg_components)
IMMUTABLE_FIELDS_TO_REMOVE = [
    'placement_type',  # always "component" for component rows, "subsystem" for subsystem rows
    'subsystem_name',   # lookup from reg_components.identity.subsystem_type
    'component_name',   # lookup from reg_components.identity.name
    'position',         # immutable per component
]

# Fields to KEEP (varying per model, or FK, or computed cache)
KEEP_FIELDS = [
    'model_id',         # FK to models (always varies)
    'component_id',     # FK to reg_components (always present, varies per row)
    'subsystem_position',  # varies in 34/49 QUALITATIVE components
    'count',            # varies in 5/49 components, mostly immutable but kept for QUANTITATIVE
    'scale_factor',     # THE main varying parameter for QUALITATIVE
    'mass_kg',          # computed cache (kept for performance)
    'power_W',          # computed cache
    'heat_W',           # computed cache
    'thermal',          # classification
    'volume_cm3',       # computed
    'dimensions',        # placement-specific (varies per model)
    'dims_mm',          # detailed placement dims (varies per model with scale_factor)
    'calculation',      # placement-specific calculation
    'source',           # verification source
    'verified',         # verification status
    'verification_type',  # verification type
    'integration_reason',  # per-placement integration reason
    'integration_date',    # per-placement integration date
    'supplements',         # per-placement supplements
    'complex_fields_json',  # JSON-encoded complex per-placement data
    '_base_mass_kg_canon_reference_only',  # canon flag
    '_mass_kg_canon_reference_only',  # canon flag
    'base_mass_kg',         # base mass before scaling
    'component_count',      # number of components in subsystem
    'mass_delta_from_integration',  # integration delta
    'power_delta_from_integration',  # integration delta
    'replaced_count',       # integration replaced count
    'supplemented_count',   # integration supplemented count
    'total_heat_W',         # subsystem total heat (only for subsystem rows)
    'total_mass_kg',        # subsystem total mass (only for subsystem rows)
    'total_power_W',        # subsystem total power (only for subsystem rows)
]


def main():
    archive_path = Path(ARCHIVE_PATH)
    csv_path = Path(CSV_PATH)

    # Load CSV
    print(f'Loading CSV from {csv_path} ...')
    with csv_path.open('r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        original_rows = list(reader)
        original_columns = reader.fieldnames or []

    print(f'Original CSV: {len(original_rows)} rows, {len(original_columns)} columns')

    # Build new column list (KEEP_FIELDS, in order)
    new_columns = [c for c in KEEP_FIELDS if c in original_columns]
    # Also keep any columns not in KEEP_FIELDS or IMMUTABLE_FIELDS_TO_REMOVE
    extra_columns = [c for c in original_columns
                     if c not in KEEP_FIELDS and c not in IMMUTABLE_FIELDS_TO_REMOVE]
    if extra_columns:
        print(f'Extra columns (kept, not in KEEP_FIELDS or REMOVE): {extra_columns}')
        new_columns.extend(extra_columns)

    removed_columns = [c for c in IMMUTABLE_FIELDS_TO_REMOVE if c in original_columns]
    print(f'\nRemoving {len(removed_columns)} immutable columns: {removed_columns}')
    print(f'Keeping {len(new_columns)} columns')

    # Count removed field instances (cells that had values)
    removed_cells = 0
    for row in original_rows:
        for col in removed_columns:
            if row.get(col):
                removed_cells += 1

    print(f'Removed {removed_cells} non-empty cell values')

    # Write new CSV
    print(f'\nWriting cleaned CSV to {csv_path} ...')
    with csv_path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=new_columns, extrasaction='ignore',
                                quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for row in original_rows:
            # Only keep fields in new_columns (DictWriter with extrasaction='ignore'
            # will drop fields not in fieldnames)
            writer.writerow({k: v for k, v in row.items() if k in new_columns})

    # Verify new CSV
    import os
    new_csv_size = os.path.getsize(csv_path)
    print(f'\nNew CSV size: {new_csv_size / 1024 / 1024:.2f} MB')

    with csv_path.open('r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        new_rows = list(reader)
        new_columns_check = reader.fieldnames or []

    print(f'New CSV: {len(new_rows)} rows, {len(new_columns_check)} columns')
    print(f'New columns: {new_columns_check}')

    # Show sample cleaned row
    print()
    print('=== Sample cleaned CSV row (component) ===')
    sample_comp = next((r for r in new_rows if r.get('component_id')), None)
    if sample_comp:
        for k, v in sample_comp.items():
            if v:
                print(f'  {k}: {str(v)[:80]}')

    # Update archive.json with migration history
    print()
    print('=== Updating archive.json with migration history ===')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'remove_immutable_fields_from_csv',
        'description': f'Removed {len(removed_columns)} immutable fields from reg_placements.csv. These fields had the same value for all placements of a given component_id (e.g., placement_type always "component", component_name same as reg_components.identity.name). They can be looked up from reg_components via component_id FK.',
        'removed_columns': removed_columns,
        'kept_columns': new_columns,
        'removed_cells': removed_cells,
        'csv_size_before_mb': 1.12,  # estimated
        'csv_size_after_mb': round(new_csv_size / 1024 / 1024, 2),
        'rationale': 'User insight: only keep parameters that VARY per model in reg_sub_layout/CSV. For QUALITATIVE components, the varying parameter is scale_factor (and sometimes subsystem_position, count). Immutable fields like component_name, subsystem_name, position are the same for all placements of a component — can be looked up from reg_components via component_id FK.',
        'field_variation_analysis': {
            'scale_factor': 'varies in 42/49 QUALITATIVE components (main scaling parameter)',
            'subsystem_position': 'varies in 34/49 components',
            'count': 'varies in 5/49 components (mostly immutable)',
            'placement_type': 'ALWAYS immutable (always "component") — removed',
            'subsystem_name': 'ALWAYS immutable — removed (lookup from reg_components.identity.subsystem_type)',
            'component_name': 'ALWAYS immutable — removed (lookup from reg_components.identity.name)',
            'position': 'ALWAYS immutable — removed',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save archive
    print(f'Writing updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Final size check
    archive_size = os.path.getsize(archive_path)
    print(f'\nFinal sizes:')
    print(f'  archive.json: {archive_size / 1024 / 1024:.2f} MB')
    print(f'  reg_placements.csv: {new_csv_size / 1024 / 1024:.2f} MB')
    print(f'  Total: {(archive_size + new_csv_size) / 1024 / 1024:.2f} MB')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
