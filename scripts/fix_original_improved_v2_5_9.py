#!/usr/bin/env python3
"""
Fix v2.5.9 — пересортировать original/improved materials/technologies.

Пользователь уточнил:
  original = РЕАЛЬНО ИСПОЛЬЗУЕМЫЕ (прямо указаны в default_material_str)
  improved = улучшенные альтернативы (НЕ в default_material_str)

Например для comp061 (default_material_str = "Ti-6Al-4V+3%Ta inner braided Kevlar sleeve"):
  ДО (v2.5.8 — неправильно):
    original_material_ids: [mat002 Ti-6Al-4V, mat029 Ti-6Al-4V+3%Ta, mat053 Kevlar]
    improved_material_ids: [mat021b Zylon, mat027 Ti-MMC, mat030, mat072, mat081 Kevlar XP]

  ПОСЛЕ (v2.5.9 — правильно):
    original_material_ids: [mat029 Ti-6Al-4V+3%Ta, mat053 Kevlar]  ← ПРЯМО из str
    improved_material_ids: [mat002 Ti-6Al-4V, mat021b Zylon PBO, mat027 Ti-MMC,
                            mat030, mat072 SLM, mat081 Kevlar XP]  ← альтернативы
"""
import json
import os
import shutil
from datetime import datetime, timezone

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.9'):
    backup = ARCHIVE_PATH + '.bak.fix_v2_5_9'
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


# Materials that are EXACTLY mentioned in default_material_str patterns
# (vs improved alternatives that are NOT in the string)
MATERIALS_IN_STR = {
    'Ti-6Al-4V+3%Ta': 'mat029',         # exact match → original
    'Ti-6Al-4V/TiC MMC': 'mat030',
    'Ti-6Al-4V+10% TiC': 'mat027',       # Ti-MMC explicit
    'Ti-MMC': 'mat027',
    'Ti-6Al-4V': 'mat002',               # only if exact (no +3%Ta modifier)
    'SLM Ti': 'mat072',
    'SLM Ti-6Al-4V': 'mat072',
    'CFRP': 'mat006',
    'CFRP Toray T1100G': 'mat006',
    'Kevlar XP': 'mat081',
    'Kevlar XP 600D': 'mat081',
    'Kevlar': 'mat053',
    'Zylon': 'mat021b',
    'Zylon PBO': 'mat021b',
    'PBO': 'mat021b',
    'Nylon': 'mat163',
    'Polyester': 'mat033b',
    'Polyurethane TPU': 'mat034b',
    'Polyurethane': 'mat034',             # PU+Kevlar composite (different from pure TPU)
    'Silicone': 'mat017',
    'Latex': 'mat021',
    'Viton': 'mat018',
    'FKM Viton': 'mat018',
    'EPDM': 'mat120',
    'Kalrez': 'mat132',
    'B4C': 'mat001',
    'UHMWPE': 'mat066',
    'Nitinol': 'mat022',
    'Ni-Ti': 'mat022',
    'PVDF-TrFE-CFE': 'mat065',
    'PHDE': 'mat024',
    'MXene': 'mat020',                    # Ti3C2Tx
    'Inconel': 'mat052',
    'Al 7075-T6': 'mat046',
    'Aluminum 7075': 'mat046',
    'Aluminum': 'mat031',
    'Al 6061': 'mat031',
    'Copper': 'mat032',
    'Steel 45': 'mat010',
    'Steel Ст3': 'mat009',
    'Ta-10W': 'mat003',
    'Tantalum': 'mat003',
    'Gallinstan': 'mat007',
    'Bismuth Telluride': 'mat078',
    'Bi2Te3': 'mat078',
    'WC-Co': 'mat068',
    'TaB2': 'mat014',
    'TiN': 'mat064',
    'TiC': 'mat063',
    'Boron Carbide': 'mat001',
    'B₄C': 'mat001',
    'LLZO': 'mat074',
    'Iridium': 'mat021',
    'CNT Fiber': 'mat026',
    'MgO Aerogel': 'mat076',
    'SACNT': 'mat077',
}

# Improved alternatives — materials that are BETTER versions of original
# These should go to improved_material_ids (NOT original)
IMPROVED_ALTERNATIVES = {
    'mat021b': 'Zylon PBO — 5.8 GPa, 1.6× stronger than Kevlar (best McKibben sleeve)',
    'mat027': 'Ti-MMC (Ti-6Al-4V + 10% TiC) — improves hardness vs mat029',
    'mat030': 'Ti-6Al-4V/TiC MMC — composite improvement',
    'mat072': 'SLM 3D-printed Ti-6Al-4V — complex geometry, post-HIP',
    'mat029': 'Ti-6Al-4V+3%Ta — improved Ti-6Al-4V (added tantalum)',
    'mat081': 'Kevlar XP 600D — fabric form, improved wear resistance',
    'mat018': 'FKM Viton — high-pressure/chem alternative to Silicone',
    'mat095': 'FKM Viton — pure fluoroelastomer',
    'mat132': 'Kalrez 7090 — extreme chem alternative',
    'mat120': 'EPDM — chem-resistant alternative',
    'mat033b': 'Polyester Braided Mesh — alternative to Nylon',
    'mat034b': 'Polyurethane TPU — pure (vs PU+Kevlar composite)',
    'mat024': 'PHDE (UCLA 2022) — dielectric elastomer improvement',
    'mat091': 'Bi2Te3 + Mg3Sb2 TEG cascade — improved thermoelectric',
}


def extract_original_from_str(material_str):
    """Extract materials DIRECTLY mentioned in default_material_str."""
    if not material_str:
        return []
    s = material_str
    s_lower = s.lower()
    found = set()
    # Check patterns (longest first to avoid partial matches)
    sorted_patterns = sorted(MATERIALS_IN_STR.keys(), key=len, reverse=True)
    for pattern in sorted_patterns:
        # Skip if already found (avoid duplicate Zylon PBO + Zylon)
        if pattern in s and MATERIALS_IN_STR[pattern] not in found:
            # Special case: "Ti-6Al-4V" should not match "Ti-6Al-4V+3%Ta"
            if pattern == 'Ti-6Al-4V':
                # Only match if not preceded by '+3%Ta' or '+Ta' or '/TiC'
                idx = s.find('Ti-6Al-4V')
                if idx >= 0:
                    # Check what comes after
                    after = s[idx + len('Ti-6Al-4V'):]
                    if after.startswith('+3%Ta') or after.startswith('/TiC') or after.startswith('+10%'):
                        continue  # skip, it's actually Ti-6Al-4V+3%Ta
            found.add(MATERIALS_IN_STR[pattern])
    return sorted(found)


def extract_improved_alternatives(original_ids):
    """Generate improved alternatives — better versions of original materials."""
    improved = set()
    # For Ti-based originals, add improved Ti variants
    if any(mid in ['mat002', 'mat029', 'mat027', 'mat030', 'mat072'] for mid in original_ids):
        for improved_id in ['mat029', 'mat027', 'mat030', 'mat072']:
            if improved_id not in original_ids:
                improved.add(improved_id)
    # For Kevlar originals, add improved Kevlar variants + Zylon PBO
    if 'mat053' in original_ids or 'mat081' in original_ids:
        for improved_id in ['mat081', 'mat021b']:
            if improved_id not in original_ids:
                improved.add(improved_id)
    # For Nylon originals, add Polyester alternative
    if 'mat163' in original_ids:
        improved.add('mat033b')
    # For Latex originals, add Silicone alternative
    if 'mat021' in original_ids:
        improved.add('mat017')
        improved.add('mat018')
    # For Silicone originals, add Viton alternative
    if 'mat017' in original_ids:
        improved.add('mat018')
        improved.add('mat120')
    # For Nitinol originals, no improved alternative in archive
    # For PVDF originals, add PHDE
    if 'mat065' in original_ids:
        improved.add('mat024')
    return sorted(improved)


def fix_components(archive):
    """Fix original/improved material_ids arrays."""
    print('=== Fixing original/improved material_ids arrays ===')
    comps = archive['registries']['reg_components']['records']

    fixed = 0
    for c in comps:
        mat_str = c.get('default_material_str', '') or ''

        # NEW LOGIC:
        # original = materials DIRECTLY mentioned in default_material_str
        new_original = extract_original_from_str(mat_str)
        # improved = alternatives (better versions of originals)
        new_improved = extract_improved_alternatives(new_original)

        # Preserve old values for reference
        old_original = c.get('original_material_ids', [])
        old_improved = c.get('improved_material_ids', [])

        c['original_material_ids'] = new_original
        c['improved_material_ids'] = new_improved
        c['pre_v2_5_9_original'] = old_original
        c['pre_v2_5_9_improved'] = old_improved
        c['fix_v2_5_9_applied'] = True
        c['fix_v2_5_9_logic'] = (
            'original_material_ids = materials DIRECTLY mentioned in default_material_str; '
            'improved_material_ids = better alternatives NOT in default_material_str'
        )

        fixed += 1

    print(f'  ✓ Fixed {fixed} components')
    return fixed


def main():
    print('=' * 80)
    print('FIX ORIGINAL/IMPROVED MATERIAL_IDS v2.5.9')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()
    print('Logic:')
    print('  original_material_ids = materials DIRECTLY mentioned in default_material_str')
    print('  improved_material_ids = better alternatives NOT in default_material_str')
    print()

    archive = load_archive()
    fixed = fix_components(archive)

    # Save
    print()
    save_archive(archive, 'v2.5.9')

    # Show before/after for comp061
    print()
    print('=== EXAMPLE: comp061 (thighs_quadriceps_hamstrings) ===')
    comps = archive['registries']['reg_components']['records']
    c = next((c for c in comps if c.get('id') == 'comp061'), None)
    if c:
        print(f'default_material_str: {c.get("default_material_str", "")[:80]}')
        print(f'  BEFORE v2.5.9 (incorrect):')
        print(f'    original_material_ids: {c.get("pre_v2_5_9_original", [])}')
        print(f'    improved_material_ids: {c.get("pre_v2_5_9_improved", [])}')
        print(f'  AFTER v2.5.9 (correct):')
        print(f'    original_material_ids: {c.get("original_material_ids", [])}')
        print(f'    improved_material_ids: {c.get("improved_material_ids", [])}')


if __name__ == '__main__':
    main()
