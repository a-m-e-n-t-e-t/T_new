#!/usr/bin/env python3
"""Show unmatched maintenance and supply_chain entries from _meta.methodology."""
import json

with open('/home/z/my-project/repo_structure/archive/current/archive.json') as f:
    data = json.load(f)

meth = data.get('_meta', {}).get('methodology', {})

print('=== Unmatched maintenance entries ===')
um = meth.get('unmatched_maintenance_data', {})
print(f'Count: {len(um)}')
for tech_name, info in um.items():
    print(f'  {tech_name}:')
    print(f'    subsystem: {info.get("subsystem")}')
    md = info.get('maintenance_data', {})
    print(f'    MTBF_years: {md.get("MTBF_years")}')
    print(f'    maintenance_y: {md.get("maintenance_y")}')
    print(f'    type: {str(md.get("type", ""))[:80]}')

print()
print('=== Unmatched supply_chain entries ===')
us = meth.get('unmatched_supply_chain_data', {})
print(f'Count: {len(us)}')
for mat_name, info in us.items():
    print(f'  {mat_name}:')
    if isinstance(info, dict):
        for k, v in list(info.items())[:5]:
            print(f'    {k}: {str(v)[:80]}')
