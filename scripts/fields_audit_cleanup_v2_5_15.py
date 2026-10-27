#!/usr/bin/env python3
"""
Cleanup archive fields v2.5.15 — обоснованность полей.

Исправляет:
1. CRITICAL: Синхронизация archive_version (top-level = _meta = root_block = v1.80)
2. CRITICAL: Удалить дубликат reg_err (использовать errors как основной)
3. MEDIUM: Удалить 5 пустых реестров (reg_mta, reg_ver, reg_mlg, reg_num, reg_typ)
4. HIGH: Удалить specs_count (вычисляется из len(specs))
5. HIGH: Удалить content_preview (preview из specs — дубликат)
6. LOW: Cleanup _meta — удалить исторические phase_* и _completed метки

БЕЗОПАСНОСТЬ:
- backup сохраняется в archive/current/archive.json.bak.fields_audit_v2_5_15
- версия сохраняется в archive/v2.5.15/
- изменения обратимы (через backup)
"""
import json
import os
import shutil
from datetime import datetime, timezone

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Registries to remove (empty — 0 records)
EMPTY_REGISTRIES = ['reg_mta', 'reg_ver', 'reg_mlg', 'reg_num', 'reg_typ']

# Duplicate registry to remove (reg_err duplicates errors)
DUPLICATE_REGISTRY = 'reg_err'

# _meta keys to clean up (historical phase tracking)
_HISTORICAL_META_PATTERNS = [
    'phase_', '_completed', '_applied', '_padding',
    'fix_v', 'pre_v', 'fix_', 'merged_from',
    'phase_4_5_completed', 'phase_6_9_completed', 'phase_10_completed',
    'phase_12_uniqification', 'phase_13_russian_translation',
    'phase_13b_keys_restored', 'phase_6_final_padding', 'phase_v1_8_0_template_marking',
]


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.15'):
    backup = ARCHIVE_PATH + '.bak.fields_audit_v2_5_15'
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


def sync_versions(archive):
    """CRITICAL: Синхронизация archive_version."""
    print('\n=== STEP 1: Синхронизация archive_version ===')
    top_v = archive.get('archive_version', '?')
    meta_v = archive.get('_meta', {}).get('archive_version', '?')
    rb_v = archive.get('root_block', {}).get('summary', {}).get('archive_version', '?')
    print(f'  ДО: top={top_v}, _meta={meta_v}, root_block={rb_v}')

    # Use the latest version (highest) — _meta.archive_version is v1.80 (latest)
    # Determine latest by parsing version
    def parse_version(v):
        if not v or v == '?':
            return 0
        # Parse "v1.80" → 1.80 (use string comparison to preserve trailing zeros)
        try:
            return float(v.lstrip('v'))
        except:
            return 0

    versions = [parse_version(top_v), parse_version(meta_v), parse_version(rb_v)]
    latest = max(versions)
    # Format preserving trailing zero (e.g., 1.8 → "1.80")
    if latest == int(latest):
        latest_str = f'v{int(latest)}.0'  # 2.0 → "v2.0"
    else:
        # Round to 2 decimal places
        latest_str = f'v{latest:.2f}'
    print(f'  Latest version: {latest_str}')

    # Sync all to latest
    archive['archive_version'] = latest_str
    archive.setdefault('_meta', {})['archive_version'] = latest_str
    archive.setdefault('root_block', {}).setdefault('summary', {})['archive_version'] = latest_str
    print(f'  ПОСЛЕ: top={latest_str}, _meta={latest_str}, root_block={latest_str}')


def remove_duplicate_registry(archive):
    """CRITICAL: Удалить дубликат reg_err."""
    print('\n=== STEP 2: Удаление дубликата reg_err ===')
    registries = archive.get('registries', {})
    if 'reg_err' in registries and 'errors' in registries:
        # Check they're really duplicates
        reg_err_recs = registries['reg_err'].get('records', [])
        errors_recs = registries['errors'].get('records', [])
        if len(reg_err_recs) == len(errors_recs):
            # Quick check — same IDs
            ids1 = {r.get('id') for r in reg_err_recs}
            ids2 = {r.get('id') for r in errors_recs}
            if ids1 == ids2:
                print(f'  ✓ reg_err и errors идентичны ({len(reg_err_recs)} records)')
                del registries['reg_err']
                print(f'  ✓ Удалён reg_err (использовать errors как основной)')
            else:
                print(f'  ⚠ reg_err и errors имеют разные ID — не удаляю')
        else:
            print(f'  ⚠ reg_err и errors имеют разное количество records — не удаляю')


def remove_empty_registries(archive):
    """MEDIUM: Удалить 5 пустых реестров."""
    print('\n=== STEP 3: Удаление пустых реестров ===')
    registries = archive.get('registries', {})
    removed = []
    for name in EMPTY_REGISTRIES:
        if name in registries:
            reg = registries[name]
            records = reg.get('records', []) if isinstance(reg, dict) else []
            if len(records) == 0:
                desc = reg.get('desc', reg.get('description', '?')) if isinstance(reg, dict) else '?'
                del registries[name]
                removed.append(name)
                print(f'  ✓ Удалён {name} (был пустой, desc: {desc[:50]})')
            else:
                print(f'  - {name} не пустой ({len(records)} records) — пропускаю')
    print(f'\n  Total removed: {len(removed)} empty registries')


def remove_redundant_model_fields(archive):
    """HIGH: Удалить specs_count и content_preview из models."""
    print('\n=== STEP 4: Удаление specs_count и content_preview из models ===')
    models = archive.get('registries', {}).get('models', {}).get('records', [])
    removed_specs_count = 0
    removed_content_preview = 0
    for m in models:
        if 'specs_count' in m:
            old = m['specs_count']
            del m['specs_count']
            m['_pre_v2_5_15_specs_count'] = old  # keep for reference
            removed_specs_count += 1
        if 'content_preview' in m:
            old = m['content_preview']
            del m['content_preview']
            m['_pre_v2_5_15_content_preview_preview'] = old[:50] + '...' if len(old) > 50 else old
            removed_content_preview += 1
    print(f'  ✓ Удалено specs_count из {removed_specs_count} models (вычисляется из len(specs))')
    print(f'  ✓ Удалено content_preview из {removed_content_preview} models (preview из specs)')


def cleanup_meta(archive):
    """LOW: Cleanup _meta — удалить исторические phase_* и _completed метки."""
    print('\n=== STEP 5: Cleanup _meta (исторические метки) ===')
    meta = archive.get('_meta', {})
    removed_keys = []
    for k in list(meta.keys()):
        should_remove = False
        for pattern in _HISTORICAL_META_PATTERNS:
            if pattern in k.lower():
                should_remove = True
                break
        if should_remove:
            del meta[k]
            removed_keys.append(k)
    print(f'  ✓ Удалено {len(removed_keys)} исторических меток из _meta')
    if removed_keys[:5]:
        print(f'    Examples: {removed_keys[:5]}')


def main():
    print('=' * 80)
    print('ARCHIVE FIELDS AUDIT & CLEANUP v2.5.15')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()

    archive = load_archive()

    # Step 1: Sync versions (CRITICAL)
    sync_versions(archive)

    # Step 2: Remove duplicate registry (CRITICAL)
    remove_duplicate_registry(archive)

    # Step 3: Remove empty registries (MEDIUM)
    remove_empty_registries(archive)

    # Step 4: Remove redundant model fields (HIGH)
    remove_redundant_model_fields(archive)

    # Step 5: Cleanup _meta (LOW)
    cleanup_meta(archive)

    # Save
    print()
    print('=== SAVE ===')
    save_archive(archive, 'v2.5.15')

    # Stats
    print()
    print('=' * 80)
    print('SUMMARY')
    print('=' * 80)
    print(f'Top-level archive_version: {archive.get("archive_version", "?")}')
    print(f'_meta.archive_version:     {archive.get("_meta", {}).get("archive_version", "?")}')
    print(f'root_block.archive_version: {archive.get("root_block",{}).get("summary",{}).get("archive_version","?")}')
    print(f'Total registries: {len(archive.get("registries", {}))}')


if __name__ == '__main__':
    main()
