#!/usr/bin/env python3
"""
Recalculate model masses to lower-bound canon after v2.5.2 zero-mass fix.
Scales all component masses (quantitative + qualitative variants) per model
by scale_factor = lower_canon / current_total.
"""
import json
import os
import shutil
from datetime import datetime, timezone

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Lower-bound canon (per user directive 2026-10-26)
LOWER_CANON = {
    'T-600':272,'T-700':140,'T-800':130,'T-850':140,'T-900':80,'T-1000':70,
    'T-X':130,'T-1':400,'HK-Tank':50000,'HK-Воздушный':4000,'Hydrobot':8000,'T-1000000':700
}

BASE_MODELS = list(LOWER_CANON.keys())


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.3'):
    backup = ARCHIVE_PATH + '.bak.recalc_v2_5_3'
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


def compute_current_totals(archive):
    """Compute current model total masses from subsystems."""
    subs = archive['registries']['subsystems']['records']
    from collections import defaultdict
    subs_by_model = defaultdict(list)
    for s in subs:
        mid = s.get('identity', {}).get('model_id', '')
        if mid:
            subs_by_model[mid].append(s)
    totals = {}
    for mid in BASE_MODELS:
        ms_subs = subs_by_model.get(mid, [])
        total = 0.0
        for s in ms_subs:
            m = s.get('totals', {}).get('total_mass_kg', 0)
            if not m:
                m = s.get('core_params', {}).get('derived_mass_kg', 0) or s.get('core_params', {}).get('mass_kg', 0)
            total += float(m) if m else 0
        totals[mid] = total
    return totals


def scale_model_components(archive, model_id, scale_factor):
    """Scale all quantitative + qualitative component masses for a model."""
    subs = archive['registries']['subsystems']['records']
    rl = archive['registries']['reg_sub_layout']['records']

    # Build variant map for quick lookup
    var_map = {v.get('identity', {}).get('id'): v for v in rl}

    # Find subsystems for this model
    scaled_quant = 0
    scaled_qual = 0
    for s in subs:
        ident = s.get('identity', {})
        if ident.get('model_id') != model_id:
            continue

        # Scale quantitative_components
        for q in s.get('quantitative_components', []):
            old = float(q.get('mass_kg_total', 0))
            new = round(old * scale_factor, 4)
            q['mass_kg_total'] = new
            q.setdefault('pre_v2_5_3_mass', old)
            q['v2_5_3_scale_factor'] = scale_factor
            scaled_quant += 1

        # Scale qualitative_components via variant_ref
        for q in s.get('qualitative_components', []):
            var_ref = q.get('variant_ref')
            if not var_ref or var_ref not in var_map:
                continue
            v = var_map[var_ref]
            var = v.setdefault('variant', {})
            old = float(var.get('derived_mass_kg', 0))
            new = round(old * scale_factor, 4)
            var['derived_mass_kg'] = new
            v.setdefault('provenance', {})['pre_v2_5_3_mass'] = old
            v['provenance']['v2_5_3_scale_factor'] = scale_factor
            v['provenance']['calculation'] = f'{old} × {scale_factor:.4f} = {new} (v2.5.3 lower-bound recalc)'
            scaled_qual += 1

    return scaled_quant, scaled_qual


def recalc_subsystem_masses(archive):
    """Recalculate subsystem derived_mass_kg from components."""
    subs = archive['registries']['subsystems']['records']
    rl = archive['registries']['reg_sub_layout']['records']
    var_map = {v.get('identity', {}).get('id'): v for v in rl}
    updated = 0
    for s in subs:
        sub_mass = 0.0
        for q in s.get('quantitative_components', []):
            sub_mass += float(q.get('mass_kg_total', 0))
        for q in s.get('qualitative_components', []):
            var_ref = q.get('variant_ref')
            if var_ref and var_ref in var_map:
                v = var_map[var_ref]
                sub_mass += float(v.get('variant', {}).get('derived_mass_kg', 0))
        s.setdefault('core_params', {})['derived_mass_kg'] = round(sub_mass, 4)
        s.setdefault('core_params', {})['mass_kg'] = round(sub_mass, 4)
        s.setdefault('totals', {})['total_mass_kg'] = round(sub_mass, 4)
        updated += 1
    return updated


def main():
    print('=' * 90)
    print('RECALCULATE TO LOWER-BOUND CANON v2.5.3 (after v2.5.2 zero-mass fix)')
    print('=' * 90)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()

    archive = load_archive()

    # Step 1: Compute current totals
    current_totals = compute_current_totals(archive)

    print(f'{"Model":15s} | {"Canon":>8s} | {"Current":>10s} | {"Scale":>7s} | {"Δ %":>7s}')
    print('-' * 70)

    scale_factors = {}
    for mid in BASE_MODELS:
        canon = LOWER_CANON[mid]
        current = current_totals[mid]
        if current > 0:
            sf = canon / current
        else:
            sf = 1.0
        scale_factors[mid] = sf
        delta_pct = (current - canon) / canon * 100 if canon else 0
        print(f'{mid:15s} | {canon:>6d}kg | {current:>8.2f}kg | ×{sf:.3f} | {delta_pct:>+6.1f}%')

    # Step 2: Apply scaling
    print()
    print('=== Applying scale factors ===')
    total_scaled = 0
    for mid in BASE_MODELS:
        sf = scale_factors[mid]
        q, v = scale_model_components(archive, mid, sf)
        total_scaled += q + v
        print(f'  {mid}: scaled {q} quant + {v} qual components (×{sf:.4f})')

    print(f'\n  Total components scaled: {total_scaled}')

    # Step 3: Recalc subsystem masses
    print()
    print('=== Recalculating subsystem masses ===')
    updated = recalc_subsystem_masses(archive)
    print(f'  ✓ Recalculated {updated} subsystem masses')

    # Step 4: Verify final totals
    print()
    print('=== Final verification ===')
    final_totals = compute_current_totals(archive)
    print(f'{"Model":15s} | {"Canon":>8s} | {"Final":>10s} | {"Δ %":>7s} | Status')
    print('-' * 70)
    for mid in BASE_MODELS:
        canon = LOWER_CANON[mid]
        final = final_totals[mid]
        delta_pct = (final - canon) / canon * 100 if canon else 0
        status = '✅' if abs(delta_pct) < 1 else '⚠️'
        print(f'{mid:15s} | {canon:>6d}kg | {final:>8.2f}kg | {delta_pct:>+6.1f}% | {status}')

    # Step 5: Save
    print()
    save_archive(archive, 'v2.5.3')


if __name__ == '__main__':
    main()
