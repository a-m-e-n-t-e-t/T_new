#!/usr/bin/env python3
"""
Convert single material_id/technology_id FK to material_ids/technology_ids arrays.

User insight: materials should be an array of references, technologies possibly too.
This makes sense for components with multiple materials/technologies (multi-layer
armor, McKibben muscles with Ti+Kevlar, cardiac valves with LLZO+ZTA+Si, etc.).

Schema v2.0.2 already defines:
- material_id (single primary FK)
- additional_material_ids (array — already in 87 components)
- alternative_material_ids (array — in 2 components)
- technology_id (single primary FK)
- additional_technology_ids (array — in 7 components)
- alternative_technology_ids (array — in 2 components)

This script UNIFIES all material references into a single `material_ids` array
and all technology references into a single `technology_ids` array.

Migration:
1. material_id + additional_material_ids + alternative_material_ids → material_ids (array)
   - Deduplicate (remove repeats)
   - Preserve order: primary first, then additional, then alternative
2. Same for technology
3. Update material_resolved to be array of resolved records
4. Update weakest_link_inheritance to consider ALL materials in the array
5. For multi-material components (comp004-008, etc.), populate material_ids
   with all materials mentioned in default_material_str (already done via
   additional_material_ids)

Field structure changes:
  Before:
    fk_references: {
      material_id: "mat027",  # single
      technology_id: "tec005",  # single
      additional_material_ids: ["mat001", "mat004", ...],
      additional_technology_ids: [...],
      alternative_material_ids: [...],
      alternative_technology_ids: [...]
    }
    material_resolved: {...}  # single resolved record
    weakest_link_inheritance: {MIN of component + 1 material + 1 tech}

  After:
    fk_references: {
      material_ids: ["mat027", "mat001", "mat004", ...],  # array
      technology_ids: ["tec005", ...],  # array
      primary_material_index: 0,  # which array entry is primary
      primary_technology_index: 0
    }
    material_resolved: [...]  # array of resolved records
    technology_resolved: [...]
    weakest_link_inheritance: {MIN of component + ALL materials + ALL techs}
"""

import json
import sys
import re
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

MATERIAL_INHERITED_FIELDS = [
    'id', 'name', 'category', 'density_kg_m3', 'vickers_gpa',
    'tensile_strength_mpa', 'melting_point_c', 'protection_level',
    'reality_status', 'confidence_score', 'lifetime_years',
]

TECHNOLOGY_INHERITED_FIELDS = [
    'id', 'name', 'category', 'developer', 'year',
    'power_W', 'lifetime_years', 'efficiency_pct',
    'reality_status', 'confidence_score',
]


def resolve_fk_record(fk_id, records_by_id, fields_to_inherit):
    """Resolve FK to a record and return only the inherited fields."""
    if not fk_id:
        return None
    r = records_by_id.get(fk_id)
    if r is None:
        return None
    resolved = {}
    for f in fields_to_inherit:
        if f in r:
            resolved[f] = r[f]
    return resolved


def numeric_lifetime(value):
    """Extract numeric lifetime from string."""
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


def compute_weakest_link_array(component, materials_resolved, technologies_resolved):
    """Compute weakest-link inheritance considering ALL materials and technologies in arrays.

    Rules:
    - lifetime_years_numeric: MIN of (component, ALL materials, ALL technologies)
    - confidence_score: MIN of (component, ALL materials, ALL technologies)
    - reality_status: WEAKEST (lowest priority across all sources)
    """
    lifetimes = []
    confidences = []
    realities = []

    degr = component.get('additional_params', {}).get('degradation', {}) or {}
    life_num = degr.get('lifetime_years_numeric')
    if life_num is not None:
        lifetimes.append(('component', numeric_lifetime(life_num)))

    # Add ALL materials
    for i, m in enumerate(materials_resolved):
        if m:
            mat_life = m.get('lifetime_years')
            if mat_life is not None:
                lifetimes.append((f'material[{i}]', numeric_lifetime(mat_life)))

    # Add ALL technologies
    for i, t in enumerate(technologies_resolved):
        if t:
            tec_life = t.get('lifetime_years')
            if tec_life is not None:
                lifetimes.append((f'technology[{i}]', numeric_lifetime(tec_life)))

    cls = component.get('additional_params', {}).get('classification', {}) or {}
    comp_conf = cls.get('confidence_score')
    if comp_conf is not None:
        confidences.append(('component', comp_conf))

    for i, m in enumerate(materials_resolved):
        if m:
            mat_conf = m.get('confidence_score')
            if mat_conf is not None:
                confidences.append((f'material[{i}]', mat_conf))

    for i, t in enumerate(technologies_resolved):
        if t:
            tec_conf = t.get('confidence_score')
            if tec_conf is not None:
                confidences.append((f'technology[{i}]', tec_conf))

    reality_priority = {
        'REAL': 4, 'MODERN_ANALOGUE': 3, 'CANONICAL': 2,
        'FICTIONAL': 1, 'CANON_REFERENCE': 2, 'CANON': 2,
        'SPECULATIVE': 1,
    }
    comp_rs = cls.get('reality_status')
    if comp_rs:
        realities.append(('component', comp_rs, reality_priority.get(comp_rs, 0)))

    for i, m in enumerate(materials_resolved):
        if m:
            mat_rs = m.get('reality_status')
            if mat_rs:
                realities.append((f'material[{i}]', mat_rs, reality_priority.get(mat_rs, 0)))

    for i, t in enumerate(technologies_resolved):
        if t:
            tec_rs = t.get('reality_status')
            if tec_rs:
                realities.append((f'technology[{i}]', tec_rs, reality_priority.get(tec_rs, 0)))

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


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    comps = regs['reg_components']['records']
    mats = regs['materials']['records']
    tecs = regs['technologies']['records']

    # Build lookups (flattened for resolution)
    materials_by_id = {}
    for m in mats:
        ident = m.get('identity', {})
        mid = ident.get('id')
        if mid:
            flat = dict(m)
            flat.update(ident)
            flat.update(m.get('properties', {}))
            materials_by_id[mid] = flat

    technologies_by_id = {}
    for t in tecs:
        ident = t.get('identity', {})
        tid = ident.get('id')
        if tid:
            flat = dict(t)
            flat.update(ident)
            flat.update(t.get('specifications', {}))
            technologies_by_id[tid] = flat

    print(f'\nTotal components: {len(comps)}')

    # Stats
    multi_mat_count = 0
    multi_tec_count = 0
    total_material_refs = 0
    total_technology_refs = 0

    migrated = 0
    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if not isinstance(fk, dict):
            fk = {}
            inh['fk_references'] = fk

        # Build unified material_ids array (preserving order, deduplicating)
        material_ids = []
        primary_material_id = fk.get('material_id')

        # Add primary first
        if primary_material_id:
            material_ids.append(primary_material_id)

        # Add additional_material_ids (deduplicate)
        additional_mats = fk.get('additional_material_ids', [])
        if isinstance(additional_mats, list):
            for mid in additional_mats:
                if mid and mid not in material_ids:
                    material_ids.append(mid)

        # Add alternative_material_ids (deduplicate)
        alternative_mats = fk.get('alternative_material_ids', [])
        if isinstance(alternative_mats, list):
            for mid in alternative_mats:
                if mid and mid not in material_ids:
                    material_ids.append(mid)

        # Same for technologies
        technology_ids = []
        primary_tec_id = fk.get('technology_id')
        if primary_tec_id:
            technology_ids.append(primary_tec_id)

        additional_tecs = fk.get('additional_technology_ids', [])
        if isinstance(additional_tecs, list):
            for tid in additional_tecs:
                if tid and tid not in technology_ids:
                    technology_ids.append(tid)

        alternative_tecs = fk.get('alternative_technology_ids', [])
        if isinstance(alternative_tecs, list):
            for tid in alternative_tecs:
                if tid and tid not in technology_ids:
                    technology_ids.append(tid)

        # Remove old single-id fields and array fields; replace with unified arrays
        # Preserve backward compatibility by keeping primary_*_index
        new_fk = {
            'material_ids': material_ids,
            'primary_material_index': 0 if primary_material_id else None,
            'technology_ids': technology_ids,
            'primary_technology_index': 0 if primary_tec_id else None,
        }
        # Clear old fields
        for old_field in ['material_id', 'technology_id',
                          'additional_material_ids', 'additional_technology_ids',
                          'alternative_material_ids', 'alternative_technology_ids']:
            if old_field in fk:
                del fk[old_field]
        # Update fk with new structure (preserving any other fields)
        fk.update(new_fk)

        # Update material_resolved and technology_resolved to be arrays
        materials_resolved = []
        for mid in material_ids:
            resolved = resolve_fk_record(mid, materials_by_id, MATERIAL_INHERITED_FIELDS)
            materials_resolved.append(resolved)

        technologies_resolved = []
        for tid in technology_ids:
            resolved = resolve_fk_record(tid, technologies_by_id, TECHNOLOGY_INHERITED_FIELDS)
            technologies_resolved.append(resolved)

        inh['material_resolved'] = materials_resolved
        inh['technology_resolved'] = technologies_resolved

        # Recompute weakest_link with all materials/techs in arrays
        weakest_link = compute_weakest_link_array(c, materials_resolved, technologies_resolved)
        inh['weakest_link_inheritance'] = weakest_link

        # Stats
        if len(material_ids) > 1:
            multi_mat_count += 1
        if len(technology_ids) > 1:
            multi_tec_count += 1
        total_material_refs += len(material_ids)
        total_technology_refs += len(technology_ids)
        migrated += 1

    print(f'\n=== Migration summary ===')
    print(f'Migrated: {migrated}')
    print(f'Components with multiple materials: {multi_mat_count}')
    print(f'Components with multiple technologies: {multi_tec_count}')
    print(f'Total material references: {total_material_refs}')
    print(f'Total technology references: {total_technology_refs}')
    print(f'Average materials per component: {total_material_refs/len(comps):.2f}')
    print(f'Average technologies per component: {total_technology_refs/len(comps):.2f}')

    # Show sample multi-material component
    print()
    print('=== Sample: comp004 (multi-layer armor — 4 materials) ===')
    for c in comps:
        if c.get('identity', {}).get('id') == 'comp004':
            inh = c.get('inherited_params', {})
            fk = inh.get('fk_references', {})
            print(f'  material_ids: {fk.get("material_ids")}')
            print(f'  primary_material_index: {fk.get("primary_material_index")}')
            mats_resolved = inh.get('material_resolved', [])
            print(f'  material_resolved: array of {len(mats_resolved)} records')
            for i, m in enumerate(mats_resolved):
                if m:
                    print(f'    [{i}] {m.get("id")}: {m.get("name")}, density={m.get("density_kg_m3")}')
            wl = inh.get('weakest_link_inheritance', {})
            print(f'  weakest_link:')
            print(f'    lifetime: {wl.get("lifetime_years_numeric")} (source: {wl.get("lifetime_source")})')
            print(f'    confidence: {wl.get("confidence_score")} (source: {wl.get("confidence_source")})')
            print(f'    reality: {wl.get("reality_status")} (source: {wl.get("reality_source")})')
            break

    # Show single-material component for comparison
    print()
    print('=== Sample: comp001 (single material — Ti-6Al-4V) ===')
    for c in comps:
        if c.get('identity', {}).get('id') == 'comp001':
            inh = c.get('inherited_params', {})
            fk = inh.get('fk_references', {})
            print(f'  material_ids: {fk.get("material_ids")}')
            print(f'  technology_ids: {fk.get("technology_ids")}')
            mats_resolved = inh.get('material_resolved', [])
            print(f'  material_resolved: array of {len(mats_resolved)} records')
            for i, m in enumerate(mats_resolved):
                if m:
                    print(f'    [{i}] {m.get("id")}: {m.get("name")}')
            break

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'convert_fk_to_array',
        'description': 'Converted single material_id/technology_id FK fields to material_ids/technology_ids arrays. Unified primary + additional + alternative references into single arrays. Updated material_resolved and technology_resolved to be arrays. Recomputed weakest_link_inheritance to consider ALL materials and ALL technologies in arrays (MIN of component + all materials + all technologies).',
        'components_migrated': migrated,
        'components_with_multiple_materials': multi_mat_count,
        'components_with_multiple_technologies': multi_tec_count,
        'total_material_references': total_material_refs,
        'total_technology_references': total_technology_refs,
        'avg_materials_per_component': round(total_material_refs/len(comps), 2),
        'avg_technologies_per_component': round(total_technology_refs/len(comps), 2),
        'rationale': 'Multi-material components (multi-layer armor comp004-008 with Ti-MMC+WC-Co+CP-Ti+W-Ni-Fe, McKibben muscles with Ti+Kevlar, cardiac valves with LLZO+ZTA+Si) need multiple material references. Schema v2.0.2 already defined additional_material_ids/alternative_material_ids arrays, but they were stored separately from primary material_id. Unified into single material_ids array for cleaner access.',
        'field_structure': {
            'before': 'fk_references: {material_id (single), additional_material_ids (array), alternative_material_ids (array), technology_id, additional_technology_ids, alternative_technology_ids}',
            'after': 'fk_references: {material_ids (unified array), primary_material_index, technology_ids (unified array), primary_technology_index}',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verification
    print()
    print('=== Verification pass ===')
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    # Check no old fields remain
    old_field_count = 0
    for c in verify_data['registries']['reg_components']['records']:
        fk = c.get('inherited_params', {}).get('fk_references', {})
        for old_field in ['material_id', 'technology_id',
                          'additional_material_ids', 'additional_technology_ids',
                          'alternative_material_ids', 'alternative_technology_ids']:
            if old_field in fk:
                old_field_count += 1
                if old_field_count <= 3:
                    print(f'  Old field still present: {c.get("identity", {}).get("id")}.{old_field}')
    print(f'Old FK fields remaining: {old_field_count} (should be 0)')

    # FK integrity check
    mat_ids_set = {r.get('identity', {}).get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids_set = {r.get('identity', {}).get('id') for r in verify_data['registries']['technologies']['records']}
    broken = 0
    total_fk = 0
    for c in verify_data['registries']['reg_components']['records']:
        fk = c.get('inherited_params', {}).get('fk_references', {})
        for mid in fk.get('material_ids', []):
            total_fk += 1
            if mid not in mat_ids_set:
                broken += 1
        for tid in fk.get('technology_ids', []):
            total_fk += 1
            if tid not in tec_ids_set:
                broken += 1
    print(f'Total FK refs: {total_fk}')
    print(f'Broken FK refs: {broken}')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
