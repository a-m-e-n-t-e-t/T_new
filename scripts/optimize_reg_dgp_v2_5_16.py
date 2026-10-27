#!/usr/bin/env python3
"""
Optimize reg_dgp v2.5.16 — факторизация повторяющихся данных.

HIGH IMPACT optimization: 6.38 MB savings (41% of archive)

reg_dgp содержит 8.02 MB, но 80% данных — дубликаты между 158 моделями.
Все модели используют одни и те же engineering solutions.

Стратегия:
  1. Создать reg_dgp_templates реестр с уникальными значениями
  2. В reg_dgp[*].data[field] заменить полное значение на template_id
  3. Сохранить mapping: template_id → full_data

Поля для факторизации (по приоритету):
  • improvement_directions_to_physical_limits (2.41 MB savings)
  • electronics_degradation_solutions (1.41 MB savings)
  • new_2026_technologies_for_extended_lifetime (1.15 MB savings)
  • subsystem_lifetimes (816 KB savings)
  • stirling_engine_solutions (277 KB savings)
  • synthetic_skin_solution (217 KB savings)
  • alice_lifetime_mitigations (180 KB savings)
  • subsystem_engineering_data (64 KB savings)
"""
import json
import os
import shutil
import hashlib
from datetime import datetime, timezone
from collections import defaultdict

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Fields to factorize (8 largest fields with duplicates)
FIELDS_TO_FACTORIZE = [
    'improvement_directions_to_physical_limits',
    'electronics_degradation_solutions',
    'new_2026_technologies_for_extended_lifetime',
    'subsystem_lifetimes',
    'stirling_engine_solutions',
    'synthetic_skin_solution',
    'alice_lifetime_mitigations',
    'subsystem_engineering_data',
]


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.16'):
    backup = ARCHIVE_PATH + '.bak.optimize_reg_dgp_v2_5_16'
    shutil.copy2(ARCHIVE_PATH, backup)
    print(f'  ✓ Backup: {backup}')
    with open(ARCHIVE_PATH, 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)
    print(f'  ✓ Saved: {ARCHIVE_PATH}')
    vdir = f'/home/z/my-project/repo_structure/archive/{version_tag}'
    os.makedirs(vdir, exist_ok=True)
    with open(f'{vdir}/archive.json', 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)
    print(f'  ✓ Versioned: {vdir}/archive.json')


def get_data_hash(data):
    """Get stable hash of data for deduplication."""
    return hashlib.md5(json.dumps(data, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()


def factorize_reg_dgp(archive):
    """Factorize reg_dgp — replace duplicated data with template references."""
    print('=' * 80)
    print('FACTORIZE reg_dgp v2.5.16 — HIGH IMPACT optimization')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()

    registries = archive.get('registries', {})
    reg_dgp = registries.get('reg_dgp', {})
    dgp_recs = reg_dgp.get('records', [])

    print(f'reg_dgp records: {len(dgp_recs)}')
    print(f'Fields to factorize: {len(FIELDS_TO_FACTORIZE)}')
    print()

    # Calculate size before
    size_before = len(json.dumps(reg_dgp, ensure_ascii=False).encode('utf-8'))
    print(f'Size before: {size_before/1024/1024:.2f} MB')
    print()

    # Step 1: For each field, collect all unique values
    print('=== STEP 1: Collect unique values per field ===')
    field_unique = {}  # field → {hash → (template_id, data)}
    field_template_counter = {}  # field → next template number

    for field in FIELDS_TO_FACTORIZE:
        field_unique[field] = {}
        field_template_counter[field] = 0
        for r in dgp_recs:
            data = r.get('data', {})
            if field in data:
                value = data[field]
                h = get_data_hash(value)
                if h not in field_unique[field]:
                    # Create new template
                    field_template_counter[field] += 1
                    tpl_id = f'tpl_{field[:3]}_{field_template_counter[field]:03d}'
                    field_unique[field][h] = (tpl_id, value)

        unique_count = len(field_unique[field])
        total_count = sum(1 for r in dgp_recs if field in r.get('data', {}))
        print(f'  {field}: {total_count} records → {unique_count} unique templates')

    # Step 2: Build reg_dgp_templates registry
    print()
    print('=== STEP 2: Build reg_dgp_templates registry ===')
    templates = {}  # template_id → full_data
    for field, hash_map in field_unique.items():
        for h, (tpl_id, data) in hash_map.items():
            templates[tpl_id] = {
                'field': field,
                'data': data,
                'source_field': field,
                'created_at': datetime.now(TZ).isoformat(),
                'optimization_v2_5_16': True,
            }
    print(f'  Total templates: {len(templates)}')

    # Calculate templates size
    templates_size = len(json.dumps(templates, ensure_ascii=False).encode('utf-8'))
    print(f'  Templates size: {templates_size/1024:.1f} KB')

    # Step 3: Replace full data in reg_dgp with template_id references
    print()
    print('=== STEP 3: Replace full data with template_id references ===')
    replaced_count = 0
    for r in dgp_recs:
        data = r.get('data', {})
        for field in FIELDS_TO_FACTORIZE:
            if field in data:
                value = data[field]
                h = get_data_hash(value)
                if h in field_unique[field]:
                    tpl_id = field_unique[field][h][0]
                    # Save original field name for reference
                    data[field] = tpl_id  # Replace full data with template_id
                    replaced_count += 1

    print(f'  Replaced {replaced_count} field values with template_id references')

    # Step 4: Add reg_dgp_templates to registries
    print()
    print('=== STEP 4: Add reg_dgp_templates registry ===')
    registries['reg_dgp_templates'] = {
        'name': 'dgp_templates',
        'prefix': 'tpl',
        'count': len(templates),
        'records': templates,
        'desc': 'Factorized templates for reg_dgp — unique data values referenced by template_id',
        'optimization_v2_5_16_applied': True,
        'optimization_note': f'Created from reg_dgp factorization. {replaced_count} field values replaced with template_id references.',
    }
    print(f'  ✓ Added reg_dgp_templates ({len(templates)} templates)')

    # Update reg_dgp description
    reg_dgp['optimization_v2_5_16_applied'] = True
    reg_dgp['optimization_note'] = f'Factorized: {replaced_count} field values replaced with template_id references. See reg_dgp_templates for full data.'

    # Calculate size after
    size_after_reg_dgp = len(json.dumps(reg_dgp, ensure_ascii=False).encode('utf-8'))
    size_after_templates = len(json.dumps(registries['reg_dgp_templates'], ensure_ascii=False).encode('utf-8'))
    size_after = size_after_reg_dgp + size_after_templates

    print()
    print('=== RESULTS ===')
    print(f'  reg_dgp size before: {size_before/1024/1024:.2f} MB')
    print(f'  reg_dgp size after:  {size_after_reg_dgp/1024:.1f} KB')
    print(f'  reg_dgp_templates:   {size_after_templates/1024:.1f} KB')
    print(f'  TOTAL after:         {(size_after_reg_dgp + size_after_templates)/1024:.1f} KB')
    print(f'  Savings:            {(size_before - size_after)/1024/1024:.2f} MB ({(size_before - size_after)/size_before*100:.1f}%)')

    # Total archive size
    total_after = len(json.dumps(archive, ensure_ascii=False).encode('utf-8'))
    print(f'\n  Total archive size: {total_after/1024/1024:.2f} MB')

    return size_before - size_after


def main():
    archive = load_archive()
    savings = factorize_reg_dgp(archive)

    print()
    print('=== SAVE ===')
    save_archive(archive, 'v2.5.16')

    print()
    print('=' * 80)
    print('SUMMARY')
    print('=' * 80)
    print(f'Optimization: reg_dgp factorization (HIGH IMPACT)')
    print(f'Savings: {savings/1024/1024:.2f} MB')
    print(f'New registry: reg_dgp_templates')
    print(f'Fields factorized: {len(FIELDS_TO_FACTORIZE)}')


if __name__ == '__main__':
    main()
