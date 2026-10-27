#!/usr/bin/env python3
"""
Deep audit ALL registries v2.5.17 — find computable/redundant/empty fields.

For each registry, analyze:
  1. Fields that are COMPUTABLE (can be derived from other fields)
  2. Fields that are REDUNDANT (duplicate other fields)
  3. Fields with DEFAULT values (can be implicit)
  4. Fields with LOW coverage (< 50% records have them)
  5. Template/boilerplate strings (same across records)
  6. Nested structures that can be flattened or factorized

Then apply optimizations:
  - Remove computable fields
  - Remove redundant fields
  - Remove default values (implicit)
  - Factorize template strings
  - Remove empty fields
"""
import json
import os
import shutil
import hashlib
from datetime import datetime, timezone
from collections import defaultdict, Counter

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.17'):
    backup = ARCHIVE_PATH + '.bak.deep_audit_v2_5_17'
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


def get_size(obj):
    return len(json.dumps(obj, ensure_ascii=False).encode('utf-8'))


def audit_and_optimize_registry(name, records, is_nested=False):
    """Audit one registry and return optimization actions."""
    if not records or not isinstance(records, list):
        return []

    actions = []

    # Get all fields
    all_fields = set()
    for r in records:
        if isinstance(r, dict):
            all_fields.update(r.keys())

    # For each field: coverage, size, unique values
    field_info = {}
    for field in all_fields:
        present = 0
        total_size = 0
        values = []
        for r in records:
            if isinstance(r, dict) and field in r:
                present += 1
                v = r[field]
                total_size += get_size(v)
                v_str = json.dumps(v, sort_keys=True, ensure_ascii=False) if not isinstance(v, str) else v
                values.append(v_str)

        unique = set(values) if values else set()
        field_info[field] = {
            'present': present,
            'coverage': present / len(records) * 100 if records else 0,
            'total_size': total_size,
            'unique_count': len(unique),
            'values': values,
            'unique': unique,
        }

    # 1. Find COMPUTABLE fields (derived from others)
    computable_fields = {
        # reg_sub_layout specific
        'subsystem_count': 'len(subsystem_layout)',
        'total_mass': 'sum(subsystem_layout[*].mass_kg)',
        'total_mass_kg': 'duplicates mass_kg in subsystem_layout items',
        'dims_mm': 'generated from components[]',
        'dimensions': 'duplicates dims_mm (short version)',
        'calculation': 'template formula',
        'mass_g': 'mass_kg * 1000',
        'volume_cm3': 'computable from mass and density',
        'component_type': 'duplicates subsystem field',
        'specs_count': 'len(specs)',
        'content_preview': 'preview from specs',
        'generated': 'timestamp, not needed in data',
        'layout_type': 'always same value',
        # models specific
        '_pre_v2_5_15_specs_count': 'temp backup field',
        '_pre_v2_5_15_content_preview_preview': 'temp backup field',
        'iteration_verification_status': 'duplicates verification_status',
        'identity_preservation_check': 'verification text, can be in verification dict',
    }

    for field, reason in computable_fields.items():
        if field in field_info and field_info[field]['present'] > 0:
            actions.append({
                'action': 'remove_computable',
                'field': field,
                'reason': reason,
                'savings': field_info[field]['total_size'],
            })

    # 2. Find fields with single unique value (template/boilerplate)
    for field, info in field_info.items():
        if info['present'] > 5 and info['unique_count'] == 1:
            val = list(info['unique'])[0][:60] if info['unique'] else ''
            actions.append({
                'action': 'remove_template',
                'field': field,
                'reason': f'single unique value: "{val}"',
                'savings': info['total_size'],
            })

    # 3. Find fields with DEFAULT values (bool True, empty string, 1.0)
    for field, info in field_info.items():
        if info['present'] == 0:
            continue
        # Check if most values are defaults
        default_count = 0
        for v_str in info['values']:
            if v_str in ('true', '""', '"1.0"', '1.0', 'null', '0', '""', '""'):
                default_count += 1
        if default_count > info['present'] * 0.7:  # 70%+ are defaults
            actions.append({
                'action': 'remove_defaults',
                'field': field,
                'reason': f'{default_count}/{info["present"]} are default values',
                'savings': info['total_size'] * default_count / info['present'] if info['present'] else 0,
            })

    # 4. Find fields with LOW coverage (< 50%)
    for field, info in field_info.items():
        if 0 < info['coverage'] < 50 and info['total_size'] > 100:
            actions.append({
                'action': 'flag_low_coverage',
                'field': field,
                'reason': f'only {info["coverage"]:.0f}% coverage ({info["present"]}/{len(records)})',
                'savings': 0,  # no savings, just a flag
            })

    # 5. For nested records (subsystem_layout items), check inner fields
    if name == 'reg_sub_layout':
        # Check subsystem_layout[*] inner fields
        all_sl_items = []
        for r in records:
            sl = r.get('subsystem_layout', [])
            if isinstance(sl, list):
                all_sl_items.extend(sl)

        if all_sl_items:
            sl_fields = set()
            for item in all_sl_items:
                if isinstance(item, dict):
                    sl_fields.update(item.keys())

            for field in sl_fields:
                present = sum(1 for item in all_sl_items if isinstance(item, dict) and field in item)
                total_size = sum(get_size(item.get(field, '')) for item in all_sl_items if isinstance(item, dict) and field in item)
                values = []
                for item in all_sl_items:
                    if isinstance(item, dict) and field in item:
                        v = item[field]
                        v_str = json.dumps(v, sort_keys=True, ensure_ascii=False) if not isinstance(v, str) else v
                        values.append(v_str)
                unique = set(values) if values else set()

                # Remove if computable or template
                if field in computable_fields:
                    actions.append({
                        'action': 'remove_computable_nested',
                        'field': f'subsystem_layout[*].{field}',
                        'reason': computable_fields[field],
                        'savings': total_size,
                    })
                elif present > 5 and len(unique) == 1:
                    val = list(unique)[0][:60] if unique else ''
                    actions.append({
                        'action': 'remove_template_nested',
                        'field': f'subsystem_layout[*].{field}',
                        'reason': f'single unique value: "{val}"',
                        'savings': total_size,
                    })

                # Check for default values in nested
                default_count = sum(1 for v in values if v in ('true', '""', '"1.0"', '1.0'))
                if default_count > present * 0.7:
                    actions.append({
                        'action': 'remove_defaults_nested',
                        'field': f'subsystem_layout[*].{field}',
                        'reason': f'{default_count}/{present} are defaults',
                        'savings': total_size * default_count / present if present else 0,
                    })

            # Check components[*] inner fields
            all_comps = []
            for item in all_sl_items:
                if isinstance(item, dict):
                    comps = item.get('components', [])
                    if isinstance(comps, list):
                        all_comps.extend(comps)

            if all_comps:
                comp_fields = set()
                for c in all_comps:
                    if isinstance(c, dict):
                        comp_fields.update(c.keys())

                for field in comp_fields:
                    present = sum(1 for c in all_comps if isinstance(c, dict) and field in c)
                    total_size = sum(get_size(c.get(field, '')) for c in all_comps if isinstance(c, dict) and field in c)
                    values = []
                    for c in all_comps:
                        if isinstance(c, dict) and field in c:
                            v = c[field]
                            v_str = json.dumps(v, sort_keys=True, ensure_ascii=False) if not isinstance(v, str) else v
                            values.append(v_str)
                    unique = set(values) if values else set()

                    # Check for default values
                    default_count = sum(1 for v in values if v in ('""', '"1.0"', '1.0'))
                    if default_count > present * 0.7:
                        actions.append({
                            'action': 'remove_defaults_comp',
                            'field': f'components[*].{field}',
                            'reason': f'{default_count}/{present} are defaults ({default_count/present*100:.0f}%)',
                            'savings': total_size * default_count / present if present else 0,
                        })

                    # Remove name field — can be looked up from reg_components
                    if field == 'name' and present > 0:
                        actions.append({
                            'action': 'remove_lookup_field',
                            'field': f'components[*].name',
                            'reason': 'can be looked up from reg_components by component_id',
                            'savings': total_size,
                        })

    return actions


def apply_optimizations(archive):
    """Apply all optimization actions to all registries."""
    registries = archive.get('registries', {})
    total_savings = 0
    total_actions = 0
    registry_report = []

    for reg_name in sorted(registries.keys()):
        reg = registries[reg_name]
        if not isinstance(reg, dict):
            continue
        records = reg.get('records', [])
        if not isinstance(records, list) or not records:
            continue

        # Special handling for reg_dgp_templates (records is a dict, not list)
        if isinstance(records, dict):
            continue

        size_before = get_size(reg)
        actions = audit_and_optimize_registry(reg_name, records)

        if not actions:
            continue

        # Apply actions
        applied = 0
        savings = 0

        for action in actions:
            field = action['field']
            reason = action['reason']
            action_type = action['action']
            field_savings = action['savings']

            if action_type.startswith('remove_computable') or action_type == 'remove_template' or action_type == 'remove_lookup_field':
                # Remove field from all records
                if '.' not in field:
                    # Top-level field
                    for r in records:
                        if isinstance(r, dict) and field in r:
                            del r[field]
                    applied += 1
                    savings += field_savings
                elif field.startswith('subsystem_layout[*].'):
                    # Nested in subsystem_layout
                    inner_field = field.split('.', 1)[1]
                    for r in records:
                        sl = r.get('subsystem_layout', [])
                        if isinstance(sl, list):
                            for item in sl:
                                if isinstance(item, dict) and inner_field in item:
                                    del item[inner_field]
                    applied += 1
                    savings += field_savings
                elif field.startswith('components[*].'):
                    # Nested in components
                    inner_field = field.split('.', 1)[1]
                    for r in records:
                        sl = r.get('subsystem_layout', [])
                        if isinstance(sl, list):
                            for item in sl:
                                if isinstance(item, dict):
                                    comps = item.get('components', [])
                                    if isinstance(comps, list):
                                        for c in comps:
                                            if isinstance(c, dict) and inner_field in c:
                                                del c[inner_field]
                    applied += 1
                    savings += field_savings

            elif action_type.startswith('remove_defaults'):
                # Remove default values (only delete when value is default)
                if '.' not in field:
                    for r in records:
                        if isinstance(r, dict) and field in r:
                            v = r[field]
                            v_str = json.dumps(v, sort_keys=True, ensure_ascii=False) if not isinstance(v, str) else v
                            if v_str in ('true', '""', '"1.0"', '1.0', 'null'):
                                del r[field]
                    applied += 1
                    savings += field_savings
                elif field.startswith('subsystem_layout[*].'):
                    inner_field = field.split('.', 1)[1]
                    for r in records:
                        sl = r.get('subsystem_layout', [])
                        if isinstance(sl, list):
                            for item in sl:
                                if isinstance(item, dict) and inner_field in item:
                                    v = item[inner_field]
                                    v_str = json.dumps(v, sort_keys=True, ensure_ascii=False) if not isinstance(v, str) else v
                                    if v_str in ('true', '""', '"1.0"', '1.0', 'null'):
                                        del item[inner_field]
                    applied += 1
                    savings += field_savings
                elif field.startswith('components[*].'):
                    inner_field = field.split('.', 1)[1]
                    for r in records:
                        sl = r.get('subsystem_layout', [])
                        if isinstance(sl, list):
                            for item in sl:
                                if isinstance(item, dict):
                                    comps = item.get('components', [])
                                    if isinstance(comps, list):
                                        for c in comps:
                                            if isinstance(c, dict) and inner_field in c:
                                                v = c[inner_field]
                                                v_str = json.dumps(v, sort_keys=True, ensure_ascii=False) if not isinstance(v, str) else v
                                                if v_str in ('""', '"1.0"', '1.0'):
                                                    del c[inner_field]
                    applied += 1
                    savings += field_savings

        size_after = get_size(reg)
        actual_savings = size_before - size_after

        if applied > 0:
            registry_report.append({
                'registry': reg_name,
                'records': len(records),
                'size_before_kb': size_before / 1024,
                'size_after_kb': size_after / 1024,
                'actual_savings_kb': actual_savings / 1024,
                'actions_applied': applied,
                'actions': [a for a in actions if a['action'].startswith('remove')],
            })
            total_savings += actual_savings
            total_actions += applied

    return total_savings, total_actions, registry_report


def main():
    print('=' * 80)
    print('DEEP AUDIT ALL REGISTRIES v2.5.17')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()

    archive = load_archive()
    size_before = get_size(archive)
    print(f'Archive size before: {size_before/1024/1024:.2f} MB')
    print()

    # Audit each registry
    registries = archive.get('registries', {})
    print(f'{"Registry":25s} | {"Records":>8s} | {"Size KB":>10s}')
    print('-' * 50)
    for name in sorted(registries.keys()):
        reg = registries[name]
        if not isinstance(reg, dict):
            continue
        records = reg.get('records', [])
        if isinstance(records, list):
            rec_count = len(records)
        elif isinstance(records, dict):
            rec_count = len(records)
        else:
            rec_count = 0
        size = get_size(reg)
        print(f'{name:25s} | {rec_count:>8d} | {size/1024:>9.1f} KB')

    # Apply optimizations
    print()
    print('=' * 80)
    print('APPLYING OPTIMIZATIONS')
    print('=' * 80)

    total_savings, total_actions, report = apply_optimizations(archive)

    # Print report
    print()
    print('=' * 80)
    print('OPTIMIZATION REPORT')
    print('=' * 80)
    for entry in report:
        print(f'\n{entry["registry"]} ({entry["records"]} records):')
        print(f'  Size: {entry["size_before_kb"]:.1f} KB → {entry["size_after_kb"]:.1f} KB (saved {entry["actual_savings_kb"]:.1f} KB)')
        print(f'  Actions applied: {entry["actions_applied"]}')
        for a in entry['actions'][:10]:
            print(f'    • {a["field"]}: {a["reason"][:60]} (savings: {a["savings"]/1024:.1f} KB)')
        if len(entry['actions']) > 10:
            print(f'    ... and {len(entry["actions"]) - 10} more')

    size_after = get_size(archive)
    print()
    print('=' * 80)
    print('SUMMARY')
    print('=' * 80)
    print(f'Archive size before: {size_before/1024/1024:.2f} MB')
    print(f'Archive size after:  {size_after/1024/1024:.2f} MB')
    print(f'Total savings:       {(size_before - size_after)/1024/1024:.2f} MB ({(size_before - size_after)/size_before*100:.1f}%)')
    print(f'Total actions:       {total_actions}')

    # Save
    print()
    print('=== SAVE ===')
    save_archive(archive, 'v2.5.17')


if __name__ == '__main__':
    main()
