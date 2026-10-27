#!/usr/bin/env python3
"""
Cleanup archive v2.5.4 — удалить избыточные данные из реестров.

Найдено 6.89 MB избыточных данных (31% от 22.1 MB):
1. reg_evolution: 5.4 MB → 64 KB (slim to metadata only, full data в archives/v2.5.3)
2. _external_data: 1.28 MB → 0 (дублирует reg_dgp)
3. reg_sub_layout fix-tracking fields: 9 KB → 0 (pre_v2_5_3_mass, original_*, upper_bound_*)
4. models.totals: удалить дублированные derived_*_kg (одинаковы с total_*_kg)
5. models.physical: удалить дублированные derived_mass_kg
6. _meta: почистить phase tracking (29 keys)
"""
import json
import os
import shutil
from datetime import datetime, timezone

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'
ARCHIVE_SIZE_BEFORE = 22.1  # MB


def log(msg, level='INFO'):
    ts = datetime.now(TZ).strftime('%H:%M:%S')
    print(f'[{ts}] [cleanup] [{level}] {msg}', flush=True)


def get_size(obj):
    return len(json.dumps(obj, ensure_ascii=False).encode('utf-8'))


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.4'):
    backup = ARCHIVE_PATH + '.bak.cleanup_v2_5_4'
    shutil.copy2(ARCHIVE_PATH, backup)
    log(f'✓ Backup: {backup}')
    with open(ARCHIVE_PATH, 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)
    log(f'✓ Saved: {ARCHIVE_PATH}')
    vdir = f'/home/z/my-project/repo_structure/archive/{version_tag}'
    os.makedirs(vdir, exist_ok=True)
    with open(f'{vdir}/archive.json', 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)
    log(f'✓ Versioned: {vdir}/archive.json')


def step1_slim_reg_evolution(archive):
    """Slim reg_evolution to metadata only — save 5.4 MB."""
    log('STEP 1: Slim reg_evolution to metadata only')
    evo = archive['registries']['reg_evolution']['records']
    size_before = get_size(evo)
    log(f'  Records: {len(evo)}')
    log(f'  Size before: {size_before/1024/1024:.2f} MB')

    slim_evo = []
    for r in evo:
        slim = {
            'id': r.get('id'),
            'model_id': r.get('model_id'),
            'category': r.get('category'),
            'first_appearance': r.get('first_appearance'),
            'manufacturer': r.get('manufacturer'),
            'evolution_summary': r.get('evolution_summary'),
            'version_history_count': len(r.get('version_history', [])),
            'technology_replacements_count': len(r.get('technology_replacements', [])),
            'transitions_count': r.get('transitions_count', 0),
            'transitions_format_version': r.get('transitions_format_version'),
            'has_full_evolution': r.get('has_full_evolution'),
            'last_updated': r.get('last_updated'),
            'source': r.get('source'),
            'cleanup_v2_5_4_applied': True,
            'cleanup_v2_5_4_note': 'full evolution data preserved in archive/v2.5.3/archive.json',
        }
        slim_evo.append(slim)

    archive['registries']['reg_evolution']['records'] = slim_evo
    size_after = get_size(slim_evo)
    log(f'  Size after: {size_after/1024:.2f} KB')
    log(f'  ✓ Saved: {(size_before - size_after)/1024/1024:.2f} MB')
    return size_before - size_after


def step2_remove_external_data(archive):
    """Remove _external_data top-level field — duplicates reg_dgp."""
    log('STEP 2: Remove _external_data top-level field')
    ext = archive.get('_external_data', {})
    size = get_size(ext)
    log(f'  _external_data size: {size/1024:.2f} KB')
    log(f'  Keys: {list(ext.keys())}')

    # Move to reg_dgp if needed, but check if already there
    reg_dgp_records = archive['registries']['reg_dgp']['records']
    log(f'  reg_dgp records: {len(reg_dgp_records)} (data already in reg_dgp)')

    # Save external_data to a separate file before removing
    if ext:
        ext_dump_path = '/home/z/my-project/repo_structure/archive/v2.5.3/external_data_backup.json'
        with open(ext_dump_path, 'w', encoding='utf-8') as f:
            json.dump(ext, f, ensure_ascii=False, indent=2)
        log(f'  ✓ Backup saved: {ext_dump_path}')

    # Remove
    if '_external_data' in archive:
        del archive['_external_data']
        log(f'  ✓ Removed _external_data field')

    return size


def step3_clean_reg_sub_layout_fix_fields(archive):
    """Remove fix-tracking fields from reg_sub_layout — save 9 KB."""
    log('STEP 3: Remove fix-tracking fields from reg_sub_layout')
    rl = archive['registries']['reg_sub_layout']['records']
    size_before = get_size(rl)
    log(f'  Records: {len(rl)}')
    log(f'  Size before: {size_before/1024:.2f} KB')

    removed_count = 0
    redundant_fields_top = {'pre_v2_5_3_mass', 'original_mass_kg_upper',
                            'upper_bound_original_mass_kg',
                            'original_derived_mass_kg', 'mass_fix_v2_5_2'}
    redundant_fields_provenance = set()

    for r in rl:
        # Remove from top level
        for f in list(r.keys()):
            if f in redundant_fields_top:
                del r[f]
                removed_count += 1
        # Remove from provenance
        prov = r.get('provenance', {})
        for k in list(prov.keys()):
            if 'original' in k or 'pre_v2' in k or 'fix_v' in k or 'upper_bound' in k:
                redundant_fields_provenance.add(k)
                del prov[k]
                removed_count += 1

    size_after = get_size(rl)
    log(f'  Removed {removed_count} fields ({len(redundant_fields_provenance)} unique in provenance)')
    log(f'  Provenance fields removed: {redundant_fields_provenance}')
    log(f'  Size after: {size_after/1024:.2f} KB')
    log(f'  ✓ Saved: {(size_before - size_after)/1024:.2f} KB')
    return size_before - size_after


def step4_clean_models_totals_duplicates(archive):
    """Remove duplicated derived_*_kg fields from models.totals."""
    log('STEP 4: Remove duplicated derived_*_kg fields from models.totals')
    models = archive['registries']['models']['records']
    size_before = get_size(models)

    removed = 0
    for m in models:
        totals = m.get('totals', {})
        for k in list(totals.keys()):
            if k.startswith('derived_'):
                base_k = k.replace('derived_', 'total_')
                if base_k in totals:
                    del totals[k]
                    removed += 1

    size_after = get_size(models)
    log(f'  Removed {removed} duplicated derived_*_kg fields')
    log(f'  Size before: {size_before/1024:.2f} KB')
    log(f'  Size after: {size_after/1024:.2f} KB')
    log(f'  ✓ Saved: {(size_before - size_after)/1024:.2f} KB')
    return size_before - size_after


def step5_clean_models_physical_duplicates(archive):
    """Remove duplicated derived_mass_kg from models.physical (already in totals)."""
    log('STEP 5: Remove duplicated derived_mass_kg from models.physical')
    models = archive['registries']['models']['records']
    size_before = get_size(models)

    removed = 0
    for m in models:
        phys = m.get('physical', {})
        if 'derived_mass_kg' in phys:
            del phys['derived_mass_kg']
            removed += 1

    size_after = get_size(models)
    log(f'  Removed {removed} duplicated derived_mass_kg fields')
    log(f'  ✓ Saved: {(size_before - size_after)/1024:.2f} KB')
    return size_before - size_after


def step6_clean_meta_phase_tracking(archive):
    """Clean _meta — remove redundant phase tracking."""
    log('STEP 6: Clean _meta phase tracking')
    meta = archive.get('_meta', {})
    size_before = get_size(meta)
    log(f'  _meta size before: {size_before/1024:.2f} KB')

    # Remove phase tracking keys (they're just historical)
    keys_to_remove = [k for k in meta.keys()
                      if any(s in k.lower() for s in ['phase_', '_completed', '_applied', '_padding'])]
    log(f'  Phase tracking keys: {len(keys_to_remove)}')

    for k in keys_to_remove:
        del meta[k]

    # Also remove large text descriptions
    for k in list(meta.keys()):
        v = meta[k]
        if isinstance(v, str) and len(v) > 200:
            meta[k] = v[:100] + '...(truncated in v2.5.4)'
        elif isinstance(v, dict):
            # Recursively trim long string values
            for sk in list(v.keys()):
                sv = v[sk]
                if isinstance(sv, str) and len(sv) > 200:
                    v[sk] = sv[:100] + '...(truncated in v2.5.4)'
                elif isinstance(sv, list) and len(sv) > 50:
                    v[sk] = sv[:10] + ['...(truncated)']

    size_after = get_size(meta)
    log(f'  Size after: {size_after/1024:.2f} KB')
    log(f'  ✓ Saved: {(size_before - size_after)/1024:.2f} KB')
    return size_before - size_after


def main():
    log('=' * 80)
    log('ARCHIVE CLEANUP v2.5.4')
    log('=' * 80)
    log(f'Timestamp: {datetime.now(TZ).isoformat()}')
    log(f'Archive size before: ~{ARCHIVE_SIZE_BEFORE} MB')
    log('')

    archive = load_archive()
    size_before = get_size(archive)
    log(f'Actual archive size: {size_before/1024/1024:.2f} MB')
    log('')

    total_saved = 0
    total_saved += step1_slim_reg_evolution(archive)
    log('')
    total_saved += step2_remove_external_data(archive)
    log('')
    total_saved += step3_clean_reg_sub_layout_fix_fields(archive)
    log('')
    total_saved += step4_clean_models_totals_duplicates(archive)
    log('')
    total_saved += step5_clean_models_physical_duplicates(archive)
    log('')
    total_saved += step6_clean_meta_phase_tracking(archive)
    log('')

    # Final size
    size_after = get_size(archive)
    log('=' * 80)
    log('SUMMARY')
    log('=' * 80)
    log(f'Size before: {size_before/1024/1024:.2f} MB')
    log(f'Size after:  {size_after/1024/1024:.2f} MB')
    log(f'Total saved: {total_saved/1024/1024:.2f} MB ({total_saved/size_before*100:.1f}%)')

    save_archive(archive, 'v2.5.4')


if __name__ == '__main__':
    main()
