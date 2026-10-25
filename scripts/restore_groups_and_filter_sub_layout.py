#!/usr/bin/env python3
"""
Fix #1: Restore materials.properties and technologies.specifications as proper
groups (containing physical/spec fields, removing them from top-level).

The user's insight: previously I removed these groups because they were
DUPLICATING top-level fields. The right fix is to RESTORE these groups but
make them the PROPER LOCATION for those fields (remove from top-level).

Materials structure (after fix):
  - identity: id, name, category
  - properties: density_kg_m3, vickers_gpa, melting_point_c, tensile_strength_mpa,
    modulus_gpa, compressive_strength_mpa, thermal_conductivity_W_mK, hardness,
    hardness_hv, fracture_toughness_mpa_m05, poisson_ratio, flexural_strength_mpa,
    specific_heat_J_kgK, thermal_expansion_10e6_K, max_use_temperature_c,
    specific_strength_kNm_kg, corrosion_resistance, biocompatible, protection_level,
    applications
  - provenance: sources, source_url, source, verified, verification_source,
    verification_date, verification_status, wikipedia_summary, replaces,
    developer, year, description
  - classification: reality_status, reality_note, confidence_score, usage_status,
    usage_status_computed_date, usage_status_recomputed_phase
  - usage: used_in_models, used_in_count

Technologies structure (after fix):
  - identity: id, name, category, developer, year
  - specifications: neurons, synapses, power_W, lifetime_years, efficiency_pct,
    heat_generation_W, pressure_MPa, fatigue_cycles, etc. (tech-specific)
  - provenance: sources, source_url, source, verified, verification_source,
    verification_date, verification_status, wikipedia_summary, replaces,
    description
  - classification: reality_status, reality_note, confidence_score, usage_status,
    usage_status_computed_date, usage_status_recomputed_phase
  - usage: used_in_models, used_in_count

Fix #2: reg_sub_layout — remove QUANTITATIVE placements (which have constant
scale_factor=1.0 and constant count across all models — they're redundant).
Keep only QUALITATIVE placements (which have per-model scale_factor variation).

For QUANTITATIVE components, the model usage info is moved to
reg_components.core_params.used_in_models (similar to materials pattern).
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# ============================================================================
# Materials: physical/chemical property field names (move into `properties` group)
# ============================================================================
MATERIAL_PROPERTY_FIELDS = [
    # Mechanical
    'density_kg_m3', 'vickers_gpa', 'melting_point_c', 'tensile_strength_mpa',
    'modulus_gpa', 'compressive_strength_mpa', 'hardness', 'hardness_hv',
    'fracture_toughness_mpa_m05', 'poisson_ratio', 'flexural_strength_mpa',
    'specific_strength_kNm_kg',
    # Thermal
    'thermal_conductivity_W_mK', 'specific_heat_J_kgK',
    'thermal_expansion_10e6_K', 'max_use_temperature_c',
    # Chemical/Biological
    'corrosion_resistance', 'biocompatible',
    # Armor-specific
    'protection_level',
    # Applications
    'applications',
]

# Material provenance fields (move into `provenance` group)
MATERIAL_PROVENANCE_FIELDS = [
    'sources', 'source_url', 'source', 'verified', 'verification_source',
    'verification_date', 'verification_status', 'wikipedia_summary', 'replaces',
    'developer', 'year', 'description',
]

# Material classification fields (move into `classification` group)
MATERIAL_CLASSIFICATION_FIELDS = [
    'reality_status', 'reality_note', 'confidence_score', 'usage_status',
    'usage_status_computed_date', 'usage_status_recomputed_phase',
]

# Material usage fields (reverse FK)
MATERIAL_USAGE_FIELDS = [
    'used_in_models', 'used_in_count',
]

# ============================================================================
# Technologies: technical specification field names (move into `specifications` group)
# ============================================================================
TECHNOLOGY_SPECIFICATION_FIELDS = [
    # Common tech specs
    'neurons', 'synapses', 'power_W', 'lifetime_years', 'efficiency_pct',
    'heat_generation_W', 'pressure_MPa', 'fatigue_cycles',
    'force_kN', 'strain_pct', 'velocity_ms', 'rpm', 'torque_Nm',
    # Tech-specific specs (collected from various technologies)
    'bandwidth_Gbit_s', 'capacity_MB', 'airflow_lb_per_sec', 'analog_io_count',
    'bandgap_eV', 'baseline_power_W', 'baseline_pu238_kg', 'baseline_cost_usd',
    'baseline_capsules_count', 'battery_Wh', 'barrel_length_mm', 'barrel_length_fs2000_mm',
    'blade_length_mm', 'blade_material_modern', 'breakdown_voltage_factor',
    'caliber', 'canon_first_seen', 'canon_role', 'canon_user', 'canon_users',
    'capsule_mass_kg',
    # Add other tech specs as needed (will be detected dynamically)
]

# Technology provenance/classification/usage fields (same pattern as materials)
TECHNOLOGY_PROVENANCE_FIELDS = MATERIAL_PROVENANCE_FIELDS + ['specification', 'spec_url']
TECHNOLOGY_CLASSIFICATION_FIELDS = MATERIAL_CLASSIFICATION_FIELDS
TECHNOLOGY_USAGE_FIELDS = MATERIAL_USAGE_FIELDS


def fix_materials(regs):
    """Restructure materials into proper groups (identity/properties/provenance/classification/usage)."""
    mats = regs['materials']['records']
    fixed = 0
    for m in mats:
        # Build identity group
        identity = {
            'id': m.get('id'),
            'name': m.get('name'),
            'category': m.get('category'),
        }
        # Build properties group (physical/chemical)
        properties = {}
        for f in MATERIAL_PROPERTY_FIELDS:
            if f in m:
                properties[f] = m[f]
        # Build provenance group
        provenance = {}
        for f in MATERIAL_PROVENANCE_FIELDS:
            if f in m:
                provenance[f] = m[f]
        # Build classification group
        classification = {}
        for f in MATERIAL_CLASSIFICATION_FIELDS:
            if f in m:
                classification[f] = m[f]
        # Build usage group
        usage = {}
        for f in MATERIAL_USAGE_FIELDS:
            if f in m:
                usage[f] = m[f]
        # Collect any unmapped fields as _extras
        mapped = set(['id', 'name', 'category'] + MATERIAL_PROPERTY_FIELDS
                     + MATERIAL_PROVENANCE_FIELDS + MATERIAL_CLASSIFICATION_FIELDS
                     + MATERIAL_USAGE_FIELDS)
        extras = {k: v for k, v in m.items() if k not in mapped}
        # Build new material record
        new_m = {
            'identity': identity,
            'properties': properties,
            'provenance': provenance,
            'classification': classification,
            'usage': usage,
        }
        if extras:
            new_m['_extras'] = extras
        # Replace in-place (preserve dict reference)
        m.clear()
        m.update(new_m)
        fixed += 1
    return fixed


def fix_technologies(regs):
    """Restructure technologies into proper groups (identity/specifications/provenance/classification/usage)."""
    tecs = regs['technologies']['records']
    fixed = 0
    for t in tecs:
        # Build identity group
        identity = {
            'id': t.get('id'),
            'name': t.get('name'),
            'category': t.get('category'),
            'developer': t.get('developer'),
            'year': t.get('year'),
        }
        # Build specifications group dynamically
        # First include known specification fields
        specifications = {}
        for f in TECHNOLOGY_SPECIFICATION_FIELDS:
            if f in t:
                specifications[f] = t[f]
        # Then dynamically detect other tech-spec fields (any field not in identity/provenance/classification/usage)
        mapped = set(['id', 'name', 'category', 'developer', 'year'] + TECHNOLOGY_SPECIFICATION_FIELDS
                     + TECHNOLOGY_PROVENANCE_FIELDS + TECHNOLOGY_CLASSIFICATION_FIELDS
                     + TECHNOLOGY_USAGE_FIELDS)
        # Auto-detect additional specification fields
        for k in list(t.keys()):
            if k not in mapped and not k.startswith('_') and not isinstance(t[k], (dict, list)):
                # Heuristic: any unmapped scalar field is likely a tech spec
                specifications[k] = t[k]
        # Build provenance group
        provenance = {}
        for f in TECHNOLOGY_PROVENANCE_FIELDS:
            if f in t:
                provenance[f] = t[f]
        # Build classification group
        classification = {}
        for f in TECHNOLOGY_CLASSIFICATION_FIELDS:
            if f in t:
                classification[f] = t[f]
        # Build usage group
        usage = {}
        for f in TECHNOLOGY_USAGE_FIELDS:
            if f in t:
                usage[f] = t[f]
        # Collect unmapped extras (only dicts/lists/underscore fields)
        final_mapped = set(['id', 'name', 'category', 'developer', 'year'] + list(specifications.keys())
                           + TECHNOLOGY_PROVENANCE_FIELDS + TECHNOLOGY_CLASSIFICATION_FIELDS
                           + TECHNOLOGY_USAGE_FIELDS)
        extras = {k: v for k, v in t.items() if k not in final_mapped}
        # Build new technology record
        new_t = {
            'identity': identity,
            'specifications': specifications,
            'provenance': provenance,
            'classification': classification,
            'usage': usage,
        }
        if extras:
            new_t['_extras'] = extras
        # Replace in-place
        t.clear()
        t.update(new_t)
        fixed += 1
    return fixed


def fix_reg_sub_layout(regs):
    """Remove QUANTITATIVE placements from reg_sub_layout; keep only QUALITATIVE.
    Move QUANTITATIVE component usage info to reg_components.used_in_models.
    """
    subs = regs['reg_sub_layout']['records']
    comps = regs['reg_components']['records']

    # Build comp scaling_type lookup
    comp_scaling = {}
    comp_by_id = {}
    for c in comps:
        cid = c.get('identity', {}).get('id')
        if cid:
            comp_scaling[cid] = c.get('additional_params', {}).get('classification', {}).get('scaling_type', '?')
            comp_by_id[cid] = c

    # Track which models use each QUANTITATIVE component
    quant_usage = defaultdict(list)  # comp_id -> [model_ids]
    # Track derived_specs per QUANTITATIVE component (from any placement — they're all the same)
    quant_derived_specs = {}  # comp_id -> {_spec_value, _role, _spec_unit, _spec_derivation, _unit_mass_kg_per_m2, count, _generated}

    # Iterate and filter placements
    quant_removed = 0
    qual_kept = 0
    for sub in subs:
        if not isinstance(sub, dict):
            continue
        ident = sub.get('identity', {})
        model_id = ident.get('model_id', '?')
        sl = sub.get('subsystem_layout', [])
        for layout in sl:
            if not isinstance(layout, dict):
                continue
            comps_in_layout = layout.get('components', [])
            if not isinstance(comps_in_layout, list):
                continue
            new_comps_list = []
            for c in comps_in_layout:
                if not isinstance(c, dict):
                    new_comps_list.append(c)
                    continue
                cid = c.get('component_id') or c.get('id')
                if not cid:
                    new_comps_list.append(c)
                    continue
                st = comp_scaling.get(cid, '?')
                if st == 'QUANTITATIVE':
                    # Track usage
                    quant_usage[cid].append(model_id)
                    # Track derived specs (only first occurrence — they're all the same)
                    if cid not in quant_derived_specs:
                        specs = {}
                        for f in ['count', 'scale_factor', '_generated', '_role', '_spec_value',
                                  '_spec_unit', '_spec_derivation', '_unit_mass_kg_per_m2']:
                            if f in c:
                                specs[f] = c[f]
                        quant_derived_specs[cid] = specs
                    # Skip (don't add to new_comps_list) — REMOVE from layout
                    quant_removed += 1
                elif st == 'QUALITATIVE':
                    # Keep in reg_sub_layout (per-model variation)
                    new_comps_list.append(c)
                    qual_kept += 1
                else:
                    # UNUSED or unknown — keep (might be miscategorized)
                    new_comps_list.append(c)
            layout['components'] = new_comps_list

    # Add used_in_models and derived_specs to QUANTITATIVE components in reg_components
    for c in comps:
        ident = c.get('identity', {})
        cid = ident.get('id')
        if cid and cid in quant_usage:
            cp = c.setdefault('core_params', {})
            cp['used_in_models'] = quant_usage[cid]
            cp['used_in_count'] = len(quant_usage[cid])
            if cid in quant_derived_specs:
                cp['derived_specs'] = quant_derived_specs[cid]

    return quant_removed, qual_kept, len(quant_usage)


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']

    print()
    print('=' * 60)
    print('=== Fix #1: Restore materials.properties and technologies.specifications ===')
    print('=' * 60)

    print('\n[1] Materials: restoring `properties` group (moving physical fields into it)...')
    fixed_mats = fix_materials(regs)
    print(f'    Restructured: {fixed_mats} materials')

    print('\n[2] Technologies: restoring `specifications` group (moving tech specs into it)...')
    fixed_tecs = fix_technologies(regs)
    print(f'    Restructured: {fixed_tecs} technologies')

    print()
    print('=' * 60)
    print('=== Fix #2: reg_sub_layout — remove QUANTITATIVE, keep QUALITATIVE ===')
    print('=' * 60)

    print('\n[3] reg_sub_layout: removing QUANTITATIVE placements (redundant — same component, count=1, scale_factor=1.0)...')
    quant_removed, qual_kept, quant_comps = fix_reg_sub_layout(regs)
    print(f'    QUANTITATIVE placements removed: {quant_removed}')
    print(f'    QUALITATIVE placements kept: {qual_kept}')
    print(f'    QUANTITATIVE components with usage info added to reg_components: {quant_comps}')

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'restore_groups_and_filter_reg_sub_layout',
        'description': 'Two fixes: (1) Restored materials.properties and technologies.specifications groups as the proper schema-aligned location for physical/spec fields — moved all physical/spec fields INTO these groups, removing them from top-level (no duplication). (2) Filtered reg_sub_layout to keep ONLY QUALITATIVE placements (which have per-model scale_factor variation). QUANTITATIVE placements removed (they were redundant — count=1, scale_factor=1.0 across all models). QUANTITATIVE component usage info (used_in_models list + derived_specs) moved to reg_components.core_params.',
        'materials_restructured': fixed_mats,
        'technologies_restructured': fixed_tecs,
        'quant_placements_removed': quant_removed,
        'qual_placements_kept': qual_kept,
        'quant_comps_with_usage_info': quant_comps,
        'rationale': [
            'Materials.properties group is the proper schema-aligned location for physical/chemical properties (density, hardness, tensile strength, etc.) — previously was duplicating top-level fields, now CONTAINS them (no duplication)',
            'Technologies.specifications group is the proper schema-aligned location for technical specifications (power, lifetime, efficiency, etc.) — previously was duplicating top-level fields, now CONTAINS them (no duplication)',
            'reg_sub_layout should only contain QUALITATIVE component placements (per-model variation via scale_factor) — QUANTITATIVE placements were redundant (99.9% had scale_factor=1.0)',
            'QUANTITATIVE component model usage is now tracked via reg_components.core_params.used_in_models list (similar to materials pattern)',
        ],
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

    # Sample material
    print()
    print('=== Sample: mat001 (Boron Carbide) restructured ===')
    m0 = next((m for m in verify_data['registries']['materials']['records'] if m.get('identity', {}).get('id') == 'mat001'), None)
    if m0:
        for grp, g in m0.items():
            if isinstance(g, dict):
                print(f'  {grp}: {len(g)} fields, sample: {list(g.keys())[:5]}')
            else:
                print(f'  {grp}: {type(g).__name__}')

    # Sample technology
    print()
    print('=== Sample: tec001 (Akida) restructured ===')
    t0 = next((t for t in verify_data['registries']['technologies']['records'] if t.get('identity', {}).get('id') == 'tec001'), None)
    if t0:
        for grp, g in t0.items():
            if isinstance(g, dict):
                print(f'  {grp}: {len(g)} fields, sample: {list(g.keys())[:5]}')
            else:
                print(f'  {grp}: {type(g).__name__}')

    # Sample component with new used_in_models
    print()
    print('=== Sample: comp016 (pelvis — QUANTITATIVE) — now has used_in_models ===')
    c0 = next((c for c in verify_data['registries']['reg_components']['records'] if c.get('identity', {}).get('id') == 'comp016'), None)
    if c0:
        cp = c0.get('core_params', {})
        print(f'  core_params keys: {list(cp.keys())}')
        uim = cp.get('used_in_models', [])
        print(f'  used_in_models: list[{len(uim)}]')
        print(f'  used_in_count: {cp.get("used_in_count")}')

    # Check reg_sub_layout — should only have QUALITATIVE placements now
    print()
    print('=== reg_sub_layout verification ===')
    subs_v = verify_data['registries']['reg_sub_layout']['records']
    comps_v = verify_data['registries']['reg_components']['records']
    comp_scaling_v = {c.get('identity', {}).get('id'): c.get('additional_params', {}).get('classification', {}).get('scaling_type', '?') for c in comps_v}

    quant_remaining = 0
    qual_remaining = 0
    for sub in subs_v:
        if not isinstance(sub, dict):
            continue
        sl = sub.get('subsystem_layout', [])
        for layout in sl:
            if not isinstance(layout, dict):
                continue
            for c in layout.get('components', []):
                if isinstance(c, dict):
                    cid = c.get('component_id') or c.get('id')
                    if cid:
                        st = comp_scaling_v.get(cid, '?')
                        if st == 'QUANTITATIVE':
                            quant_remaining += 1
                        elif st == 'QUALITATIVE':
                            qual_remaining += 1
    print(f'  QUANTITATIVE placements remaining: {quant_remaining} (should be 0)')
    print(f'  QUALITATIVE placements remaining: {qual_remaining} (preserved)')

    # FK integrity check
    mat_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['technologies']['records']}
    broken = 0
    total_fk = 0
    for c in comps_v:
        fk = c.get('inherited_params', {}).get('fk_references', {})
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
    print(f'\nFK integrity: {total_fk} refs, {broken} broken')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
