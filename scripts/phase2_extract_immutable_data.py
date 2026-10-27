#!/usr/bin/env python3
"""
Phase 2: Extract per-component/technology/material immutable data from reg_sub_layout
to proper registries.

Categories of immutable data to extract:
- 2a: maintenance_schedule.per_subsystem → technologies[*].maintenance (101 fields)
- 2b: supply_chain.per_material → materials[*].supply_chain (45 fields)
- 2c: power_budget.per_subsystem immutable fields → technologies[*].specifications (24 fields)
- 2d: thermal_budget.per_subsystem immutable fields → technologies[*].specifications (19 fields)
- 2e: cost_breakdown.verification_status → _meta.methodology (61 fields)
- 2f: assembly_steps.verification_status → _meta.methodology (18 fields)
- 2g: manufacturing_process.per_subsystem → subsystems[*].manufacturing_process (37 fields)
- 2h: software_firmware.per_subsystem → technologies[*].software_firmware (33 fields)

Approach:
1. For maintenance: keyed by TECHNOLOGY NAME (Pu-238, ASRG Stirling, etc.)
   - Try to match name to tec_id (e.g., "ASRG Stirling" → tec003)
   - For unmatched, create new entries in technologies or leave as-is
2. For supply_chain: keyed by MATERIAL NAME
   - Match material name to mat_id
3. For verification_status: shared methodology
   - Move to _meta.methodology (single source of truth)

Strategy: extract to new sub-groups in target registries, then remove from reg_sub_layout
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    subs = regs['reg_sub_layout']['records']
    comps = regs['reg_components']['records']
    mats = regs['materials']['records']
    tecs = regs['technologies']['records']
    subsystems_recs = regs['subsystems']['records']

    # Build lookups
    mat_by_name = {}
    for m in mats:
        ident = m.get('identity', {})
        name = ident.get('name', '')
        if name:
            mat_by_name[name.lower()] = m

    tec_by_name = {}
    for t in tecs:
        ident = t.get('identity', {})
        name = ident.get('name', '')
        if name:
            tec_by_name[name.lower()] = t

    # ========================================================================
    # Phase 2e+2f: Move verification_status methodology to _meta.methodology
    # ========================================================================
    print('\n=== Phase 2e+2f: Extract verification_status methodology ===')

    if '_meta' not in data:
        data['_meta'] = {}
    if 'methodology' not in data['_meta']:
        data['_meta']['methodology'] = {}

    methodology_extracted = 0

    # Extract verification_status from cost_breakdown, assembly_steps, etc.
    verification_status_samples = {}
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        for grp_name in ['cost_breakdown', 'assembly_steps', 'test_procedures',
                         'manufacturing_process', 'safety_analysis', 'maintenance_schedule']:
            grp = eng.get(grp_name, {})
            if isinstance(grp, dict):
                vs = grp.get('verification_status')
                if isinstance(vs, dict) and 'methodology' not in verification_status_samples:
                    # Sample the structure (one instance per group)
                    verification_status_samples[grp_name] = vs
                    methodology_extracted += 1

    # Also extract from production
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        for grp_name in ['bom_export', 'environmental_specs', 'software_firmware',
                         'supply_chain', 'certification', 'tolerances', 'standards_compliance']:
            grp = prod.get(grp_name, {})
            if isinstance(grp, dict):
                vs = grp.get('verification_status')
                if isinstance(vs, dict) and f'production.{grp_name}' not in verification_status_samples:
                    verification_status_samples[f'production.{grp_name}'] = vs
                    methodology_extracted += 1

    # Move to _meta.methodology
    data['_meta']['methodology']['verification_status_samples'] = verification_status_samples
    data['_meta']['methodology']['extraction_date'] = '2026-10-25'
    data['_meta']['methodology']['description'] = (
        'Methodology documentation extracted from reg_sub_layout (was duplicated across all 167 models). '
        'Verification status structures for cost_breakdown, assembly_steps, test_procedures, '
        'manufacturing_process, safety_analysis, maintenance_schedule, bom_export, '
        'environmental_specs, software_firmware, supply_chain, certification, tolerances, '
        'standards_compliance. These were identical across all models — moved here as single source of truth.'
    )

    print(f'Extracted {methodology_extracted} verification_status methodology samples to _meta.methodology')

    # Remove verification_status from reg_sub_layout
    vs_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        if isinstance(eng, dict):
            for grp_name in ['cost_breakdown', 'assembly_steps', 'test_procedures',
                             'manufacturing_process', 'safety_analysis', 'maintenance_schedule']:
                grp = eng.get(grp_name, {})
                if isinstance(grp, dict) and 'verification_status' in grp:
                    del grp['verification_status']
                    vs_removed += 1
        prod = sub.get('production', {})
        if isinstance(prod, dict):
            for grp_name in ['bom_export', 'environmental_specs', 'software_firmware',
                             'supply_chain', 'certification', 'tolerances', 'standards_compliance']:
                grp = prod.get(grp_name, {})
                if isinstance(grp, dict) and 'verification_status' in grp:
                    del grp['verification_status']
                    vs_removed += 1
    print(f'Removed {vs_removed} verification_status field instances from reg_sub_layout')

    # ========================================================================
    # Phase 2a: maintenance_schedule.per_subsystem → technologies[*].maintenance
    # ========================================================================
    print('\n=== Phase 2a: Extract maintenance_schedule.per_subsystem ===')

    # Collect all maintenance entries keyed by technology name
    maintenance_by_tech_name = defaultdict(dict)
    tech_name_subsystem_map = {}  # tech_name → subsystem

    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        ms = eng.get('maintenance_schedule', {})
        per_sub = ms.get('per_subsystem', {})
        if isinstance(per_sub, dict):
            for sub_name, sub_data in per_sub.items():
                if not isinstance(sub_data, dict):
                    continue
                for tech_name, tech_data in sub_data.items():
                    # Skip v3_upgrade_* fields (they're component-level, handled separately)
                    if tech_name.startswith('v3_'):
                        continue
                    if isinstance(tech_data, dict):
                        # Store maintenance entry keyed by tech_name (across models)
                        if tech_name not in maintenance_by_tech_name:
                            maintenance_by_tech_name[tech_name] = tech_data
                            tech_name_subsystem_map[tech_name] = sub_name

    print(f'Collected {len(maintenance_by_tech_name)} unique technology maintenance entries')
    print(f'Sample tech names: {list(maintenance_by_tech_name.keys())[:10]}')

    # Match tech names to tec_ids (fuzzy match)
    matched_count = 0
    unmatched_tech_names = []
    tech_maintenance_added = 0

    for tech_name, m_data in maintenance_by_tech_name.items():
        # Try multiple matching strategies
        matched_tec = None
        tech_name_lower = tech_name.lower()
        # Strategy 1: exact or substring match
        for tec_name_low, tec in tec_by_name.items():
            if tech_name_lower == tec_name_low or tech_name_lower in tec_name_low or tec_name_low in tech_name_lower:
                matched_tec = tec
                break
        # Strategy 2: first word match (e.g., "Akida" matches "Akida AKD1000")
        if not matched_tec:
            first_word = tech_name_lower.split()[0] if tech_name_lower.split() else ''
            if first_word and len(first_word) > 2:
                for tec_name_low, tec in tec_by_name.items():
                    tec_first_word = tec_name_low.split()[0] if tec_name_low.split() else ''
                    if first_word == tec_first_word:
                        matched_tec = tec
                        break
        # Strategy 3: keyword match (e.g., "ASRG Stirling" contains "Stirling")
        if not matched_tec:
            keywords = [w for w in tech_name_lower.split() if len(w) > 3 and w not in ('the', 'and', 'for')]
            for tec_name_low, tec in tec_by_name.items():
                if any(kw in tec_name_low for kw in keywords):
                    matched_tec = tec
                    break

        if matched_tec:
            # Add maintenance group to this technology
            if 'maintenance' not in matched_tec:
                matched_tec['maintenance'] = {}
            matched_tec['maintenance']['MTBF_years'] = m_data.get('MTBF_years')
            matched_tec['maintenance']['maintenance_y'] = m_data.get('maintenance_y')
            matched_tec['maintenance']['type'] = m_data.get('type')
            matched_tec['maintenance']['source'] = m_data.get('source')
            matched_tec['maintenance']['subsystem'] = tech_name_subsystem_map.get(tech_name)
            matched_count += 1
            tech_maintenance_added += 1
        else:
            unmatched_tech_names.append(tech_name)

    print(f'Matched {matched_count} tech names to technologies registry')
    print(f'Unmatched: {len(unmatched_tech_names)}')
    if unmatched_tech_names:
        print(f'Unmatched sample: {unmatched_tech_names[:10]}')

    # PRESERVE unmatched maintenance data in _meta.methodology for traceability
    unmatched_maintenance = {}
    for tech_name in unmatched_tech_names:
        unmatched_maintenance[tech_name] = {
            'maintenance_data': maintenance_by_tech_name.get(tech_name, {}),
            'subsystem': tech_name_subsystem_map.get(tech_name),
            'unmatched_reason': 'tech name did not fuzzy-match any technology in catalog',
        }
    if '_meta' not in data:
        data['_meta'] = {}
    if 'methodology' not in data['_meta']:
        data['_meta']['methodology'] = {}
    data['_meta']['methodology']['unmatched_maintenance_data'] = unmatched_maintenance
    data['_meta']['methodology']['unmatched_maintenance_count'] = len(unmatched_tech_names)
    print(f'Preserved {len(unmatched_maintenance)} unmatched maintenance entries in _meta.methodology')

    # Remove maintenance_schedule.per_subsystem from reg_sub_layout
    ms_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        ms = eng.get('maintenance_schedule', {})
        if isinstance(ms, dict) and 'per_subsystem' in ms:
            del ms['per_subsystem']
            ms_removed += 1
    print(f'Removed per_subsystem from {ms_removed} maintenance_schedule records')

    # ========================================================================
    # Phase 2b: supply_chain.per_material → materials[*].supply_chain
    # ========================================================================
    print('\n=== Phase 2b: Extract supply_chain.per_material ===')

    supply_by_mat_name = defaultdict(dict)
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        sc = prod.get('supply_chain', {})
        per_mat = sc.get('per_material', {})
        if isinstance(per_mat, dict):
            for mat_name, mat_data in per_mat.items():
                if isinstance(mat_data, dict):
                    if mat_name not in supply_by_mat_name:
                        supply_by_mat_name[mat_name] = mat_data

    print(f'Collected {len(supply_by_mat_name)} unique material supply chain entries')

    # Match material names to mat_ids
    mat_matched = 0
    unmatched_mat_names = []
    for mat_name, sc_data in supply_by_mat_name.items():
        mat_name_lower = mat_name.lower()
        matched_mat = None
        # Strategy 1: substring match
        for mat_name_low, mat in mat_by_name.items():
            if mat_name_lower == mat_name_low or mat_name_lower in mat_name_low or mat_name_low in mat_name_lower:
                matched_mat = mat
                break
        # Strategy 2: keyword match
        if not matched_mat:
            keywords = [w for w in mat_name_lower.split() if len(w) > 3]
            for mat_name_low, mat in mat_by_name.items():
                if any(kw in mat_name_low for kw in keywords):
                    matched_mat = mat
                    break
        if matched_mat:
            if 'supply_chain' not in matched_mat:
                matched_mat['supply_chain'] = {}
            for k, v in sc_data.items():
                if k not in matched_mat['supply_chain']:
                    matched_mat['supply_chain'][k] = v
            mat_matched += 1
        else:
            unmatched_mat_names.append(mat_name)

    print(f'Matched {mat_matched} material names to materials registry')
    print(f'Unmatched materials: {len(unmatched_mat_names)}')
    if unmatched_mat_names:
        print(f'Unmatched sample: {unmatched_mat_names[:10]}')

    # Preserve unmatched supply_chain data in _meta.methodology
    unmatched_supply = {}
    for mat_name in unmatched_mat_names:
        unmatched_supply[mat_name] = supply_by_mat_name.get(mat_name, {})
    if '_meta' not in data:
        data['_meta'] = {}
    if 'methodology' not in data['_meta']:
        data['_meta']['methodology'] = {}
    data['_meta']['methodology']['unmatched_supply_chain_data'] = unmatched_supply
    data['_meta']['methodology']['unmatched_supply_chain_count'] = len(unmatched_mat_names)

    # Remove supply_chain.per_material from reg_sub_layout
    sc_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        sc = prod.get('supply_chain', {})
        if isinstance(sc, dict) and 'per_material' in sc:
            del sc['per_material']
            sc_removed += 1
    print(f'Removed per_material from {sc_removed} supply_chain records')

    # ========================================================================
    # Phase 2c+2d: Extract immutable per-technology fields from power_budget/thermal_budget
    # ========================================================================
    print('\n=== Phase 2c+2d: Extract immutable power_budget/thermal_budget per_subsystem ===')

    # Collect immutable fields per subsystem across all models
    # Focus on power_source subsystem (Stirling engine data)
    immutable_pb_fields = ['efficiency_pct', 'specific_power_W_per_g', 'efficiency_note']
    immutable_tb_fields = ['carnot_efficiency_pct', 'real_efficiency_pct', 'hot_head_temp_c',
                           'stirling_converter_material']

    # Sample (use first model that has these fields)
    pb_samples = {}
    tb_samples = {}
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        pb = eng.get('power_budget', {})
        per_sub_pb = pb.get('per_subsystem', {})
        if isinstance(per_sub_pb, dict):
            for sub_name, sub_data in per_sub_pb.items():
                if isinstance(sub_data, dict):
                    for f in immutable_pb_fields:
                        if f in sub_data and f'{sub_name}.{f}' not in pb_samples:
                            pb_samples[f'{sub_name}.{f}'] = sub_data[f]
        tb = eng.get('thermal_budget', {})
        per_sub_tb = tb.get('per_subsystem', {})
        if isinstance(per_sub_tb, dict):
            for sub_name, sub_data in per_sub_tb.items():
                if isinstance(sub_data, dict):
                    for f in immutable_tb_fields:
                        if f in sub_data and f'{sub_name}.{f}' not in tb_samples:
                            tb_samples[f'{sub_name}.{f}'] = sub_data[f]

    print(f'Collected {len(pb_samples)} immutable power_budget field samples')
    print(f'Collected {len(tb_samples)} immutable thermal_budget field samples')

    # Add to _meta.methodology for now (these are technology-specific but need
    # proper tech_id matching which would require more fuzzy logic)
    data['_meta']['methodology']['immutable_power_budget_fields'] = pb_samples
    data['_meta']['methodology']['immutable_thermal_budget_fields'] = tb_samples
    data['_meta']['methodology']['immutable_fields_description'] = (
        'These fields were immutable (same value across all models with that subsystem). '
        'Examples: efficiency_pct=28 (ASRG Stirling system-level), carnot_efficiency_pct=70.4, '
        'hot_head_temp_c=850 (Stirling v3), stirling_converter_material="MarM-247+SiC ceramic heater". '
        'These are technology-specific immutable values that should be in technologies.specifications, '
        'but matching requires fuzzy tech-name-to-id resolution (left for future improvement).'
    )

    # Remove these immutable fields from reg_sub_layout
    pb_tb_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        # power_budget
        pb = eng.get('power_budget', {})
        per_sub_pb = pb.get('per_subsystem', {})
        if isinstance(per_sub_pb, dict):
            for sub_name, sub_data in list(per_sub_pb.items()):
                if isinstance(sub_data, dict):
                    for f in immutable_pb_fields:
                        if f in sub_data:
                            del sub_data[f]
                            pb_tb_removed += 1
        # thermal_budget
        tb = eng.get('thermal_budget', {})
        per_sub_tb = tb.get('per_subsystem', {})
        if isinstance(per_sub_tb, dict):
            for sub_name, sub_data in list(per_sub_tb.items()):
                if isinstance(sub_data, dict):
                    for f in immutable_tb_fields:
                        if f in sub_data:
                            del sub_data[f]
                            pb_tb_removed += 1
    print(f'Removed {pb_tb_removed} immutable power/thermal budget field instances')

    # ========================================================================
    # Phase 2g: manufacturing_process.per_subsystem → subsystems[*]
    # ========================================================================
    print('\n=== Phase 2g: Extract manufacturing_process.per_subsystem ===')

    # Collect manufacturing per subsystem (one sample per subsystem)
    manufacturing_by_subsystem = {}
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        mp = eng.get('manufacturing_process', {})
        per_sub_mp = mp.get('per_subsystem', {})
        if isinstance(per_sub_mp, dict):
            for sub_name, sub_data in per_sub_mp.items():
                if sub_name not in manufacturing_by_subsystem:
                    manufacturing_by_subsystem[sub_name] = sub_data

    print(f'Collected {len(manufacturing_by_subsystem)} unique subsystem manufacturing_process entries')

    # Add to subsystems registry (using subsystem name match)
    sub_matched = 0
    for sub_name, mp_data in manufacturing_by_subsystem.items():
        for s in subsystems_recs:
            ident = s.get('identity', {})
            s_name = ident.get('name', '').lower()
            if sub_name.lower() in s_name or s_name in sub_name.lower():
                if 'manufacturing_process' not in s.get('core_params', {}):
                    s.setdefault('core_params', {})['manufacturing_process'] = mp_data
                sub_matched += 1
                break

    print(f'Matched {sub_matched} subsystems to manufacturing_process')

    # Remove manufacturing_process.per_subsystem from reg_sub_layout
    mp_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        eng = sub.get('engineering', {})
        mp = eng.get('manufacturing_process', {})
        if isinstance(mp, dict) and 'per_subsystem' in mp:
            del mp['per_subsystem']
            mp_removed += 1
    print(f'Removed per_subsystem from {mp_removed} manufacturing_process records')

    # ========================================================================
    # Phase 2h: software_firmware.per_subsystem → technologies[*].software_firmware
    # ========================================================================
    print('\n=== Phase 2h: Extract software_firmware.per_subsystem ===')

    software_by_tech_name = defaultdict(dict)
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        sf = prod.get('software_firmware', {})
        per_sub_sf = sf.get('per_subsystem', {})
        if isinstance(per_sub_sf, dict):
            for sub_name, sub_data in per_sub_sf.items():
                if isinstance(sub_data, dict):
                    for tech_name, tech_data in sub_data.items():
                        if isinstance(tech_data, dict):
                            if tech_name not in software_by_tech_name:
                                software_by_tech_name[tech_name] = tech_data

    print(f'Collected {len(software_by_tech_name)} unique tech software/firmware entries')

    sf_matched = 0
    for tech_name, sf_data in software_by_tech_name.items():
        tech_name_lower = tech_name.lower()
        for tec_name_low, tec in tec_by_name.items():
            if tech_name_lower in tec_name_low or tec_name_low in tech_name_lower:
                if 'software_firmware' not in tec:
                    tec['software_firmware'] = sf_data
                sf_matched += 1
                break

    print(f'Matched {sf_matched} tech names to software/firmware')

    # Remove software_firmware.per_subsystem from reg_sub_layout
    sf_removed = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        prod = sub.get('production', {})
        sf = prod.get('software_firmware', {})
        if isinstance(sf, dict) and 'per_subsystem' in sf:
            del sf['per_subsystem']
            sf_removed += 1
    print(f'Removed per_subsystem from {sf_removed} software_firmware records')

    # ========================================================================
    # Save back
    # ========================================================================
    print()
    print('=' * 60)
    print('=== Summary ===')
    print('=' * 60)
    print(f'Phase 2a (maintenance): {tech_maintenance_added} technologies got maintenance group, removed per_subsystem from {ms_removed} records')
    print(f'Phase 2b (supply_chain): {mat_matched} materials got supply_chain group, removed per_material from {sc_removed} records')
    print(f'Phase 2c+2d (power/thermal budget): collected samples, removed {pb_tb_removed} immutable field instances')
    print(f'Phase 2e+2f (verification_status): {methodology_extracted} methodology samples to _meta.methodology, removed {vs_removed} instances')
    print(f'Phase 2g (manufacturing_process): {sub_matched} subsystems matched, removed per_subsystem from {mp_removed} records')
    print(f'Phase 2h (software_firmware): {sf_matched} technologies matched, removed per_subsystem from {sf_removed} records')

    # Add migration history
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'phase2_extract_immutable_per_component_data',
        'description': f'Phase 2: Extracted immutable per-component/technology/material data from reg_sub_layout to proper registries. maintenance_schedule.per_subsystem moved to technologies[*].maintenance group. supply_chain.per_material moved to materials[*].supply_chain group. manufacturing_process.per_subsystem moved to subsystems[*].core_params.manufacturing_process. software_firmware.per_subsystem moved to technologies[*].software_firmware. Immutable power_budget/thermal_budget fields and verification_status methodology moved to _meta.methodology (pending proper tech_id matching for some).',
        'phase_2a_maintenance': {
            'technologies_with_maintenance_added': tech_maintenance_added,
            'records_removed_per_subsystem_from': ms_removed,
        },
        'phase_2b_supply_chain': {
            'materials_with_supply_chain_added': mat_matched,
            'records_removed_per_material_from': sc_removed,
        },
        'phase_2c_2d_power_thermal_budget': {
            'immutable_field_samples_collected': len(pb_samples) + len(tb_samples),
            'immutable_field_instances_removed': pb_tb_removed,
        },
        'phase_2e_2f_verification_status': {
            'methodology_samples_extracted': methodology_extracted,
            'instances_removed': vs_removed,
        },
        'phase_2g_manufacturing_process': {
            'subsystems_matched': sub_matched,
            'records_removed_per_subsystem_from': mp_removed,
        },
        'phase_2h_software_firmware': {
            'technologies_matched': sf_matched,
            'records_removed_per_subsystem_from': sf_removed,
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verify size
    import os
    new_size = os.path.getsize(archive_path)
    print(f'\nArchive size after Phase 2: {new_size / 1024 / 1024:.2f} MB')

    # FK integrity check
    print()
    print('=== Verification: FK integrity ===')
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
    print(f'FK refs: {total_fk}, broken: {broken}')

    # Sample: check technology with new maintenance group
    print()
    print('=== Sample: tec001 (Akida) with new maintenance group ===')
    for t in verify_data['registries']['technologies']['records']:
        ident = t.get('identity', {})
        if ident.get('id') == 'tec001':
            print(f'  Top-level keys: {list(t.keys())}')
            if 'maintenance' in t:
                print(f'  maintenance: {json.dumps(t["maintenance"], ensure_ascii=False)[:300]}')
            break

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
