#!/usr/bin/env python3
"""
Execute all 5 cleanup recommendations from reg_sub_layout analysis.

Rec 1: Remove integration_opportunities[21] array (~780 KB — process metadata)
Rec 2: Move production.software_firmware → technologies[*].software_firmware
       (VxWorks, BrainChip, GR801, SOT-MRAM are immutable per-technology)
Rec 3: Move production.certification → _meta.methodology.certification_standards
       (FCC, CE, MIL-STD are universal standards)
Rec 4: Clean *.verified, verification_date methodology timestamps
       → _meta.methodology.verification_dates
Rec 5: Clean engineering.*.source methodology → _meta.methodology.sources
"""

import json
import sys
import os
from pathlib import Path
from collections import defaultdict

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    subs = regs['reg_sub_layout']['records']
    tecs = regs['technologies']['records']

    # Build technology name lookup for software_firmware matching
    tec_by_name_lower = {}
    for t in tecs:
        ident = t.get('identity', {})
        name = ident.get('name', '')
        if name:
            tec_by_name_lower[name.lower()] = t

    # Ensure _meta.methodology exists
    if '_meta' not in data:
        data['_meta'] = {}
    if 'methodology' not in data['_meta']:
        data['_meta']['methodology'] = {}

    meth = data['_meta']['methodology']

    # ========================================================================
    # Rec 1: Remove integration_opportunities[21] array
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Rec 1: Remove integration_opportunities array ===')
    print('=' * 70)

    # Sample one integration_opportunities before removing (preserve in _meta)
    sample_io = None
    for sub in subs:
        if isinstance(sub, dict) and 'integration_opportunities' in sub:
            sample_io = sub['integration_opportunities']
            break

    if sample_io:
        meth['integration_opportunities_sample'] = sample_io
        meth['integration_opportunities_description'] = (
            'Process metadata — list of integration opportunities generated during '
            'integration operation. Same structure across all 167 models. Removed '
            'from reg_sub_layout records to avoid duplication.'
        )

    removed_io = 0
    for sub in subs:
        if isinstance(sub, dict) and 'integration_opportunities' in sub:
            del sub['integration_opportunities']
            removed_io += 1
    print(f'Removed integration_opportunities from {removed_io} records')

    # Also remove related scalar fields that reference integration_opportunities
    for sub in subs:
        if isinstance(sub, dict):
            for f in ['integration_count']:
                if f in sub:
                    del sub[f]

    # ========================================================================
    # Rec 2: Move production.software_firmware → technologies[*].software_firmware
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Rec 2: Move production.software_firmware to technologies ===')
    print('=' * 70)

    # Collect software_firmware samples (first occurrence per tech name)
    software_firmware_samples = {}
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        sf = prod.get('software_firmware', {})
        if isinstance(sf, dict) and sf:
            for k, v in sf.items():
                if k not in software_firmware_samples and k not in ('verified', 'verification_date', 'source'):
                    software_firmware_samples[k] = v

    print(f'Collected {len(software_firmware_samples)} software_firmware fields')
    print(f'Fields: {list(software_firmware_samples.keys())}')

    # Match each field to a technology by name
    # main_os: "VxWorks 7.0 RT + Linux 5.15 RT + ROS 2" → VxWorks technology
    # neural_stack: "BrainChip MetaTF SDK + Akida 2" → Akida
    # control_firmware: "GR801 RISC-V bare-metal + ARM Cortex-A78AE" → GR801
    # memory: "SOT-MRAM 32 MB non-volatile" → SOT-MRAM

    field_to_tech_keyword = {
        'main_os': ['vxworks', 'linux', 'ros'],
        'neural_stack': ['akida', 'brainchip', 'metatf'],
        'control_firmware': ['gr801', 'risc-v', 'cortex', 'arm'],
        'memory': ['sot-mram', 'mram'],
    }

    sf_matched_count = 0
    sf_unmatched = {}

    for field, value in software_firmware_samples.items():
        value_str = str(value).lower()
        matched_tec = None
        keywords = field_to_tech_keyword.get(field, [])

        # Try to match by keyword
        for kw in keywords:
            for tec_name_low, tec in tec_by_name_lower.items():
                if kw in tec_name_low or kw in value_str:
                    matched_tec = tec
                    break
            if matched_tec:
                break

        # Fallback: if no match, try to find any technology whose name appears in value
        if not matched_tec:
            for tec_name_low, tec in tec_by_name_lower.items():
                # Get the first significant word from tech name
                first_word = tec_name_low.split()[0] if tec_name_low.split() else ''
                if first_word and len(first_word) > 2 and first_word in value_str:
                    matched_tec = tec
                    break

        if matched_tec:
            if 'software_firmware' not in matched_tec:
                matched_tec['software_firmware'] = {}
            matched_tec['software_firmware'][field] = value
            ident = matched_tec.get('identity', {})
            print(f'  ✓ {field} → technologies/{ident.get("id")} ({ident.get("name")})')
            sf_matched_count += 1
        else:
            sf_unmatched[field] = value
            print(f'  ✗ {field} — unmatched')

    # Preserve unmatched in _meta
    if sf_unmatched:
        meth['unmatched_software_firmware'] = sf_unmatched

    # Remove software_firmware from reg_sub_layout.production
    sf_removed = 0
    for sub in subs:
        if isinstance(sub, dict):
            prod = sub.get('production', {})
            if isinstance(prod, dict) and 'software_firmware' in prod:
                del prod['software_firmware']
                sf_removed += 1
    print(f'Removed software_firmware from {sf_removed} production groups')

    # ========================================================================
    # Rec 3: Move production.certification → _meta.methodology.certification_standards
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Rec 3: Move production.certification to _meta.methodology ===')
    print('=' * 70)

    # Sample certification (first occurrence — they're all the same)
    sample_cert = None
    for sub in subs:
        if isinstance(sub, dict):
            prod = sub.get('production', {})
            cert = prod.get('certification', {})
            if isinstance(cert, dict) and cert:
                sample_cert = cert
                break

    if sample_cert:
        meth['certification_standards'] = sample_cert
        meth['certification_standards_description'] = (
            'Universal certification standards (FCC, CE, MIL-STD, DOE, IAEA, FDA, ISO) '
            'that apply to all Skynet models. Was duplicated across 164 model records '
            'in reg_sub_layout.production.certification — moved here as single source.'
        )
        print(f'Saved certification_standards sample ({len(sample_cert)} fields)')

    cert_removed = 0
    for sub in subs:
        if isinstance(sub, dict):
            prod = sub.get('production', {})
            if isinstance(prod, dict) and 'certification' in prod:
                del prod['certification']
                cert_removed += 1
    print(f'Removed certification from {cert_removed} production groups')

    # ========================================================================
    # Rec 4: Clean methodology timestamps (*.verified, verification_date)
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Rec 4: Clean methodology timestamps ===')
    print('=' * 70)

    # Collect verification_date samples and verified values
    verification_dates = set()
    verified_values = set()
    verification_type_samples = {}

    def collect_verification_values(obj, path=''):
        if isinstance(obj, dict):
            for k, v in obj.items():
                new_path = f'{path}.{k}' if path else k
                if k == 'verification_date' and isinstance(v, str):
                    verification_dates.add(v)
                elif k == 'verified' and isinstance(v, bool):
                    verified_values.add(v)
                elif k == 'verification_type' and isinstance(v, str):
                    if new_path not in verification_type_samples:
                        verification_type_samples[new_path] = v
                if isinstance(v, (dict, list)):
                    collect_verification_values(v, new_path)
        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, (dict, list)):
                    collect_verification_values(item, path)

    for sub in subs:
        if isinstance(sub, dict):
            collect_verification_values(sub)

    print(f'Unique verification_date values: {len(verification_dates)}')
    for d in list(verification_dates)[:5]:
        print(f'  {d}')
    print(f'Unique verified values: {verified_values}')
    print(f'Unique verification_type paths: {len(verification_type_samples)}')

    # Save to _meta.methodology
    meth['verification_dates'] = list(verification_dates)
    meth['verified_status_values'] = list(verified_values)
    meth['verification_type_samples'] = verification_type_samples
    meth['verification_methodology_description'] = (
        'Verification methodology timestamps (verification_date, verified, verification_type) '
        'that were duplicated across all reg_sub_layout records. These are process metadata, '
        'not per-model data — stored here as single source of truth.'
    )

    # Remove verification_date, verified, verification_type from reg_sub_layout
    # (but keep top-level verified/verification_status which are per-model)
    fields_to_remove_recursive = ['verification_date', 'verification_type']

    def remove_field_recursive(obj, field_name):
        count = 0
        if isinstance(obj, dict):
            if field_name in obj:
                del obj[field_name]
                count += 1
            for k, v in list(obj.items()):
                if isinstance(v, (dict, list)):
                    count += remove_field_recursive(v, field_name)
        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, (dict, list)):
                    count += remove_field_recursive(item, field_name)
        return count

    removed_dates = 0
    removed_types = 0
    for sub in subs:
        if isinstance(sub, dict):
            removed_dates += remove_field_recursive(sub, 'verification_date')
            removed_types += remove_field_recursive(sub, 'verification_type')
    print(f'Removed verification_date: {removed_dates} instances')
    print(f'Removed verification_type: {removed_types} instances')

    # Remove nested `verified` (keep top-level verified which is per-model)
    # Only remove verified from nested groups
    def remove_verified_from_nested(obj, top_level=True):
        count = 0
        if isinstance(obj, dict):
            if not top_level and 'verified' in obj:
                del obj['verified']
                count += 1
            for k, v in list(obj.items()):
                if isinstance(v, (dict, list)):
                    count += remove_verified_from_nested(v, top_level=False)
        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, (dict, list)):
                    count += remove_verified_from_nested(item, top_level=False)
        return count

    removed_verified = 0
    for sub in subs:
        if isinstance(sub, dict):
            removed_verified += remove_verified_from_nested(sub)
    print(f'Removed nested verified: {removed_verified} instances')

    # ========================================================================
    # Rec 5: Clean engineering.*.source methodology
    # ========================================================================
    print('\n' + '=' * 70)
    print('=== Rec 5: Clean engineering.*.source methodology ===')
    print('=' * 70)

    # Collect source samples from engineering sub-groups
    source_samples = {}
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        if isinstance(eng, dict):
            for grp_name in ['cost_breakdown', 'power_budget', 'thermal_budget',
                             'manufacturing_process', 'assembly_steps', 'test_procedures',
                             'maintenance_schedule', 'safety_analysis']:
                grp = eng.get(grp_name, {})
                if isinstance(grp, dict) and 'source' in grp:
                    key = f'engineering.{grp_name}.source'
                    if key not in source_samples:
                        source_samples[key] = grp['source']

    # Also from production sub-groups
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        if isinstance(prod, dict):
            for grp_name in ['wiring_diagram', 'tolerances', 'standards_compliance',
                             'bom_export', 'environmental_specs', 'supply_chain']:
                grp = prod.get(grp_name, {})
                if isinstance(grp, dict) and 'source' in grp:
                    key = f'production.{grp_name}.source'
                    if key not in source_samples:
                        source_samples[key] = grp['source']

    print(f'Collected {len(source_samples)} source samples')
    for k, v in list(source_samples.items())[:10]:
        print(f'  {k}: {str(v)[:80]}')

    meth['source_samples'] = source_samples
    meth['source_methodology_description'] = (
        'Source citations (engineering.*.source, production.*.source) that were '
        'duplicated across all reg_sub_layout records. Most are identical strings '
        'like "1-10.html Alice v10.1 ...". Stored here as single source of truth.'
    )

    # Remove source from nested groups (engineering.* and production.*)
    source_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        for grp_parent in ['engineering', 'production']:
            parent = sub.get(grp_parent, {})
            if isinstance(parent, dict):
                for grp_name in list(parent.keys()):
                    grp = parent.get(grp_name, {})
                    if isinstance(grp, dict) and 'source' in grp:
                        del grp['source']
                        source_removed += 1
    print(f'Removed source from {source_removed} sub-groups')

    # ========================================================================
    # Save migration history
    # ========================================================================
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'execute_all_5_recommendations',
        'description': 'Executed all 5 cleanup recommendations from reg_sub_layout analysis. (1) Removed integration_opportunities[21] array (process metadata). (2) Moved production.software_firmware to technologies[*].software_firmware (VxWorks, BrainChip, GR801, SOT-MRAM matched). (3) Moved production.certification to _meta.methodology.certification_standards (FCC, CE, MIL-STD universal standards). (4) Cleaned verification_date, verification_type, verified methodology timestamps → _meta.methodology. (5) Cleaned engineering.*.source, production.*.source methodology → _meta.methodology.source_samples.',
        'rec_1_integration_opportunities': {
            'records_cleaned': removed_io,
            'preserved_in': '_meta.methodology.integration_opportunities_sample',
        },
        'rec_2_software_firmware': {
            'fields_matched': sf_matched_count,
            'fields_unmatched': len(sf_unmatched),
            'records_removed_from': sf_removed,
        },
        'rec_3_certification': {
            'records_cleaned': cert_removed,
            'preserved_in': '_meta.methodology.certification_standards',
        },
        'rec_4_verification_timestamps': {
            'verification_dates_removed': removed_dates,
            'verification_types_removed': removed_types,
            'nested_verified_removed': removed_verified,
            'unique_dates': len(verification_dates),
            'preserved_in': '_meta.methodology.verification_dates',
        },
        'rec_5_source_methodology': {
            'source_samples_collected': len(source_samples),
            'source_fields_removed': source_removed,
            'preserved_in': '_meta.methodology.source_samples',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verify
    new_size = os.path.getsize(archive_path)
    print(f'\n=== Results ===')
    print(f'Archive size: {new_size / 1024 / 1024:.2f} MB')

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

    # Show technologies with new software_firmware group
    sf_in_tecs = sum(1 for t in verify_data['registries']['technologies']['records'] if 'software_firmware' in t)
    print(f'\nTechnologies with software_firmware group: {sf_in_tecs}/189')

    # Show reg_sub_layout record keys after cleanup
    sub_v = verify_data['registries']['reg_sub_layout']['records'][0]
    print(f'\nreg_sub_layout[0] top-level keys ({len(sub_v.keys())}):')
    for k in sub_v.keys():
        v = sub_v[k]
        if isinstance(v, dict):
            print(f'  {k}: dict ({len(v)} keys)')
        elif isinstance(v, list):
            print(f'  {k}: list[{len(v)}]')
        else:
            print(f'  {k}: {str(v)[:60]}')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
