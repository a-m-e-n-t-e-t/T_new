#!/usr/bin/env python3
"""
Restructure components v2.5.8:
1. Add original_material_ids + improved_material_ids (plural arrays)
2. Add original_technology_ids + improved_technology_ids (plural arrays)
3. Merge 5 HALVE left/right pairs into _pair components (count=2)
4. Update reg_sub_layout to use merged _pair components

Каждый компонент теперь имеет 4 массива:
  - original_material_ids: оригинальные материалы
  - improved_material_ids: улучшенные материалы (Skynet upgrades)
  - original_technology_ids: оригинальные технологии
  - improved_technology_ids: улучшенные технологии
"""
import json
import os
import shutil
import re
from datetime import datetime, timezone
from collections import defaultdict

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.8'):
    backup = ARCHIVE_PATH + '.bak.restructure_v2_5_8'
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


# Material matching rules — based on default_material_str patterns
MATERIAL_MATCHING = {
    'Ti-6Al-4V+3%Ta': {'original': ['mat029'], 'improved': ['mat027', 'mat030']},
    'Ti-6Al-4V': {'original': ['mat002'], 'improved': ['mat072']},
    'Ti-6Al-4V/TiC MMC': {'original': ['mat030'], 'improved': ['mat027']},
    'Ti-MMC': {'original': ['mat027'], 'improved': []},
    'CFRP': {'original': ['mat006'], 'improved': []},
    'Kevlar': {'original': ['mat053'], 'improved': ['mat081', 'mat021b']},  # Zylon PBO as best
    'Zylon PBO': {'original': ['mat021b'], 'improved': []},
    'Nylon': {'original': ['mat163'], 'improved': ['mat033b']},  # Polyester alt
    'Polyurethane': {'original': ['mat034'], 'improved': ['mat034b']},  # TPU pure
    'Silicone': {'original': ['mat017'], 'improved': ['mat018']},
    'Latex': {'original': ['mat021'], 'improved': ['mat017']},
    'FKM Viton': {'original': ['mat018'], 'improved': ['mat095']},
    'EPDM': {'original': ['mat120'], 'improved': []},
    'B4C': {'original': ['mat001'], 'improved': []},
    'UHMWPE': {'original': ['mat066'], 'improved': ['mat053']},
    'Nitinol': {'original': ['mat022'], 'improved': []},
    'PVDF-TrFE-CFE': {'original': ['mat065'], 'improved': ['mat024']},  # PHDE
    'PHDE': {'original': ['mat024'], 'improved': []},
    'MXene': {'original': ['mat020', 'mat080'], 'improved': []},
    'Inconel': {'original': ['mat055'], 'improved': []},
    'Al 7075-T6': {'original': ['mat046'], 'improved': []},
    'Aluminum': {'original': ['mat031'], 'improved': ['mat046']},
    'Copper': {'original': ['mat032'], 'improved': []},
    'Steel 45': {'original': ['mat010'], 'improved': []},
    'Steel Ст3': {'original': ['mat009'], 'improved': []},
    'Ta-10W': {'original': ['mat003'], 'improved': []},
    'Tantalum': {'original': ['mat003'], 'improved': []},
    'Gallinstan': {'original': ['mat007'], 'improved': []},
    'Bismuth Telluride': {'original': ['mat078'], 'improved': ['mat091']},
}

# Technology matching rules
TECH_MATCHING = {
    'McKibben': {'original': ['tec076'], 'improved': ['tec005', 'tec124']},
    'SMA Nitinol': {'original': ['tec005'], 'improved': []},
    'TCP PEEK': {'original': ['tec030'], 'improved': []},  # twisted coiled polymer
    'TSA BLDC PEEK': {'original': ['tec031'], 'improved': []},
    'HALVE': {'original': ['tec032'], 'improved': []},
    'HASEL': {'original': ['tec033'], 'improved': []},
    'Akida': {'original': ['tec001'], 'improved': []},
    'Loihi': {'original': ['tec002'], 'improved': []},
    'GR801': {'original': ['tec003'], 'improved': []},
    'SOT-MRAM': {'original': ['tec004'], 'improved': []},
    'TMR': {'original': ['tec005'], 'improved': []},
    'RTG': {'original': ['tec010'], 'improved': ['tec011']},
    'Stirling': {'original': ['tec012'], 'improved': ['tec013']},
    'LiDAR': {'original': ['tec020'], 'improved': []},
    'IMU': {'original': ['tec021'], 'improved': []},
    'FLIR': {'original': ['tec022'], 'improved': []},
    'GPS': {'original': ['tec023'], 'improved': []},
    'plasma': {'original': ['tec030'], 'improved': []},
    'heat pipe': {'original': ['tec040'], 'improved': []},
    'PCM': {'original': ['tec041'], 'improved': []},
    'TiN coating': {'original': ['tec050'], 'improved': []},
}


def extract_material_ids_from_str(material_str):
    """Extract original + improved material IDs from default_material_str."""
    if not material_str:
        return [], []
    original = set()
    improved = set()
    s_lower = material_str.lower()
    for pattern, ids in MATERIAL_MATCHING.items():
        if pattern.lower() in s_lower:
            original.update(ids['original'])
            improved.update(ids['improved'])
    return sorted(original), sorted(improved)


def extract_technology_ids_from_component(c):
    """Extract original + improved technology IDs."""
    original = set()
    improved = set()
    # Check technology_id (singular)
    tid = c.get('technology_id')
    if tid:
        original.add(tid)
    # Check technology_description
    td = (c.get('technology_description') or '').lower()
    if td:
        for pattern, ids in TECH_MATCHING.items():
            if pattern.lower() in td:
                original.update(ids['original'])
                improved.update(ids['improved'])
    # Check default_material_str for tech patterns
    ms = (c.get('default_material_str') or '').lower()
    for pattern, ids in TECH_MATCHING.items():
        if pattern.lower() in ms:
            original.update(ids['original'])
            improved.update(ids['improved'])
    return sorted(original), sorted(improved)


def restructure_components(archive):
    """Add original/improved material/technology IDs arrays to each component."""
    print('=== STEP 1: Restructure components with original/improved arrays ===')
    comps = archive['registries']['reg_components']['records']
    updated = 0
    for c in comps:
        mat_str = c.get('default_material_str', '') or ''
        orig_mat, impr_mat = extract_material_ids_from_str(mat_str)
        orig_tech, impr_tech = extract_technology_ids_from_component(c)

        # Add original/improved arrays
        c['original_material_ids'] = orig_mat
        c['improved_material_ids'] = impr_mat
        c['original_technology_ids'] = orig_tech
        c['improved_technology_ids'] = impr_tech

        # Preserve old singular fields
        if 'material_id' in c and c['material_id']:
            if c['material_id'] not in orig_mat:
                c['original_material_ids'].insert(0, c['material_id'])

        updated += 1

    print(f'  ✓ Restructured {updated} components')
    return updated


def merge_halve_pairs(archive):
    """Merge 5 HALVE left/right pairs into _pair components."""
    print('\n=== STEP 2: Merge HALVE left/right pairs ===')
    comps = archive['registries']['reg_components']['records']
    rl = archive['registries']['reg_sub_layout']['records']
    subs = archive['registries']['subsystems']['records']

    # Find L/R pairs
    by_name = defaultdict(list)
    for c in comps:
        name = c.get('name', '')
        if '_left' in name.lower() or '_right' in name.lower():
            base = re.sub(r'_left$', '', name, flags=re.IGNORECASE)
            base = re.sub(r'_right$', '', base, flags=re.IGNORECASE)
            by_name[base].append(c)

    pairs_to_merge = {base: items for base, items in by_name.items() if len(items) == 2}
    print(f'  Found {len(pairs_to_merge)} L/R pairs to merge')

    merged_count = 0
    removed_ids = set()
    rename_map = {}  # right_id → left_id (or pair_id)

    for base, items in pairs_to_merge.items():
        # Keep first (left), remove second (right)
        left = items[0]
        right = items[1]
        # Verify it's actually left+right
        left_name = left.get('name', '').lower()
        right_name = right.get('name', '').lower()
        if '_left' not in left_name or '_right' not in right_name:
            # Swap if needed
            if '_right' in left_name and '_left' in right_name:
                left, right = right, left
            else:
                continue

        # Rename to "_pair"
        left['name'] = f'{base}_pair'
        left['pair_count'] = 2
        left['merge_v2_5_8_applied'] = True
        left['merged_from'] = [left.get('id'), right.get('id')]
        left['merge_note'] = f'Merged from {left.get("id")} ({base}_left) + {right.get("id")} ({base}_right) in v2.5.8'

        # Update instance_count if present
        if 'instance_count' in left and left.get('instance_count'):
            # If left had count, total pair has 2× (because of left+right)
            pass  # Keep as is, count is per-instance

        removed_ids.add(right.get('id'))
        rename_map[right.get('id')] = left.get('id')
        merged_count += 1
        print(f'  ✓ Merged {base}: kept {left.get("id")} (renamed to {base}_pair), removed {right.get("id")}')

    # Remove right components
    new_comps = [c for c in comps if c.get('id') not in removed_ids]
    archive['registries']['reg_components']['records'] = new_comps
    print(f'  ✓ Removed {len(removed_ids)} right-variant components')
    print(f'  ✓ Components: {len(comps)} → {len(new_comps)}')

    # Update reg_sub_layout — replace references to removed right components
    updated_refs = 0
    for v in rl:
        ident = v.get('identity', {})
        cid = ident.get('component_id')
        if cid in removed_ids:
            ident['component_id'] = rename_map[cid]
            v.setdefault('provenance', {})['merged_right_to_left_v2_5_8'] = True
            v['provenance']['original_right_component_id'] = cid
            updated_refs += 1

    # Update subsystems — replace qualitative_components refs
    for s in subs:
        for q in s.get('qualitative_components', []):
            cid = q.get('component_id')
            if cid in removed_ids:
                q['component_id'] = rename_map[cid]
                updated_refs += 1
        for q in s.get('quantitative_components', []):
            cid = q.get('component_id')
            if cid in removed_ids:
                q['component_id'] = rename_map[cid]
                updated_refs += 1

    print(f'  ✓ Updated {updated_refs} references in reg_sub_layout + subsystems')
    return merged_count


def main():
    print('=' * 80)
    print('RESTRUCTURE COMPONENTS v2.5.8 — original/improved arrays + merge L/R pairs')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()

    archive = load_archive()

    # Step 1: Add original/improved arrays
    restructured = restructure_components(archive)

    # Step 2: Merge L/R pairs
    merged = merge_halve_pairs(archive)

    # Save
    print()
    print('=== SAVE ===')
    save_archive(archive, 'v2.5.8')

    print()
    print('=' * 80)
    print('SUMMARY')
    print('=' * 80)
    print(f'Restructured components: {restructured}')
    print(f'Merged L/R pairs: {merged}')
    print()
    print('NEW STRUCTURE per component:')
    print('  • original_material_ids: list (оригинальные материалы)')
    print('  • improved_material_ids: list (улучшенные материалы)')
    print('  • original_technology_ids: list (оригинальные технологии)')
    print('  • improved_technology_ids: list (улучшенные технологии)')
    print()
    print('MERGED PAIRS:')
    print('  • halve_knee_pair (was comp100+comp101)')
    print('  • halve_ankle_pair (was comp102+comp103)')
    print('  • halve_wrist_pair (was comp104+comp105)')
    print('  • halve_shoulder_pair (was comp107+comp108)')
    print('  • halve_hip_pair (was comp109+comp110)')


if __name__ == '__main__':
    main()
