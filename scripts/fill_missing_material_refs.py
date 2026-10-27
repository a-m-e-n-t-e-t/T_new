#!/usr/bin/env python3
"""
Fill in missing material_id FK references for components based on
default_material_str pattern matching.

Strategy:
- For each component without material_id, examine default_material_str
- If a clear material match is found, assign the material_id
- For purely electronic components (chips, sensors, modules) where the
  "material" is a complex assembly (e.g., "BrainChip Akida 2 (1.2M neurons)"),
  leave material_id empty (these are not single-material components)
- After assignment, recompute material_resolved and weakest_link_inheritance

Materials mapping (based on default_material_str patterns):
- "Ti-6Al-4V" → mat002 (Ti-6Al-4V Grade 5)
- "Ti-6Al-4V+3%Ta" → mat029
- "Ti-MMC" → mat027
- "TiC" → mat030
- "Steel 45" / "M5 bolt" / "M8 bolt" / "weld" / "Steel" → mat010 (Steel 45)
- "Steel Ст3" / "Steel plate" → mat009 (Steel Ст3)
- "Al" / "Aluminum" → mat031 (Aluminum fin 6061-T6) for fins/radiators,
  mat046 (Aluminum 7075-T6) for structural
- "Cu" / "Copper" → mat032 (Copper heat pipe) — only copper material
- "Kevlar" → mat053 (Kevlar)
- "Silicone" / "Rubber damper" → mat017 (Silicone Rubber)
- "PVC" / polymer → mat107 (PTFE Teflon) as closest polymer
- "Adhesive" / "Epoxy" → mat106 (Epoxy adhesive)
- "Hyper-alloy" / "Westinghouse M-25" → mat008 (Hyper-alloy canonical)
- "Enduralloy" → mat025
- "PCB" → mat106 (Epoxy) — FR-4 is glass-reinforced epoxy
- "12-gauge shotgun" → mat010 (Steel 45)
- "Ti-6Al-4V combat knife" → mat002

Components WITHOUT material assignment (intentionally left empty):
- Electronic chips (Akida, ARM, BAE RAD5545): complex semiconductor assembly
- Sensors (GPS, IMU, FLIR, LiDAR, MEMS): complex multi-material modules
- Communication modules (Iridium, XBee, Starlink, Silvus, XMind): complex
- Research-grade actuators (HASEL, Empa, Stanford): complex multi-material
- Plasma/energy weapons (M-25, plasma cannon, railgun, fiber laser, HPM): complex
- Bio-engineering (CRISPR, PFC, Th-232 reactor): biological, no single material
"""

import json
import sys
import re
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Material patterns (in priority order — first match wins)
# Each entry: (regex_pattern, material_id, comment)
MATERIAL_PATTERNS = [
    # Specific Ti alloys
    (r'Ti-6Al-4V\+3%Ta', 'mat029', 'Ti-6Al-4V+3%Ta'),
    (r'Ti-6Al-4V/TiC', 'mat030', 'Ti-6Al-4V/TiC MMC'),
    (r'Ti-MMC', 'mat027', 'Ti-MMC'),
    (r'Ti-6Al-4V', 'mat002', 'Ti-6Al-4V Grade 5'),
    (r'CP-Ti|Commercially Pure Ti', 'mat050', 'CP-Ti'),
    (r'SLM 3D-printed Ti|SLM Ti', 'mat072', 'SLM Ti-6Al-4V'),
    (r'TiC\b', 'mat063', 'Titanium Carbide'),
    (r'TiN', 'mat064', 'Titanium Nitride coating'),

    # Steels
    (r'Steel 45|ГОСТ 1050', 'mat010', 'Steel 45'),
    (r'Steel Ст3|ГОСТ 380|Steel plate', 'mat009', 'Steel Ст3'),
    (r'M\d bolt|M5 bolt|M8 bolt|bolt\+nut|bolt', 'mat010', 'Steel bolt (Steel 45)'),
    (r'Seam weld|weld', 'mat010', 'Weld (Steel 45)'),
    (r'Steel(?:\s|$|[+,)])', 'mat010', 'Steel (default to Steel 45)'),

    # Aluminum
    (r'Aluminum fin|Al radiator|Al heatsink|Al fin|Aluminum fin', 'mat031', 'Aluminum fin 6061-T6'),
    (r'Al\s*bracket|Al enclosure|Aluminum 7075|7075-T6', 'mat046', 'Aluminum 7075-T6'),
    (r'\bAl\b(?!\w)', 'mat031', 'Aluminum (default to 6061-T6)'),

    # Copper
    (r'\bCu\b|Copper|copper', 'mat032', 'Copper'),

    # Kevlar
    (r'Kevlar XP|Kevlar\s+XP', 'mat081', 'Kevlar XP 600D'),
    (r'Kevlar', 'mat053', 'Kevlar'),

    # Rubbers / elastomers
    (r'Rubber damper|EPDM', 'mat120', 'EPDM rubber (for dampers)'),
    (r'Silicone|High-density rubber|High-friction silicone', 'mat017', 'Silicone Rubber'),
    (r'Viton|FKM', 'mat018', 'FKM Viton'),

    # Polymers
    (r'PVC|XLPE|PTFE|Teflon', 'mat107', 'PTFE Teflon (polymer)'),
    (r'Adhesive|Epoxy', 'mat106', 'Epoxy adhesive'),
    (r'FR-4|PCB', 'mat106', 'FR-4 PCB (epoxy-based)'),
    (r'Parylene', 'mat016', 'Parylene C'),
    (r'PEEK|Polyetheretherketone', 'mat057', 'PEEK'),
    (r'Polyurethane', 'mat034', 'Polyurethane + Kevlar'),

    # Hyper-alloy / Enduralloy (canon materials)
    (r'Hyper-alloy|Westinghouse M-25|M-25 plasma', 'mat008', 'Hyper-alloy (canonical)'),
    (r'Enduralloy', 'mat025', 'Enduralloy'),

    # Composites
    (r'CFRP|Toray|Carbon Fiber', 'mat006', 'CFRP Toray'),
    (r'UHMWPE', 'mat066', 'UHMWPE'),
    (r'Dyneema', 'mat004', 'UHMWPE Dyneema'),

    # Refractory
    (r'Inconel 625|Inconel-625', 'mat052', 'Inconel 625'),
    (r'Inconel 718', 'mat100', 'Inconel 718'),
    (r'MarM-247', 'mat055', 'MarM-247 Ni superalloy'),
    (r'Ta-10W|Tantalum-10', 'mat003', 'Ta-10W'),
    (r'W-Ni-Fe|Tungsten-Nickel-Iron', 'mat005', 'W-Ni-Fe'),

    # Ceramics
    (r'B4C|Boron Carbide', 'mat001', 'Boron Carbide'),
    (r'WC-Co|Tungsten Carbide', 'mat068', 'WC-Co'),
    (r'SiC|Silicon Carbide', 'mat099', 'SiC Monocrystalline'),
    (r'ZTA|Zirconia Toughened', 'mat075', 'ZTA'),

    # Liquid metals / fluids
    (r'Gallinstan', 'mat007', 'Gallinstan'),
    (r'Hydraulic Fluid|hydraulic fluid', 'mat122', 'Hydraulic Fluid'),
    (r'Coolant', 'mat122', 'Coolant (closest: Hydraulic Fluid water-glycol)'),

    # Actuators
    (r'Nitinol|NiTi|Ni-Ti', 'mat022', 'Nitinol SMA'),
    (r'PVDF-TrFE', 'mat058', 'PVDF-TrFE-CFE terpolymer'),

    # Radioisotopes
    (r'Pu-238|Plutonium-238', 'mat059', 'Pu-238'),
    (r'Am-241|Americium-241', 'mat047', 'Am-241'),
    (r'Sr-90|Strontium-90', 'mat060', 'Sr-90'),
    (r'Ni-63|Nickel-63', 'mat056', 'Ni-63'),
    (r'Th-232|Thorium-232', 'mat073', 'Th-232'),
    (r'Po-210|Polonium-210', 'mat094', 'Po-210'),

    # Semiconductors
    (r'FD-SOI|Silicon-on-Insulator', 'mat087', 'FD-SOI'),
    (r'GR801 RISC-V', 'mat035', 'GR801 rad-hard SoC'),
    (r'SOT-MRAM', 'mat036', 'SOT-MRAM'),
    (r'Triple Modular Redundant|TMR', 'mat037', 'TMR flip-flops'),

    # Thermoelectric
    (r'Bi2Te3|Bismuth Telluride', 'mat078', 'Bi2Te3 TEG'),
    (r'Mg3Sb2|Magnesium Antimonide', 'mat079', 'Mg3Sb2'),
    (r'SiGe', 'mat078', 'SiGe (closest: Bi2Te3 TEG)'),  # Closest thermoelectric
]

# Components that should NOT have material_id (purely electronic, biological, or complex)
NO_MATERIAL_NEEDED_PATTERNS = [
    r'BrainChip|Akida|ARM Cortex|BAE RAD5545|RISC-V',
    r'u-blox|GPS|GNSS|IMU|BNO085|FLIR Lepton|Velodyne|LiDAR|MEMS microphone|Maxbotix',
    r'Iridium SBD|XBee|ZigBee|Starlink|Silvus|XMind|Free-space optical',
    r'AN/APX-119|IFF transponder|satellite',
    r'HASEL|Empa|Stanford|SLAC|magnetorheological',
    r'metasmurface|metasurface|optical metasurface',
    r'CRISPR|PON1|HLA-G|OR2J3|olfactory|brain|neural|BrainCo',
    r'Perftoran|PFC blood|PFC lung|alveolar|kidney|spleen|liver|pancreas|heart',
    r'Thorium reactor|Th-232 reactor|reactor',
    r'railgun|coilgun|HPM|fiber laser|plasma cannon|plasma rifle',
    r'M-25 plasma|Westinghouse',
    r'Brushless DC fan|servo actuator|sub-micro servo|ducted fan',
    r'Maxon EC|Parker|Boston Dynamics|Energica',
    r'BLDC controller|Thrust bearing|mounting_bracket',
    r'servo_control_surface|micro_servo|trigger_actuator',
    r'coolant pump|hydraulic cylinder|hydraulic pump',
    r'Industrial servo|Slewing ring|hydraulic jaw|propulsion pump',
    r'micro_brushless|turret rotation|turret servo',
    r'antenna_array|gps_module|iff_transponder|iridium_sat|xbee_zigbee',
    r'rf_cable|module_enclosure|junction_box|cable_gland',
    r'data_connectors|wiring_harness|power_bus_bar|hydraulic_hose',
    r'Anodisc 47 heat exchanger|heat exchanger',
    r'sub-dermal IR|bone conduction|AKG|nanomesh|IMU nodes',
    r'cardiac|composite_valves|bio-silicon|basal membrane|bio_filter',
    r'artificial_heart|backup_heart|spleen|pancreas_biosensor|brain_chip',
    r'cyber_brain|brain_cocoon|brain_co|neurointerface|6g_uplink',
    r'vertebrae|ribcage|pelvis|long_bones|spine|skull',
    r'm25_plasma|m25_plus|m25_plasma_plus|skynet_cannon',
    r'm134_minigun|arm_gatling|gatling|self_is_ppc|twin_plasma',
    r'fpse_stirling_v3|nextgen_rtg',
    r'US Navy railgun|IPG 10 kW|Coherent combined|Active Fiber Systems|Sandia pulsed|Lockheed Martin Compact',
    r'Barrel|magazine|loading_drive|enclosure|optics|iron sight',
    r'Innoviz|Ouster|TI AWR|Anokiwave|Northrop Grumman SIENS|FLIR NYX',
    r'controller|bearing|mounting',
]


def should_skip_component(mat_str):
    """Check if component should NOT have material_id (purely electronic/complex)."""
    for pat in NO_MATERIAL_NEEDED_PATTERNS:
        if re.search(pat, mat_str, re.IGNORECASE):
            return True
    return False


def match_material(mat_str):
    """Match default_material_str to a material_id using patterns."""
    if not mat_str:
        return None, None
    for pat, mid, comment in MATERIAL_PATTERNS:
        if re.search(pat, mat_str, re.IGNORECASE):
            return mid, comment
    return None, None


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
            # Get value (potentially nested in 'identity' or 'properties')
            ident = r.get('identity', {})
            props = r.get('properties', {})
            if f in ident:
                resolved[f] = ident[f]
            elif f in props:
                resolved[f] = props[f]
            elif f in r:
                resolved[f] = r[f]
    return resolved


MATERIAL_INHERITED_FIELDS = [
    'id', 'name', 'category', 'density_kg_m3', 'vickers_gpa',
    'tensile_strength_mpa', 'melting_point_c', 'protection_level',
    'reality_status', 'confidence_score', 'lifetime_years',
]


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


def compute_weakest_link(component, material_resolved, technology_resolved):
    """Compute weakest-link inheritance values."""
    lifetimes = []
    confidences = []
    realities = []

    degr = component.get('additional_params', {}).get('degradation', {}) or {}
    life_num = degr.get('lifetime_years_numeric')
    if life_num is not None:
        lifetimes.append(('component', numeric_lifetime(life_num)))

    if material_resolved:
        mat_life = material_resolved.get('lifetime_years')
        if mat_life is not None:
            lifetimes.append(('material', numeric_lifetime(mat_life)))

    if technology_resolved:
        tec_life = technology_resolved.get('lifetime_years')
        if tec_life is not None:
            lifetimes.append(('technology', numeric_lifetime(tec_life)))

    cls = component.get('additional_params', {}).get('classification', {}) or {}
    comp_conf = cls.get('confidence_score')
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
    comp_rs = cls.get('reality_status')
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


def main():
    archive_path = Path(ARCHIVE_PATH)
    print(f'Loading {archive_path} ...')
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    regs = data['registries']
    comps = regs['reg_components']['records']
    mats = regs['materials']['records']
    tecs = regs['technologies']['records']

    # Build lookups (materials have identity.id and properties sub-groups)
    materials_by_id = {}
    for m in mats:
        ident = m.get('identity', {})
        mid = ident.get('id')
        if mid:
            # Flatten for resolve_fk_record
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
    before_with_mat = 0
    before_without_mat = 0
    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if isinstance(fk, dict) and fk.get('material_id'):
            before_with_mat += 1
        else:
            before_without_mat += 1
    print(f'Before: with material_id={before_with_mat}, without={before_without_mat}')

    # Apply material_id assignments
    assigned = 0
    skipped_electronic = 0
    no_match = 0
    changes = []

    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if not isinstance(fk, dict):
            fk = {}
            inh['fk_references'] = fk

        if fk.get('material_id'):
            # Already has material_id — skip
            continue

        cp = c.get('core_params', {})
        mat_str = cp.get('default_material_str', '')
        cid = c.get('identity', {}).get('id', '')

        # Check if this component should NOT have material_id
        if should_skip_component(mat_str):
            skipped_electronic += 1
            continue

        # Try to match material
        mid, comment = match_material(mat_str)
        if mid:
            fk['material_id'] = mid
            assigned += 1
            changes.append((cid, mid, comment, mat_str[:80]))
        else:
            no_match += 1

    print(f'\n=== Assignment results ===')
    print(f'Assigned material_id: {assigned}')
    print(f'Skipped (electronic/complex): {skipped_electronic}')
    print(f'No pattern match: {no_match}')

    # Recompute material_resolved and weakest_link for components with new material_id
    print('\n=== Recomputing material_resolved and weakest_link_inheritance ===')
    recomputed = 0
    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        mid = fk.get('material_id') if isinstance(fk, dict) else None
        tid = fk.get('technology_id') if isinstance(fk, dict) else None

        material_resolved = resolve_fk_record(mid, materials_by_id, MATERIAL_INHERITED_FIELDS) if mid else None
        technology_resolved = resolve_fk_record(tid, technologies_by_id,
                                                 ['id', 'name', 'category', 'developer', 'year',
                                                  'power_W', 'lifetime_years', 'efficiency_pct',
                                                  'reality_status', 'confidence_score']) if tid else None

        inh['material_resolved'] = material_resolved
        inh['technology_resolved'] = technology_resolved

        # Recompute weakest_link
        weakest_link = compute_weakest_link(c, material_resolved, technology_resolved)
        inh['weakest_link_inheritance'] = weakest_link
        recomputed += 1

    print(f'Recomputed: {recomputed}')

    # Final stats
    after_with_mat = 0
    after_without_mat = 0
    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if isinstance(fk, dict) and fk.get('material_id'):
            after_with_mat += 1
        else:
            after_without_mat += 1
    print(f'\nAfter: with material_id={after_with_mat}, without={after_without_mat}')

    # Show sample assignments
    print('\n=== Sample assignments ===')
    for cid, mid, comment, mat_str in changes[:20]:
        print(f'  {cid}: {mid} ({comment}) — from "{mat_str}"')

    # Show components still without material_id (sample)
    print('\n=== Components still without material_id (sample) ===')
    shown = 0
    for c in comps:
        inh = c.get('inherited_params', {})
        fk = inh.get('fk_references', {})
        if isinstance(fk, dict) and not fk.get('material_id'):
            cid = c.get('identity', {}).get('id', '')
            cp = c.get('core_params', {})
            mat_str = cp.get('default_material_str', '')[:80]
            print(f'  {cid}: {mat_str}')
            shown += 1
            if shown >= 15:
                break

    # Add migration history
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'fill_missing_material_id_references',
        'description': f'Filled in {assigned} missing material_id FK references for components based on default_material_str pattern matching. Skipped {skipped_electronic} electronic/complex components (sensors, chips, plasma weapons, bio-engineering) that legitimately have no single material. {no_match} components had no pattern match (left empty). After assignment, recomputed material_resolved and weakest_link_inheritance for all 255 components.',
        'before_with_material_id': before_with_mat,
        'before_without_material_id': before_without_mat,
        'after_with_material_id': after_with_mat,
        'after_without_material_id': after_without_mat,
        'assigned_count': assigned,
        'skipped_electronic_count': skipped_electronic,
        'no_pattern_match_count': no_match,
        'recomputed_weakest_link': recomputed,
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back
    print(f'\nWriting updated archive to {archive_path} ...')
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # FK integrity check
    print('\n=== Verification: FK integrity ===')
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)
    mat_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['materials']['records']}
    tec_ids = {r.get('identity', {}).get('id') for r in verify_data['registries']['technologies']['records']}
    broken = 0
    total_fk = 0
    for c in verify_data['registries']['reg_components']['records']:
        fk = c.get('inherited_params', {}).get('fk_references', {})
        if isinstance(fk, dict):
            mid = fk.get('material_id')
            tid = fk.get('technology_id')
            if mid:
                total_fk += 1
                if mid not in mat_ids:
                    broken += 1
                    print(f'  Broken: {c.get("identity", {}).get("id")}.material_id = {mid}')
            if tid:
                total_fk += 1
                if tid not in tec_ids:
                    broken += 1
                    print(f'  Broken: {c.get("identity", {}).get("id")}.technology_id = {tid}')
    print(f'Total FK refs: {total_fk}')
    print(f'Broken FK refs: {broken}')

    print('\nDone.')


if __name__ == '__main__':
    sys.exit(main() or 0)
