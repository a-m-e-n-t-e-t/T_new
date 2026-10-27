#!/usr/bin/env python3
"""
Reclassify over-classified components from ai_redesigned=true to false.

After review of the initial classification (125 AI-redesigned out of 255 = 49%),
the following 14 components were over-classified as ai_redesigned=true when they
should be ai_redesigned=false (real-world commercial products used as-is,
or preserved native biology, or strategic decisions — not AI-redesigned components).

Reclassification list (TRUE → FALSE):

Commercial products used as-is:
  - comp113 (Parylene C coating) — SCS commercial coating applied as-is
  - comp115 (BrainCo 1024ch array) — FDA-approved commercial product (K201786)
  - comp117 (PFC blood Perftoran 15%) — Russian commercial blood substitute
  - comp118 (Anodisc 47 filter) — Whatman commercial filter product
  - comp127 (PFC blood Perftoran) — duplicate of comp117, commercial
  - comp168 (CO2 rebreather LiOH/BaOH2) — submarine rebreather tech, real
  - comp169 (Anodisc 47 heat exchanger) — commercial Anodisc repurposed (no redesign)
  - comp178 (M134 minigun) — Dillon Aero commercial M134, used as-is

Commercial products with integration/parallel placement (no actual redesign):
  - comp150 (backup heart pump T-800) — HeartMate 3 LVAD parallel to native
  - comp166 (artificial heart pump T-800) — HeartMate 3 LVAD alternative strategy

Preserved native biology (not redesigned components):
  - comp148 (biological metabolism) — preserved native metabolism
  - comp165 (spleen native backup) — preserved native spleen
  - comp170 (nasal breathing native) — preserved native nasal breathing

Strategic decisions (not redesigned components):
  - comp174 (native digestion or bioreactor) — strategy choice, not redesign

After reclassification:
- AI-redesigned (true): 125 - 14 = 111 components (43.5%)
- Real-world (false):   130 + 14 = 144 components (56.5%)
- Total: 255 components
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# Components to reclassify from ai_redesigned=true to false
RECLASSIFY_TO_FALSE = {
    'comp113': 'Parylene C is commercial SCS coating, applied as-is (not redesigned)',
    'comp115': 'BrainCo 1024ch is FDA-approved commercial product (K201786), used as-is',
    'comp117': 'Perftoran PFC is Russian commercial blood substitute, used as-is',
    'comp118': 'Anodisc 47 is Whatman commercial filter product, used as-is',
    'comp127': 'PFC blood Perftoran is duplicate of comp117, commercial product',
    'comp148': 'biological_metabolism is preserved native metabolism, not a redesigned component',
    'comp150': 'backup_heart_pump_t800 uses commercial HeartMate 3 LVAD parallel to native (no redesign)',
    'comp165': 'spleen_native_backup is preserved native spleen, not a redesigned component',
    'comp166': 'artificial_heart_pump_t800 uses commercial HeartMate 3 LVAD as alternative (no redesign)',
    'comp168': 'CO2 rebreather LiOH/Ba(OH)2 is submarine tech, used as-is',
    'comp169': 'Anodisc 47 heat exchanger is commercial Anodisc repurposed (placement, not redesign)',
    'comp170': 'nasal_breathing_native is preserved native nasal anatomy, not a component',
    'comp174': 'native_digestion_or_bioreactor is strategic decision, not a redesigned component',
    'comp178': 'M134 minigun is Dillon Aero commercial product, used as-is',
}


def main():
    archive_path = Path(ARCHIVE_PATH)
    if not archive_path.exists():
        print(f"ERROR: archive not found at {archive_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading {archive_path} ...")
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    components = data['registries']['reg_components']['records']
    print(f"Total components: {len(components)}")

    # Count before
    before_true = sum(1 for r in components if r.get('ai_redesigned') is True)
    before_false = sum(1 for r in components if r.get('ai_redesigned') is False)
    print(f"Before reclassification: AI-redesigned={before_true}, Real-world={before_false}")

    # Reclassify
    reclassified = []
    not_found = []
    already_false = []
    for r in components:
        ident = r.get('identity', {})
        cid = ident.get('id', '') or r.get('id', '')
        if cid in RECLASSIFY_TO_FALSE:
            if r.get('ai_redesigned') is True:
                old_verif = r.get('redesign_verification', [])
                r['ai_redesigned'] = False
                r['redesign_verification'] = []
                reclassified.append((cid, ident.get('name', ''), RECLASSIFY_TO_FALSE[cid], len(old_verif)))
            elif r.get('ai_redesigned') is False:
                already_false.append(cid)
            else:
                not_found.append(cid)

    print()
    print("=" * 60)
    print("=== Reclassification summary ===")
    print(f"Reclassified TRUE → FALSE: {len(reclassified)}")
    print(f"Already FALSE (skipped):   {len(already_false)}")
    print(f"Not found (no ai_redesigned field): {len(not_found)}")

    print()
    print("=== Reclassified components ===")
    for cid, name, reason, old_verif_count in reclassified:
        print(f"  {cid} ({name}): removed {old_verif_count} verification entries")
        print(f"    reason: {reason}")

    # Add migration history entry
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'reclassify_overclassified_ai_redesigned',
        'description': f'Reclassified {len(reclassified)} over-classified components from ai_redesigned=true to false. These were commercial products used as-is (Parylene C, BrainCo, Perftoran, Anodisc 47, CO2 scrubber, M134 minigun, HeartMate 3 LVAD), preserved native biology (metabolism, spleen, nasal breathing), or strategic decisions (digestion/bioreactor) — not actual AI redesigns.',
        'reclassified_count': len(reclassified),
        'reclassified_components': [c[0] for c in reclassified],
        'previous_ai_redesigned_count': before_true,
        'new_ai_redesigned_count': before_true - len(reclassified),
        'previous_real_world_count': before_false,
        'new_real_world_count': before_false + len(reclassified),
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back (use indent=1 to match original archive formatting)
    print(f"\nWriting updated archive to {archive_path} ...")
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verification pass
    print()
    print("=== Verification pass ===")
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    after_true = sum(1 for r in verify_data['registries']['reg_components']['records'] if r.get('ai_redesigned') is True)
    after_false = sum(1 for r in verify_data['registries']['reg_components']['records'] if r.get('ai_redesigned') is False)
    print(f"After reclassification: AI-redesigned={after_true}, Real-world={after_false}")
    print(f"Change: AI-redesigned {before_true}→{after_true} ({after_true - before_true}), Real-world {before_false}→{after_false} ({after_false - before_false})")
    print(f"Percentage AI-redesigned: {after_true / (after_true + after_false) * 100:.1f}%")

    # Verify each reclassified component is now FALSE with empty array
    issues = []
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        cid = ident.get('id', '') or r.get('id', '')
        if cid in RECLASSIFY_TO_FALSE:
            if r.get('ai_redesigned') is not False:
                issues.append((cid, f'ai_redesigned should be False, got {r.get("ai_redesigned")}'))
            if r.get('redesign_verification') != []:
                issues.append((cid, f'redesign_verification should be empty, got {r.get("redesign_verification")}'))
    print(f"\nIssues: {len(issues)}")
    for cid, msg in issues:
        print(f"  {cid}: {msg}")

    print("\nDone.")


if __name__ == '__main__':
    sys.exit(main() or 0)
