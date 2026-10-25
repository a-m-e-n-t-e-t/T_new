#!/usr/bin/env python3
"""
Improved matching for unmatched maintenance and supply_chain entries.

The 3 unmatched maintenance entries and 5 unmatched supply_chain entries need
better fuzzy matching. Also, some "maintenance" entries should match MATERIALS
(not technologies), since they describe material-level data (Ti-MMC, Ti-6Al-4V).

Strategy:
- For maintenance: try technology match, then material match
- For supply_chain: improve keyword extraction (strip suffixes like '2 SoC', 'Puck')
- Add maintenance group to materials if matched there
- Add supply_chain group to technologies if matched there
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def find_best_match(query_name, registry_by_name):
    """Find best match for query_name in registry_by_name (lowercase keys)."""
    query_lower = query_name.lower()
    # Strategy 1: exact match
    if query_lower in registry_by_name:
        return registry_by_name[query_lower]
    # Strategy 2: substring match
    for name_low, rec in registry_by_name.items():
        if query_lower in name_low or name_low in query_lower:
            return rec
    # Strategy 3: keyword match (filter out common suffixes/prefixes)
    stop_words = {'soC', 'SoC', 'Puck', 'modules', 'module', 'frame', '3-layer',
                  'ceramic', '2', '×5', '5'}
    keywords = [w for w in query_lower.split() if len(w) > 2 and w.lower() not in {s.lower() for s in stop_words}]
    if keywords:
        for name_low, rec in registry_by_name.items():
            if any(kw in name_low for kw in keywords):
                return rec
    # Strategy 4: first 2 words match
    words = query_lower.split()
    if len(words) >= 2:
        first_two = ' '.join(words[:2])
        for name_low, rec in registry_by_name.items():
            if first_two in name_low or name_low.startswith(words[0]):
                return rec
    return None


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    mats = regs['materials']['records']
    tecs = regs['technologies']['records']

    # Build name → record lookups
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

    # Get unmatched data from _meta.methodology
    meth = data.get('_meta', {}).get('methodology', {})
    unmatched_maintenance = meth.get('unmatched_maintenance_data', {})
    unmatched_supply = meth.get('unmatched_supply_chain_data', {})

    print(f'\nUnmatched maintenance: {len(unmatched_maintenance)}')
    print(f'Unmatched supply_chain: {len(unmatched_supply)}')

    # ========================================================================
    # Process unmatched maintenance — try materials first (since Ti-MMC, Ti-6Al-4V are materials)
    # ========================================================================
    print('\n=== Processing unmatched maintenance entries ===')
    maintenance_matched_to_tec = 0
    maintenance_matched_to_mat = 0
    maintenance_still_unmatched = {}

    for tech_name, info in unmatched_maintenance.items():
        m_data = info.get('maintenance_data', {})
        subsystem = info.get('subsystem')
        matched_rec = None
        matched_registry = None

        # First try technology match
        matched_rec = find_best_match(tech_name, tec_by_name)
        if matched_rec:
            matched_registry = 'technologies'
            maintenance_matched_to_tec += 1
        else:
            # Try material match (for Ti-MMC, Ti-6Al-4V)
            matched_rec = find_best_match(tech_name, mat_by_name)
            if matched_rec:
                matched_registry = 'materials'
                maintenance_matched_to_mat += 1

        if matched_rec:
            # Add maintenance group
            if 'maintenance' not in matched_rec:
                matched_rec['maintenance'] = {}
            matched_rec['maintenance']['MTBF_years'] = m_data.get('MTBF_years')
            matched_rec['maintenance']['maintenance_y'] = m_data.get('maintenance_y')
            matched_rec['maintenance']['type'] = m_data.get('type')
            matched_rec['maintenance']['source'] = m_data.get('source')
            matched_rec['maintenance']['subsystem'] = subsystem
            ident = matched_rec.get('identity', {})
            print(f'  ✓ {tech_name} → {matched_registry}/{ident.get("id")} ({ident.get("name")})')
        else:
            maintenance_still_unmatched[tech_name] = info
            print(f'  ✗ {tech_name} — still unmatched')

    # ========================================================================
    # Process unmatched supply_chain — try technologies and materials
    # ========================================================================
    print('\n=== Processing unmatched supply_chain entries ===')
    supply_matched_to_tec = 0
    supply_matched_to_mat = 0
    supply_still_unmatched = {}

    for mat_name, sc_data in unmatched_supply.items():
        matched_rec = None
        matched_registry = None

        # Try material match first
        matched_rec = find_best_match(mat_name, mat_by_name)
        if matched_rec:
            matched_registry = 'materials'
            supply_matched_to_mat += 1
        else:
            # Try technology match
            matched_rec = find_best_match(mat_name, tec_by_name)
            if matched_rec:
                matched_registry = 'technologies'
                supply_matched_to_tec += 1

        if matched_rec:
            # Add supply_chain group
            if 'supply_chain' not in matched_rec:
                matched_rec['supply_chain'] = {}
            for k, v in sc_data.items():
                if k not in matched_rec['supply_chain']:
                    matched_rec['supply_chain'][k] = v
            ident = matched_rec.get('identity', {})
            print(f'  ✓ {mat_name} → {matched_registry}/{ident.get("id")} ({ident.get("name")})')
        else:
            supply_still_unmatched[mat_name] = sc_data
            print(f'  ✗ {mat_name} — still unmatched')

    # Update _meta.methodology with remaining unmatched
    meth['unmatched_maintenance_data'] = maintenance_still_unmatched
    meth['unmatched_maintenance_count'] = len(maintenance_still_unmatched)
    meth['unmatched_supply_chain_data'] = supply_still_unmatched
    meth['unmatched_supply_chain_count'] = len(supply_still_unmatched)

    print()
    print('=== Summary ===')
    print(f'Maintenance matched to technologies: {maintenance_matched_to_tec}')
    print(f'Maintenance matched to materials: {maintenance_matched_to_mat}')
    print(f'Maintenance still unmatched: {len(maintenance_still_unmatched)}')
    print(f'Supply_chain matched to materials: {supply_matched_to_mat}')
    print(f'Supply_chain matched to technologies: {supply_matched_to_tec}')
    print(f'Supply_chain still unmatched: {len(supply_still_unmatched)}')

    # Add migration history
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'improve_unmatched_matching',
        'description': f'Improved fuzzy matching for unmatched maintenance ({len(unmatched_maintenance)} entries) and supply_chain ({len(unmatched_supply)} entries). Added cross-registry matching (maintenance can match to materials, supply_chain can match to technologies).',
        'maintenance_matched_to_technologies': maintenance_matched_to_tec,
        'maintenance_matched_to_materials': maintenance_matched_to_mat,
        'maintenance_still_unmatched': len(maintenance_still_unmatched),
        'supply_chain_matched_to_materials': supply_matched_to_mat,
        'supply_chain_matched_to_technologies': supply_matched_to_tec,
        'supply_chain_still_unmatched': len(supply_still_unmatched),
        'matching_strategies': [
            'Strategy 1: exact match',
            'Strategy 2: substring match',
            'Strategy 3: keyword match (filtered stop words: SoC, Puck, modules, frame, 3-layer, ceramic, 2, ×5)',
            'Strategy 4: first 2 words match',
            'NEW: cross-registry matching (maintenance can match materials, supply_chain can match technologies)',
        ],
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verify
    import os
    print(f'\nArchive size: {os.path.getsize(archive_path)/1024/1024:.2f} MB')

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

    # Show technologies/materials counts with new groups
    tec_with_maint = sum(1 for t in verify_data['registries']['technologies']['records'] if 'maintenance' in t)
    mat_with_maint = sum(1 for m in verify_data['registries']['materials']['records'] if 'maintenance' in m)
    mat_with_sc = sum(1 for m in verify_data['registries']['materials']['records'] if 'supply_chain' in m)
    tec_with_sc = sum(1 for t in verify_data['registries']['technologies']['records'] if 'supply_chain' in t)
    print(f'\nTechnologies with maintenance group: {tec_with_maint}/189')
    print(f'Materials with maintenance group: {mat_with_maint}/122 (NEW)')
    print(f'Materials with supply_chain group: {mat_with_sc}/122')
    print(f'Technologies with supply_chain group: {tec_with_sc}/189 (NEW)')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
