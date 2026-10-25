#!/usr/bin/env python3
"""
OPTIMAL 3-group split for component parameters.

Based on schema v2.0.2 analysis, the OPTIMAL split preserves the schema-defined
sub-groups (defaults, fk_references, classification, provenance, degradation,
evolution, metadata, specialized) and organizes them into the user's 3 groups:

  Group 1: core_params (Основные) — intrinsic physical/defining properties
    - defaults (default_dims_mm, default_mass_kg_each, default_material_str,
                scaling, instance_count, first_seen_in)
    - scaling_type, scaling_type_reason (top-level scalars moved here)
    - metadata (actuator_level, body_part_function, technology_description) — schema-defined
    - specialized (armor_layers, barrel_count, caliber, etc.) — schema-defined

  Group 2: inherited_params (Наследуемые) — FK-derived + computed weakest-link
    - fk_references (material_id, technology_id, additional_*, alternative_*)
    - material_resolved (NEW — resolved from material_id FK)
    - technology_resolved (NEW — resolved from technology_id FK)
    - weakest_link_inheritance (NEW — computed MIN)

  Group 3: additional_params (Дополнительные) — auxiliary metadata
    - classification (reality_status, confidence_score, usage_status, etc.)
    - provenance (source, verification_*, verified, verification_type — moved from top-level)
    - degradation (lifetime_years, failure_modes, mitigations, etc.)
    - evolution (layered_design, v3_upgrade, chain_id, diffs, phase — MERGED from top-level
                 AND existing evolution group, no data loss)
    - ai_redesigned, redesign_verification (preserved)
    - alternative_comparison (preserved)
    - _restructured, _restructure_date (preserved)

Key improvements over previous (non-optimal) split:
  1. Removed duplicated 'verification' sub-group (verified, verification_type are
     already in provenance — schema-aligned, no duplication).
  2. Restored evolution group properly — merges existing evolution.layered_design/v3_upgrade
     content (was lost in previous migration!) WITH top-level evolution_chain_id/diffs/phase.
  3. Preserved metadata and specialized groups (were lost in previous migration!).
  4. All schema-defined sub-groups preserved as nested dicts within the 3 top-level groups.
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Material record fields to inherit (resolved from material_id FK)
MATERIAL_INHERITED_FIELDS = [
    'id', 'name', 'category', 'density_kg_m3', 'vickers_gpa',
    'tensile_strength_mpa', 'melting_point_c', 'protection_level',
    'reality_status', 'confidence_score', 'lifetime_years',
]

# Technology record fields to inherit (resolved from technology_id FK)
TECHNOLOGY_INHERITED_FIELDS = [
    'id', 'name', 'category', 'developer', 'year',
    'power_W', 'lifetime_years', 'efficiency_pct',
    'reality_status', 'confidence_score',
]


def resolve_fk_record(fk_id, records_by_id, fields_to_inherit):
    """Resolve a FK reference to a record and return only the inherited fields."""
    if not fk_id:
        return None
    r = records_by_id.get(fk_id)
    if r is None:
        return None  # FK not found
    resolved = {}
    for f in fields_to_inherit:
        if f in r:
            resolved[f] = r[f]
    return resolved


def numeric_lifetime(value):
    """Extract numeric lifetime from string like '30+' or '100+'."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        s = value.strip().rstrip('+').strip()
        try:
            return float(s)
        except ValueError:
            return None
    return None


def compute_weakest_link(component, material_resolved, technology_resolved):
    """Compute weakest-link inheritance values."""
    lifetimes = []
    confidences = []
    realities = []

    comp_degr = component.get('degradation', {}) or {}
    comp_life_num = comp_degr.get('lifetime_years_numeric')
    if comp_life_num is not None:
        lifetimes.append(('component', numeric_lifetime(comp_life_num)))

    if material_resolved:
        mat_life = material_resolved.get('lifetime_years')
        if mat_life is not None:
            lifetimes.append(('material', numeric_lifetime(mat_life)))

    if technology_resolved:
        tec_life = technology_resolved.get('lifetime_years')
        if tec_life is not None:
            lifetimes.append(('technology', numeric_lifetime(tec_life)))

    comp_class = component.get('classification', {}) or {}
    comp_conf = comp_class.get('confidence_score')
    if comp_conf is not None:
        confidences.append(('component', comp_conf))
    if material_resolved:
        mat_conf = material_resolved.get('confidence_score')
        if mat_conf is not None:
            confidences.append(('material', mat_conf))
    if technology_resolved:
        tec_conf = technology_resolved.get('confidence_score')
        if tec_conf is not None:
            confidences.append(('technology', tec_conf))

    reality_priority = {
        'REAL': 4, 'MODERN_ANALOGUE': 3, 'CANONICAL': 2,
        'FICTIONAL': 1, 'CANON_REFERENCE': 2, 'CANON': 2,
        'SPECULATIVE': 1,
    }
    comp_rs = comp_class.get('reality_status')
    if comp_rs:
        realities.append(('component', comp_rs, reality_priority.get(comp_rs, 0)))
    if material_resolved:
        mat_rs = material_resolved.get('reality_status')
        if mat_rs:
            realities.append(('material', mat_rs, reality_priority.get(mat_rs, 0)))
    if technology_resolved:
        tec_rs = technology_resolved.get('reality_status')
        if tec_rs:
            realities.append(('technology', tec_rs, reality_priority.get(tec_rs, 0)))

    result = {}

    valid_lifetimes = [(src, val) for src, val in lifetimes if val is not None]
    if valid_lifetimes:
        min_src, min_val = min(valid_lifetimes, key=lambda x: x[1])
        result['lifetime_years_numeric'] = min_val
        result['lifetime_source'] = min_src
        result['lifetime_components'] = {src: val for src, val in valid_lifetimes}
    else:
        result['lifetime_years_numeric'] = None
        result['lifetime_source'] = None
        result['lifetime_components'] = {}

    valid_confidences = [(src, val) for src, val in confidences if val is not None]
    if valid_confidences:
        min_src, min_val = min(valid_confidences, key=lambda x: x[1])
        result['confidence_score'] = min_val
        result['confidence_source'] = min_src
        result['confidence_components'] = {src: val for src, val in valid_confidences}
    else:
        result['confidence_score'] = None
        result['confidence_source'] = None
        result['confidence_components'] = {}

    if realities:
        weakest = min(realities, key=lambda x: x[2])
        result['reality_status'] = weakest[1]
        result['reality_source'] = weakest[0]
        result['reality_components'] = {src: rs for src, rs, _ in realities}
    else:
        result['reality_status'] = None
        result['reality_source'] = None
        result['reality_components'] = {}

    return result


def migrate_component_optimal(r, materials_by_id, technologies_by_id):
    """Migrate a single component record to OPTIMAL 3-group structure."""
    ident = r.get('identity', {})
    cid = ident.get('id', '')
    if not cid:
        return None, 'no id'

    # ============================
    # Group 1: core_params (Основные)
    # ============================
    core_params = {}
    # Move from "defaults" group (schema-defined)
    defaults = r.get('defaults', {}) or {}
    for f in ['default_dims_mm', 'default_mass_kg_each', 'default_material_str',
              'scaling', 'instance_count', 'first_seen_in']:
        if f in defaults:
            core_params[f] = defaults[f]
    # Move from top-level
    for f in ['scaling_type', 'scaling_type_reason']:
        if f in r:
            core_params[f] = r[f]
    # Move "metadata" group (schema-defined) — preserve as nested dict
    if 'metadata' in r:
        core_params['metadata'] = r['metadata']
    # Move "specialized" group (schema-defined) — preserve as nested dict
    if 'specialized' in r:
        core_params['specialized'] = r['specialized']

    # ============================
    # Group 2: inherited_params (Наследуемые)
    # ============================
    fk_refs = r.get('fk_references', {}) or {}
    mat_id = fk_refs.get('material_id')
    tec_id = fk_refs.get('technology_id')

    material_resolved = resolve_fk_record(mat_id, materials_by_id, MATERIAL_INHERITED_FIELDS) if mat_id else None
    technology_resolved = resolve_fk_record(tec_id, technologies_by_id, TECHNOLOGY_INHERITED_FIELDS) if tec_id else None

    weakest_link = compute_weakest_link(r, material_resolved, technology_resolved)

    inherited_params = {
        'fk_references': fk_refs,  # preserve entire group (includes additional_*, alternative_*)
        'material_resolved': material_resolved,
        'technology_resolved': technology_resolved,
        'weakest_link_inheritance': weakest_link,
    }

    # ============================
    # Group 3: additional_params (Дополнительные)
    # ============================
    additional_params = {}
    # Move existing schema-defined groups as nested dicts (no data loss)
    if 'classification' in r:
        additional_params['classification'] = r['classification']
    if 'provenance' in r:
        # Merge top-level verified, verification_type into provenance (they're schema-defined there)
        prov = r['provenance']
        if isinstance(prov, dict):
            # Only add if not already present
            for f in ['verified', 'verification_type']:
                if f in r and f not in prov:
                    prov[f] = r[f]
            additional_params['provenance'] = prov
    elif 'verified' in r or 'verification_type' in r:
        # If no provenance group, create one with verified + verification_type
        additional_params['provenance'] = {
            'verified': r.get('verified'),
            'verification_type': r.get('verification_type'),
        }
    if 'degradation' in r:
        additional_params['degradation'] = r['degradation']
    # Build evolution group — merge existing evolution group + top-level evolution_* fields
    existing_evolution = r.get('evolution', {}) or {}
    evolution_group = dict(existing_evolution) if isinstance(existing_evolution, dict) else {}
    # Add top-level evolution_* fields (no overwriting existing layered_design/v3_upgrade)
    if 'evolution_chain_id' in r and 'chain_id' not in evolution_group:
        evolution_group['chain_id'] = r['evolution_chain_id']
    if 'evolution_diffs' in r and 'diffs' not in evolution_group:
        evolution_group['diffs'] = r['evolution_diffs']
    if 'evolution_phase' in r and 'phase' not in evolution_group:
        evolution_group['phase'] = r['evolution_phase']
    additional_params['evolution'] = evolution_group
    # Preserve other top-level fields
    if 'alternative_comparison' in r:
        additional_params['alternative_comparison'] = r['alternative_comparison']
    if 'ai_redesigned' in r:
        additional_params['ai_redesigned'] = r['ai_redesigned']
    if 'redesign_verification' in r:
        additional_params['redesign_verification'] = r['redesign_verification']
    if '_restructured' in r:
        additional_params['_restructured'] = r['_restructured']
    if '_restructure_date' in r:
        additional_params['_restructure_date'] = r['_restructure_date']

    # ============================
    # Build new component record
    # ============================
    new_r = {
        'identity': ident,
        'core_params': core_params,
        'inherited_params': inherited_params,
        'additional_params': additional_params,
    }

    return new_r, None


def main():
    archive_path = Path(ARCHIVE_PATH)
    if not archive_path.exists():
        print(f"ERROR: archive not found at {archive_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading {archive_path} ...")
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    components = regs['reg_components']['records']

    materials_list = regs['materials']['records']
    technologies_list = regs['technologies']['records']
    materials_by_id = {r.get('id'): r for r in materials_list}
    technologies_by_id = {r.get('id'): r for r in technologies_list}

    print(f"Total components: {len(components)}")
    print(f"Materials lookup: {len(materials_by_id)}")
    print(f"Technologies lookup: {len(technologies_by_id)}")

    migrated = 0
    errors = []
    weakest_link_populated = 0
    layered_design_preserved = 0
    v3_upgrade_preserved = 0
    metadata_preserved = 0
    specialized_preserved = 0

    for i, r in enumerate(components):
        new_r, err = migrate_component_optimal(r, materials_by_id, technologies_by_id)
        if err:
            errors.append((i, r.get('identity', {}).get('id', ''), err))
            continue
        components[i] = new_r
        migrated += 1
        # Check weakest_link
        wl = new_r.get('inherited_params', {}).get('weakest_link_inheritance', {})
        if wl.get('lifetime_years_numeric') is not None or wl.get('confidence_score') is not None:
            weakest_link_populated += 1
        # Check preservation
        evo = new_r.get('additional_params', {}).get('evolution', {})
        if 'layered_design' in evo:
            layered_design_preserved += 1
        if 'v3_upgrade' in evo:
            v3_upgrade_preserved += 1
        if 'metadata' in new_r.get('core_params', {}):
            metadata_preserved += 1
        if 'specialized' in new_r.get('core_params', {}):
            specialized_preserved += 1

    print()
    print("=" * 60)
    print("=== OPTIMAL Migration summary ===")
    print(f"Migrated: {migrated}")
    print(f"Errors:   {len(errors)}")
    print(f"Components with populated weakest_link: {weakest_link_populated}")
    print(f"Components with layered_design preserved: {layered_design_preserved}")
    print(f"Components with v3_upgrade preserved: {v3_upgrade_preserved}")
    print(f"Components with metadata group preserved: {metadata_preserved}")
    print(f"Components with specialized group preserved: {specialized_preserved}")
    if errors:
        for i, cid, err in errors[:10]:
            print(f"  [{i}] {cid}: {err}")

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'optimal_split_component_params_3_groups',
        'description': 'OPTIMAL split of component parameters into 3 groups: core_params (intrinsic physical + metadata + specialized), inherited_params (FK-resolved + weakest_link), additional_params (auxiliary: classification, provenance, degradation, evolution merged with top-level evolution_* fields, ai_redesigned, etc.). Fixes regression from previous migration that lost layered_design/v3_upgrade/metadata/specialized groups.',
        'migrated_components': migrated,
        'components_with_weakest_link': weakest_link_populated,
        'components_with_layered_design_preserved': layered_design_preserved,
        'components_with_v3_upgrade_preserved': v3_upgrade_preserved,
        'components_with_metadata_preserved': metadata_preserved,
        'components_with_specialized_preserved': specialized_preserved,
        'improvements_over_previous_split': [
            'Removed duplicated verification sub-group (verified/verification_type now only in provenance)',
            'Restored evolution.layered_design content (was lost in previous migration)',
            'Restored evolution.v3_upgrade content (was lost in previous migration)',
            'Preserved metadata group (actuator_level, body_part_function, technology_description)',
            'Preserved specialized group (armor_layers, barrel_count, etc.)',
        ],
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

    # Verify comp047 (or comp182 which had layered_design/v3_upgrade)
    print()
    print("=== Sample: comp182 (FPSE Stirling v3 — has evolution.v3_upgrade) ===")
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'comp182':
            evo = r.get('additional_params', {}).get('evolution', {})
            print(f"  evolution keys: {list(evo.keys())}")
            print(f"  has v3_upgrade: {'v3_upgrade' in evo}")
            print(f"  has layered_design: {'layered_design' in evo}")
            print(f"  has chain_id: {evo.get('chain_id')}")
            print(f"  has phase: {evo.get('phase')}")
            break

    print()
    print("=== Sample: comp004 (Multi-layer armor — has evolution.layered_design) ===")
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'comp004':
            evo = r.get('additional_params', {}).get('evolution', {})
            print(f"  evolution keys: {list(evo.keys())}")
            print(f"  has layered_design: {'layered_design' in evo}")
            if 'layered_design' in evo:
                ld = evo['layered_design']
                if isinstance(ld, dict):
                    print(f"  layered_design keys: {list(ld.keys())[:10]}")
                    sa = ld.get('sub_assemblies', [])
                    print(f"  sub_assemblies count: {len(sa)}")
            break

    # Verify all components have 3 groups
    missing = 0
    for r in verify_data['registries']['reg_components']['records']:
        for grp in ['identity', 'core_params', 'inherited_params', 'additional_params']:
            if grp not in r:
                missing += 1
                break
    print()
    print(f"Components missing any of 3 groups: {missing}")

    # Verify FK integrity preserved
    mat_ids = {r.get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids = {r.get('id') for r in verify_data['registries']['technologies']['records']}
    broken = 0
    total_fk = 0
    for r in verify_data['registries']['reg_components']['records']:
        fk = r.get('inherited_params', {}).get('fk_references', {})
        if isinstance(fk, dict):
            mid = fk.get('material_id')
            tid = fk.get('technology_id')
            if mid:
                total_fk += 1
                if mid not in mat_ids:
                    broken += 1
            if tid:
                total_fk += 1
                if tid not in tec_ids:
                    broken += 1
    print(f"Total component FK refs: {total_fk}")
    print(f"Broken FK refs: {broken}")

    # Verify ai_redesigned preserved
    ai_true = sum(1 for r in verify_data['registries']['reg_components']['records']
                  if r.get('additional_params', {}).get('ai_redesigned') is True)
    ai_false = sum(1 for r in verify_data['registries']['reg_components']['records']
                   if r.get('additional_params', {}).get('ai_redesigned') is False)
    print(f"ai_redesigned=true:  {ai_true}")
    print(f"ai_redesigned=false: {ai_false}")

    print("\nDone.")


if __name__ == '__main__':
    sys.exit(main() or 0)
