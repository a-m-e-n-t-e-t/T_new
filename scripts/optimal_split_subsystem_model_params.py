#!/usr/bin/env python3
"""
OPTIMAL 3-group split for subsystems and models.

This complements optimal_split_component_params.py — applies the same
schema-aligned 3-group structure to subsystems (13 records) and models (167 records).

SUBSYSTEMS (13 records, flat structure):
  Before: id, name, category, energy_consumption_W, heat_generation_W,
          used_in_models, used_in_count, note, lifetime_years,
          energy_capacity_Wh, energy_generation_W, heat_dissipation_W
  After (OPTIMAL):
    - identity: id, name, category
    - core_params: energy_consumption_W, heat_generation_W, energy_capacity_Wh,
                   energy_generation_W, heat_dissipation_W, lifetime_years
    - inherited_params: used_in_models (reverse FK), used_in_count (derived),
      weakest_link_inheritance placeholder (computed at reg_sub_layout)
    - additional_params: note, source_url, verified, verification_* (if exist)

MODELS (167 records, semi-flat):
  Before: id, name, category, manufacturer, first_appearance, _cleaned_*,
          source_url, alt_source_url, verified, confidence, verification_*,
          wikipedia_summary, aliases, portrayed_by, created_by, species,
          designation, endoskeleton_base, endoskeleton_material, additional_fields,
          + (chassis, power_source, armor, cpu, sensors, armament, etc. — if exist)
  After (OPTIMAL):
    - identity: id, name, category, manufacturer, first_appearance, designation,
                species, portrayed_by, created_by, aliases, wikipedia_summary
    - core_params: endoskeleton_base, endoskeleton_material, additional_fields,
      chassis, power_source, armor, cpu, sensors, armament, covering, cooling,
      actuators, communication (if exist — these are intrinsic subsystem blocks)
    - inherited_params: weakest_link_inheritance placeholder (computed at
      reg_sub_layout from subsystems/components)
    - additional_params: _cleaned_*, source_url, alt_source_url, verified,
      confidence, verification_*, + any other auxiliary fields
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Fields that are intrinsic physical subsystem blocks in models (kept as nested dicts in core_params)
MODEL_SUBSYSTEM_BLOCK_FIELDS = [
    'chassis', 'power_source', 'armor', 'cpu', 'sensors', 'armament',
    'covering', 'cooling', 'actuators', 'communication', 'locomotor',
]


def migrate_subsystem_optimal(r):
    """Migrate a single subsystem record to OPTIMAL 3-group structure."""
    sid = r.get('id', '')
    if not sid:
        return None, 'no id'

    identity = {
        'id': sid,
        'name': r.get('name'),
        'category': r.get('category'),
    }

    core_params = {}
    for f in ['energy_consumption_W', 'heat_generation_W', 'energy_capacity_Wh',
              'energy_generation_W', 'heat_dissipation_W', 'lifetime_years']:
        if f in r:
            core_params[f] = r[f]

    inherited_params = {
        'used_in_models': r.get('used_in_models', []),
        'used_in_count': r.get('used_in_count', 0),
        'weakest_link_inheritance': {
            'note': 'Computed at reg_sub_layout level from components[] array',
            'rules': [
                'subsystem.lifetime = MIN(components.lifetime)',
                'subsystem.confidence = MIN(components.confidence)',
                'subsystem.mass_sum = SUM(components.mass × count)',
                'subsystem.power_sum = SUM(components.power)',
                'subsystem.heat_sum = SUM(components.heat)',
                'subsystem.failure_modes_union = UNION(components.failure_modes)',
                'subsystem.mitigations_union = UNION(components.mitigations)',
            ],
        },
    }

    additional_params = {}
    for f in ['note', 'source_url', 'verified', 'verification_type',
              'verification_date', 'verification_source']:
        if f in r:
            additional_params[f] = r[f]
    # Preserve any other fields not explicitly mapped
    mapped = {'id', 'name', 'category', 'energy_consumption_W',
              'heat_generation_W', 'used_in_models', 'used_in_count', 'note',
              'lifetime_years', 'energy_capacity_Wh', 'energy_generation_W',
              'heat_dissipation_W', 'source_url', 'verified',
              'verification_type', 'verification_date', 'verification_source'}
    extras = {k: v for k, v in r.items() if k not in mapped}
    if extras:
        additional_params['_extras'] = extras

    return {
        'identity': identity,
        'core_params': core_params,
        'inherited_params': inherited_params,
        'additional_params': additional_params,
    }, None


def migrate_model_optimal(r):
    """Migrate a single model record to OPTIMAL 3-group structure."""
    mid = r.get('id', '')
    if not mid:
        return None, 'no id'

    identity = {
        'id': mid,
        'name': r.get('name'),
        'category': r.get('category'),
        'manufacturer': r.get('manufacturer'),
        'first_appearance': r.get('first_appearance'),
        'designation': r.get('designation'),
        'species': r.get('species'),
        'portrayed_by': r.get('portrayed_by'),
        'created_by': r.get('created_by'),
        'aliases': r.get('aliases', []),
        'wikipedia_summary': r.get('wikipedia_summary'),
    }

    core_params = {}
    # Move intrinsic physical fields
    for f in ['endoskeleton_base', 'endoskeleton_material', 'additional_fields']:
        if f in r:
            core_params[f] = r[f]
    # Move subsystem block fields (chassis, power_source, armor, etc.)
    for f in MODEL_SUBSYSTEM_BLOCK_FIELDS:
        if f in r:
            core_params[f] = r[f]

    inherited_params = {
        'weakest_link_inheritance': {
            'note': 'Computed at reg_sub_layout level from subsystems[]',
            'rules': [
                'model.lifetime = MIN(subsystems.lifetime)',
                'model.mass_total = SUM(subsystems.mass)',
                'model.power_total = SUM(subsystems.power)',
                'model.heat_total = SUM(subsystems.heat)',
                'model.confidence = MIN(subsystems.confidence)',
                'model.reality_status = WEAKEST(subsystems.reality_status)',
            ],
        },
        'subsystem_link': 'See reg_sub_layout.records[*] for this model\'s subsystem composition',
    }

    additional_params = {}
    for f in ['_cleaned_date', '_cleaned_from_version', '_removed_fields_count',
              'source_url', 'alt_source_url', 'verified', 'confidence',
              'verification_date', 'verification_source']:
        if f in r:
            additional_params[f] = r[f]
    # Preserve any other fields not explicitly mapped
    mapped = {'id', 'name', 'category', 'manufacturer', 'first_appearance',
              'designation', 'species', 'portrayed_by', 'created_by',
              'aliases', 'wikipedia_summary',
              'endoskeleton_base', 'endoskeleton_material', 'additional_fields',
              '_cleaned_date', '_cleaned_from_version', '_removed_fields_count',
              'source_url', 'alt_source_url', 'verified', 'confidence',
              'verification_date', 'verification_source'}
    mapped.update(MODEL_SUBSYSTEM_BLOCK_FIELDS)
    extras = {k: v for k, v in r.items() if k not in mapped}
    if extras:
        additional_params['_extras'] = extras

    return {
        'identity': identity,
        'core_params': core_params,
        'inherited_params': inherited_params,
        'additional_params': additional_params,
    }, None


def main():
    archive_path = Path(ARCHIVE_PATH)
    if not archive_path.exists():
        print(f"ERROR: archive not found at {archive_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading {archive_path} ...")
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']

    # --- Subsystems migration ---
    subsystems = regs['subsystems']['records']
    print(f"\n--- Subsystems ({len(subsystems)} records) ---")
    migrated_sub = 0
    errors_sub = []
    for i, r in enumerate(subsystems):
        new_r, err = migrate_subsystem_optimal(r)
        if err:
            errors_sub.append((i, r.get('id', ''), err))
            continue
        subsystems[i] = new_r
        migrated_sub += 1
    print(f"Migrated: {migrated_sub}, Errors: {len(errors_sub)}")
    if errors_sub:
        for i, sid, err in errors_sub[:5]:
            print(f"  [{i}] {sid}: {err}")

    # --- Models migration ---
    models = regs['models']['records']
    print(f"\n--- Models ({len(models)} records) ---")
    migrated_mdl = 0
    errors_mdl = []
    subsystem_blocks_preserved = 0
    for i, r in enumerate(models):
        new_r, err = migrate_model_optimal(r)
        if err:
            errors_mdl.append((i, r.get('id', ''), err))
            continue
        models[i] = new_r
        migrated_mdl += 1
        # Count models with subsystem blocks preserved
        cp = new_r.get('core_params', {})
        if any(f in cp for f in MODEL_SUBSYSTEM_BLOCK_FIELDS):
            subsystem_blocks_preserved += 1
    print(f"Migrated: {migrated_mdl}, Errors: {len(errors_mdl)}")
    print(f"Models with subsystem blocks preserved: {subsystem_blocks_preserved}")
    if errors_mdl:
        for i, mid, err in errors_mdl[:5]:
            print(f"  [{i}] {mid}: {err}")

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'optimal_split_subsystem_model_params_3_groups',
        'description': 'OPTIMAL split of subsystem and model parameters into 3 groups. Subsystems: flat → identity + core_params + inherited_params + additional_params. Models: semi-flat → identity + core_params (incl. subsystem blocks chassis/armor/cpu/etc.) + inherited_params + additional_params.',
        'subsystems_migrated': migrated_sub,
        'models_migrated': migrated_mdl,
        'models_with_subsystem_blocks_preserved': subsystem_blocks_preserved,
        'group_structure': {
            'identity': 'identifier + canonical metadata',
            'core_params': 'Group 1: Основные (intrinsic physical + subsystem blocks for models)',
            'inherited_params': 'Group 2: Наследуемые (reverse FK + computed weakest-link placeholders)',
            'additional_params': 'Group 3: Дополнительные (auxiliary: source, verification, cleaning info)',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    print(f"\nWriting updated archive to {archive_path} ...")
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verification pass
    print()
    print("=== Verification pass ===")
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Sample subsystem
    print()
    print("=== Sample: sub001 (Endoskeleton) OPTIMAL structure ===")
    sub_recs = verify_data['registries']['subsystems']['records']
    if sub_recs:
        s = json.dumps(sub_recs[0], indent=2, ensure_ascii=False)
        # Show keys only (truncated list)
        s = s.split('"used_in_models"')[0] + '"used_in_models": [...truncated list...]\n  ...\n}'
        print(s[:1500])

    # Sample model with subsystem blocks
    print()
    print("=== Sample: T-800 model OPTIMAL structure ===")
    for r in verify_data['registries']['models']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'T-800':
            cp = r.get('core_params', {})
            print(f"  identity keys: {list(r.get('identity', {}).keys())}")
            print(f"  core_params keys: {list(cp.keys())}")
            print(f"  inherited_params keys: {list(r.get('inherited_params', {}).keys())}")
            print(f"  additional_params keys: {list(r.get('additional_params', {}).keys())}")
            break

    # Verify all subsystems and models have 3 groups
    missing_sub = 0
    for r in verify_data['registries']['subsystems']['records']:
        for grp in ['identity', 'core_params', 'inherited_params', 'additional_params']:
            if grp not in r:
                missing_sub += 1
                break
    missing_mdl = 0
    for r in verify_data['registries']['models']['records']:
        for grp in ['identity', 'core_params', 'inherited_params', 'additional_params']:
            if grp not in r:
                missing_mdl += 1
                break
    print()
    print(f"Subsystems missing any of 3 groups: {missing_sub}")
    print(f"Models missing any of 3 groups:     {missing_mdl}")

    print("\nDone.")


if __name__ == '__main__':
    sys.exit(main() or 0)
