#!/usr/bin/env python3
"""
Analyze all 255 components to identify gaps in material_ids and technology_ids.
Also identify missing parameters in materials and technologies.
"""
import json
from collections import defaultdict

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

regs = data['registries']
comps = regs['reg_components']['records']
mats = regs['materials']['records']
tecs = regs['technologies']['records']

# Build lookups
mat_by_id = {m.get('identity', {}).get('id'): m for m in mats}
tec_by_id = {t.get('identity', {}).get('id'): t for t in tecs}
mat_names = {m.get('identity', {}).get('name', '').lower(): m for m in mats}
tec_names = {t.get('identity', {}).get('name', '').lower(): t for t in tecs}

print('=' * 80)
print('=== COMPONENT GAP ANALYSIS ===')
print('=' * 80)

# ============================================================================
# 1. Components without material_ids — which SHOULD have one?
# ============================================================================
print('\n[1] Components without material_ids — should they have one?')

no_mat = []
has_mat = []
for c in comps:
    ident = c.get('identity', {})
    cid = ident.get('id', '')
    name = ident.get('name', '')
    sub = ident.get('subsystem_type', '')
    cp = c.get('core_params', {})
    mat_str = cp.get('default_material_str', '')
    fk = c.get('inherited_params', {}).get('fk_references', {})
    mat_ids = fk.get('material_ids', []) if isinstance(fk, dict) else []
    
    if not mat_ids:
        no_mat.append({
            'id': cid, 'name': name, 'subsystem': sub,
            'material_str': mat_str[:80],
        })
    else:
        has_mat.append(cid)

print(f'  With material_ids: {len(has_mat)}/255')
print(f'  Without material_ids: {len(no_mat)}/255')

# Categorize missing — which COULD have material matched?
should_have_mat = []
legit_no_mat = []

for item in no_mat:
    mat_str = item['material_str'].lower()
    sub = item['subsystem']
    
    # Components that legitimately don't need a single material
    legit_skip = False
    skip_patterns = [
        'brainchip', 'akida', 'arm cortex', 'bae rad', 'risc-v',
        'u-blox', 'gps', 'gnss', 'imu', 'bno085', 'flir', 'lepton',
        'velodyne', 'lidar', 'mems microphone', 'maxbotix', 'ultrasonic',
        'iridium', 'xbee', 'zigbee', 'starlink', 'silvus', 'xmind',
        'an/apx-119', 'iff transponder', 'iff transponder',
        'hasel', 'empa', 'stanford', 'slac', 'magnetorheological',
        'metasurface', 'crispr', 'pon1', 'hlag', 'or2j3', 'olfactory',
        'perftoran', 'pfc blood', 'pfc lung', 'alveolar', 'kidney bio',
        'spleen', 'liver', 'pancreas', 'heart pump', 'cardiac',
        'thorium reactor', 'reactor', 'biological metabolism',
        'railgun', 'coilgun', 'hpm', 'fiber laser', 'plasma cannon',
        'plasma rifle', 'm-25 plasma', 'gatling', 'minigun',
        'brushless dc fan', 'servo actuator', 'sub-micro servo',
        'maxon ec', 'parker', 'boston dynamics', 'energica',
        'bldc controller', 'thrust bearing', 'mounting_bracket',
        'industrial servo', 'slewing ring', 'hydraulic jaw',
        'propulsion pump', 'micro_brushless', 'turret',
        'trigger actuator', 'coolant pump', 'coolant', 'hydraulic cylinder',
        'antenna', 'patch', 'whip', 'module', 'transponder',
        'barrel', 'magazine', 'loading', 'enclosure', 'iron sight',
        'junction box', 'cable gland', 'data connector', 'wiring',
        'controller', 'bearing', 'bracket', 'fastener',
        'innoviz', 'ouster', 'ti awr', 'anokiwave', 'northrop',
        'lockheed', 'sandia', 'active fiber', 'coherent combined',
        'ipg 10', 'free-space optical',
        'sub-dermal', 'bone conduction', 'akg', 'nanomesh', 'imu nodes',
        'neurointerface', '6g', 'brainco', 'brain chip', 'cyber brain',
        'artificial heart', 'backup heart', 'spleen', 'nasal',
        'digestion', 'bioreactor', 'native',
    ]
    for pat in skip_patterns:
        if pat in mat_str:
            legit_no_mat.append(item)
            legit_skip = True
            break
    
    if not legit_skip:
        should_have_mat.append(item)

print(f'\n  Should have material_ids (can be matched): {len(should_have_mat)}')
for item in should_have_mat:
    print(f'    {item["id"]}: {item["name"]} [{item["subsystem"]}] — material: {item["material_str"]}')

print(f'\n  Legitimately no material (electronic/bio/complex): {len(legit_no_mat)}')

# ============================================================================
# 2. Components without technology_ids — which SHOULD have one?
# ============================================================================
print('\n[2] Components without technology_ids — should they have one?')

no_tec = []
has_tec = []
for c in comps:
    ident = c.get('identity', {})
    cid = ident.get('id', '')
    name = ident.get('name', '')
    sub = ident.get('subsystem_type', '')
    cp = c.get('core_params', {})
    mat_str = cp.get('default_material_str', '')
    fk = c.get('inherited_params', {}).get('fk_references', {})
    tec_ids = fk.get('technology_ids', []) if isinstance(fk, dict) else []
    
    if not tec_ids:
        no_tec.append({
            'id': cid, 'name': name, 'subsystem': sub,
            'material_str': mat_str[:80],
        })
    else:
        has_tec.append(cid)

print(f'  With technology_ids: {len(has_tec)}/255')
print(f'  Without technology_ids: {len(no_tec)}/255')

# Categorize — which SHOULD have technology reference
should_have_tec = []
for item in no_tec:
    mat_str = item['material_str'].lower()
    sub = item['subsystem']
    
    # Components that SHOULD reference a technology
    tec_patterns = [
        ('akida', 'akida'),
        ('arm cortex', 'arm cortex'),
        ('gr801', 'gr801'),
        ('sot-mram', 'sot-mram'),
        ('tmr', 'tmr'),
        ('fpse', 'stirling'),
        ('stirling', 'stirling'),
        ('rtg', 'rtg'),
        ('teg', 'teg'),
        ('tpv', 'thermophotovoltaic'),
        ('m-rgo', 'm-rgo supercap'),
        ('nh3 sofc', 'nh3 sofc'),
        ('ni-63', 'ni-63 betavoltaic'),
        ('nitinol', 'nitinol sma'),
        ('mckibben', 'mckibben'),
        ('tcp', 'tcp'),
        ('tsa', 'tsa'),
        ('halve', 'halve'),
        ('parry', 'parry'),
        ('maxon', 'maxon'),
        ('parker', 'parker'),
        ('boston dynamics', 'boston dynamics'),
        ('energica', 'energica'),
        ('flir', 'flir'),
        ('velodyne', 'velodyne'),
        ('u-blox', 'u-blox'),
        ('iridium', 'iridium'),
        ('xbee', 'xbee'),
        ('brainco', 'brainco'),
        ('perftoran', 'perftoran'),
        ('thorium', 'thorium'),
        ('anodisc', 'anodisc'),
        ('kevlar', 'kevlar'),
        ('peek', 'peek'),
        ('pvdf', 'pvdf'),
        ('empa', 'empa'),
        ('hasel', 'hasel'),
    ]
    
    for pattern, tec_name in tec_patterns:
        if pattern in mat_str:
            should_have_tec.append({**item, 'matched_tec': tec_name})
            break

print(f'\n  Should have technology_ids (can be matched): {len(should_have_tec)}')
for item in should_have_tec[:20]:
    print(f'    {item["id"]}: {item["name"]} → tech: {item["matched_tec"]}')

# ============================================================================
# 3. Materials with missing parameters
# ============================================================================
print('\n[3] Materials with missing parameters')
mat_missing = defaultdict(list)
for m in mats:
    mid = m.get('identity', {}).get('id', '')
    props = m.get('properties', {})
    prov = m.get('provenance', {})
    cls = m.get('classification', {})
    
    # Check key fields
    if not props.get('density_kg_m3'):
        mat_missing['density'].append(mid)
    if not prov.get('source') and not prov.get('source_url'):
        mat_missing['source'].append(mid)
    if not cls.get('reality_status'):
        mat_missing['reality_status'].append(mid)
    if not cls.get('confidence_score'):
        mat_missing['confidence'].append(mid)

for field, ids in mat_missing.items():
    print(f'  {field}: {len(ids)} materials missing')
    if ids:
        print(f'    Sample: {ids[:5]}')

# ============================================================================
# 4. Technologies with missing parameters
# ============================================================================
print('\n[4] Technologies with missing parameters')
tec_missing = defaultdict(list)
for t in tecs:
    tid = t.get('identity', {}).get('id', '')
    specs = t.get('specifications', {})
    prov = t.get('provenance', {})
    cls = t.get('classification', {})
    
    if not specs.get('lifetime_years') and not specs.get('power_W') and not specs.get('efficiency_pct'):
        tec_missing['any_spec'].append(tid)
    if not prov.get('source') and not prov.get('source_url'):
        tec_missing['source'].append(tid)
    if not cls.get('reality_status'):
        tec_missing['reality_status'].append(tid)

for field, ids in tec_missing.items():
    print(f'  {field}: {len(ids)} technologies missing')
    if ids:
        print(f'    Sample: {ids[:5]}')

# ============================================================================
# 5. Summary
# ============================================================================
print('\n' + '=' * 80)
print('=== SUMMARY ===')
print('=' * 80)
print(f'Components with material_ids: {len(has_mat)}/255')
print(f'Components without material_ids: {len(no_mat)}/255')
print(f'  - Should have (can be matched): {len(should_have_mat)}')
print(f'  - Legitimately none: {len(legit_no_mat)}')
print(f'Components with technology_ids: {len(has_tec)}/255')
print(f'Components without technology_ids: {len(no_tec)}/255')
print(f'  - Should have (can be matched): {len(should_have_tec)}')
