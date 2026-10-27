#!/usr/bin/env python3
"""
Split component parameters into 3 groups: core_params, inherited_params, additional_params.

Per user request: "Возможно параметры каждого компонента/подсистемы/модели нужно
разделить на 3 группы, основные, наследуемые, дополнительные"

The 3 groups:
1. core_params (Основные): Intrinsic physical parameters that define the component
   itself — dimensions, mass, material, scaling, count, first_seen_in, scaling_type.
2. inherited_params (Наследуемые): Parameters inherited from FK references —
   resolved material/technology properties + computed weakest-link inheritance
   (MIN lifetime, MIN confidence, WEAKEST reality_status).
3. additional_params (Дополнительные): Auxiliary metadata — classification,
   provenance, degradation, evolution, verification, ai_redesigned, etc.

New component structure:
{
  "identity": {  // unchanged — identifier, not a "parameter"
    "id", "name", "subsystem_type", "scaling_type"
  },
  "core_params": {  // Group 1
    "default_dims_mm", "default_mass_kg_each", "default_material_str",
    "scaling", "instance_count", "first_seen_in",
    "scaling_type", "scaling_type_reason"
  },
  "inherited_params": {  // Group 2
    "fk_references": {"material_id", "technology_id"},
    "material_resolved": {  // resolved from material_id FK
      "id", "name", "category", "density_kg_m3", "vickers_gpa",
      "tensile_strength_mpa", "melting_point_c", "protection_level"
    },
    "technology_resolved": {  // resolved from technology_id FK
      "id", "name", "category", "developer", "year",
      "power_W", "lifetime_years", "efficiency_pct"
    },
    "weakest_link_inheritance": {  // computed
      "lifetime_years_numeric", "confidence_score", "reality_status"
    }
  },
  "additional_params": {  // Group 3
    "classification": {...},
    "provenance": {...},
    "degradation": {...},
    "evolution": {"chain_id", "diffs", "phase"},
    "verification": {"verified", "verification_type"},
    "alternative_comparison": ...,
    "ai_redesigned": bool,
    "redesign_verification": [...]
  }
}

Note: 'identity' is kept separate because it's the identifier, not a parameter.
The user requested 3 groups of PARAMETERS (not 3 groups of all fields).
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
    """Resolve a FK reference to a record and return only the inherited fields.

    records_by_id is a dict {id: record}.
    """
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
        # Strip '+' and parse
        s = value.strip().rstrip('+').strip()
        try:
            return float(s)
        except ValueError:
            return None
    return None


def compute_weakest_link(component, material_resolved, technology_resolved):
    """Compute weakest-link inheritance values (MIN lifetime, MIN confidence, WEAKEST reality)."""
    # Collect all candidate values
    lifetimes = []
    confidences = []
    realities = []

    # Component's own degradation.lifetime_years_numeric
    comp_degr = component.get('degradation', {}) or {}
    comp_life_num = comp_degr.get('lifetime_years_numeric')
    if comp_life_num is not None:
        lifetimes.append(('component', numeric_lifetime(comp_life_num)))

    # Material's lifetime
    if material_resolved:
        mat_life = material_resolved.get('lifetime_years')
        if mat_life is not None:
            lifetimes.append(('material', numeric_lifetime(mat_life)))

    # Technology's lifetime
    if technology_resolved:
        tec_life = technology_resolved.get('lifetime_years')
        if tec_life is not None:
            lifetimes.append(('technology', numeric_lifetime(tec_life)))

    # Component's confidence_score
    comp_class = component.get('classification', {}) or {}
    comp_conf = comp_class.get('confidence_score')
    if comp_conf is not None:
        confidences.append(('component', comp_conf))
    # Material's confidence
    if material_resolved:
        mat_conf = material_resolved.get('confidence_score')
        if mat_conf is not None:
            confidences.append(('material', mat_conf))
    # Technology's confidence
    if technology_resolved:
        tec_conf = technology_resolved.get('confidence_score')
        if tec_conf is not None:
            confidences.append(('technology', tec_conf))

    # Reality status (weakest = lowest priority)
    # Priority order (higher number = stronger): REAL > MODERN_ANALOGUE > CANONICAL > FICTIONAL
    reality_priority = {
        'REAL': 4, 'MODERN_ANALOGUE': 3, 'CANONICAL': 2,
        'FICTIONAL': 1, 'CANON_REFERENCE': 2, 'CANON': 2,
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

    # Compute weakest-link values
    result = {}

    # lifetime: MIN of numeric values
    valid_lifetimes = [(src, val) for src, val in lifetimes if val is not None]
    if valid_lifetimes:
        min_src, min_val = min(valid_lifetimes, key=lambda x: x[1])
        result['lifetime_years_numeric'] = min_val
        result['lifetime_source'] = min_src  # which FK provides the weakest
        result['lifetime_components'] = {src: val for src, val in valid_lifetimes}
    else:
        result['lifetime_years_numeric'] = None
        result['lifetime_source'] = None
        result['lifetime_components'] = {}

    # confidence_score: MIN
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

    # reality_status: WEAKEST (lowest priority)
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


def migrate_component(r, materials_by_id, technologies_by_id):
    """Migrate a single component record to 3-group structure."""
    ident = r.get('identity', {})
    cid = ident.get('id', '')
    if not cid:
        return None, 'no id'

    # Build core_params (Group 1: Основные)
    defaults = r.get('defaults', {}) or {}
    core_params = {}
    # Move from defaults
    for f in ['default_dims_mm', 'default_mass_kg_each', 'default_material_str',
              'scaling', 'instance_count', 'first_seen_in']:
        if f in defaults:
            core_params[f] = defaults[f]
    # Move from top-level
    for f in ['scaling_type', 'scaling_type_reason']:
        if f in r:
            core_params[f] = r[f]
    # Also keep scaling_type from identity if missing
    if 'scaling_type' not in core_params and 'scaling_type' in ident:
        core_params['scaling_type'] = ident['scaling_type']

    # Build inherited_params (Group 2: Наследуемые)
    fk_refs = r.get('fk_references', {}) or {}
    mat_id = fk_refs.get('material_id')
    tec_id = fk_refs.get('technology_id')

    material_resolved = resolve_fk_record(mat_id, materials_by_id, MATERIAL_INHERITED_FIELDS) if mat_id else None
    technology_resolved = resolve_fk_record(tec_id, technologies_by_id, TECHNOLOGY_INHERITED_FIELDS) if tec_id else None

    weakest_link = compute_weakest_link(r, material_resolved, technology_resolved)

    inherited_params = {
        'fk_references': {
            'material_id': mat_id,
            'technology_id': tec_id,
        },
        'material_resolved': material_resolved,
        'technology_resolved': technology_resolved,
        'weakest_link_inheritance': weakest_link,
    }

    # Build additional_params (Group 3: Дополнительные)
    additional_params = {}
    # Move existing groups
    if 'classification' in r:
        additional_params['classification'] = r['classification']
    if 'provenance' in r:
        additional_params['provenance'] = r['provenance']
    if 'degradation' in r:
        additional_params['degradation'] = r['degradation']
    # Build evolution group
    additional_params['evolution'] = {
        'chain_id': r.get('evolution_chain_id'),
        'diffs': r.get('evolution_diffs', []),
        'phase': r.get('evolution_phase', 'current'),
    }
    # Build verification group
    additional_params['verification'] = {
        'verified': r.get('verified', False),
        'verification_type': r.get('verification_type'),
    }
    if 'alternative_comparison' in r:
        additional_params['alternative_comparison'] = r['alternative_comparison']
    if 'ai_redesigned' in r:
        additional_params['ai_redesigned'] = r['ai_redesigned']
    if 'redesign_verification' in r:
        additional_params['redesign_verification'] = r['redesign_verification']
    # Preserve restructure metadata
    if '_restructured' in r:
        additional_params['_restructured'] = r['_restructured']
    if '_restructure_date' in r:
        additional_params['_restructure_date'] = r['_restructure_date']

    # Build new component record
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

    # Build lookup tables for materials and technologies
    materials_list = regs['materials']['records']
    technologies_list = regs['technologies']['records']

    # Convert lists to dict by id
    materials_by_id = {r.get('id'): r for r in materials_list}
    technologies_by_id = {r.get('id'): r for r in technologies_list}

    print(f"Total components: {len(components)}")
    print(f"Materials lookup: {len(materials_by_id)}")
    print(f"Technologies lookup: {len(technologies_by_id)}")

    migrated = 0
    errors = []
    weakest_link_populated = 0

    for i, r in enumerate(components):
        new_r, err = migrate_component(r, materials_by_id, technologies_by_id)
        if err:
            errors.append((i, r.get('identity', {}).get('id', ''), err))
            continue
        components[i] = new_r
        migrated += 1
        # Check if weakest_link was populated
        wl = new_r.get('inherited_params', {}).get('weakest_link_inheritance', {})
        if wl.get('lifetime_years_numeric') is not None or wl.get('confidence_score') is not None:
            weakest_link_populated += 1

    print()
    print("=" * 60)
    print("=== Migration summary ===")
    print(f"Migrated: {migrated}")
    print(f"Errors:   {len(errors)}")
    print(f"Components with populated weakest_link: {weakest_link_populated}")
    if errors:
        print()
        print("=== Errors ===")
        for i, cid, err in errors[:10]:
            print(f"  [{i}] {cid}: {err}")

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'split_component_params_3_groups',
        'description': 'Split component parameters into 3 groups: core_params (intrinsic physical parameters), inherited_params (FK-resolved material/technology properties + computed weakest-link inheritance), additional_params (auxiliary metadata: classification, provenance, degradation, evolution, verification, ai_redesigned).',
        'migrated_components': migrated,
        'components_with_weakest_link': weakest_link_populated,
        'group_structure': {
            'identity': 'identifier (id, name, subsystem_type, scaling_type) — not a parameter',
            'core_params': 'Group 1: Основные (intrinsic physical parameters)',
            'inherited_params': 'Group 2: Наследуемые (FK-resolved + computed weakest-link)',
            'additional_params': 'Group 3: Дополнительные (auxiliary metadata)',
        },
        'inherited_fields_from_material': MATERIAL_INHERITED_FIELDS,
        'inherited_fields_from_technology': TECHNOLOGY_INHERITED_FIELDS,
        'weakest_link_rules': {
            'lifetime_years_numeric': 'MIN of (component.degradation.lifetime_years_numeric, material.lifetime_years, technology.lifetime_years)',
            'confidence_score': 'MIN of (component.classification.confidence_score, material.confidence_score, technology.confidence_score)',
            'reality_status': 'WEAKEST (lowest priority: REAL > MODERN_ANALOGUE > CANONICAL > FICTIONAL)',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back (use indent=1 to match original archive formatting)
    print(f"\nWriting updated archive to {archive_path} ...")
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verification pass — show sample
    print()
    print("=== Verification pass ===")
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Verify structure of one component
    print()
    print("=== Sample: comp047 (FPSE Stirling) new structure ===")
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'comp047':
            print(json.dumps(r, indent=2, ensure_ascii=False)[:3500])
            break

    # Verify all components have 3 groups
    missing_groups = []
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        cid = ident.get('id', '')
        for grp in ['identity', 'core_params', 'inherited_params', 'additional_params']:
            if grp not in r:
                missing_groups.append((cid, grp))
    print()
    print(f"Components missing any of the 3 groups: {len(missing_groups)}")
    for cid, grp in missing_groups[:10]:
        print(f"  {cid}: missing {grp}")

    print("\nDone.")


if __name__ == '__main__':
    sys.exit(main() or 0)
