#!/usr/bin/env python3
"""
check_unverified.py — УНИФИЦИРОВАННЫЙ скрипт проверки неверифицированных элементов.

Объединяет:
  - check_ascending_inheritance_unverified.py
  - find_unverified_components.py

Usage:
  python3 scripts/check_unverified.py --mode ascending    # check ascending inheritance (materials → components → models)
  python3 scripts/check_unverified.py --mode components    # find unverified components in all registries
  python3 scripts/check_unverified.py --mode all           # run both modes
"""
import os, sys, json, re, argparse
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[check] {msg}", flush=True)

def search_str(d, query, path=''):
    results = []
    if isinstance(d, dict):
        for k, v in d.items():
            results.extend(search_str(v, query, f'{path}.{k}'))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            results.extend(search_str(v, query, f'{path}[{i}]'))
    elif isinstance(d, str):
        if query in d.lower():
            results.append((path, d[:200]))
    return results

def check_ascending():
    """Check ascending inheritance: materials → components → models."""
    log("=== Mode: ascending inheritance ===")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    materials = archive["registries"]["materials"]["records"]
    technologies = archive["registries"]["technologies"]["records"]
    components = archive["registries"]["reg_components"]["records"]
    models = archive["registries"]["models"]["records"]
    
    mat_v = sum(1 for m in materials if m.get("verified"))
    tec_v = sum(1 for t in technologies if t.get("verified"))
    comp_v = sum(1 for c in components if c.get("provenance", {}).get("verified"))
    mod_v = sum(1 for m in models if m.get("verified"))
    
    log(f"  Materials:    {mat_v}/{len(materials)} ({round(mat_v/len(materials)*100,1) if materials else 0}%)")
    log(f"  Technologies: {tec_v}/{len(technologies)} ({round(tec_v/len(technologies)*100,1) if technologies else 0}%)")
    log(f"  Components:    {comp_v}/{len(components)} ({round(comp_v/len(components)*100,1) if components else 0}%)")
    log(f"  Models:        {mod_v}/{len(models)} ({round(mod_v/len(models)*100,1) if models else 0}%)")
    
    total = len(materials) + len(technologies) + len(components) + len(models)
    total_v = mat_v + tec_v + comp_v + mod_v
    log(f"  OVERALL:       {total_v}/{total} ({round(total_v/total*100,2) if total else 0}%)")
    
    # Truly unverified
    mat_unv = [m for m in materials if not m.get("verified") and m.get("verification_status") != "FICTIONAL_CANNOT_BE_VERIFIED"]
    tec_unv = [t for t in technologies if not t.get("verified") and t.get("verification_status") != "FICTIONAL_CANNOT_BE_VERIFIED"]
    mod_unv = [m for m in models if not m.get("verified")]
    log(f"\n  Truly unverified: materials={len(mat_unv)}, technologies={len(tec_unv)}, models={len(mod_unv)}")

def check_components():
    """Find all unverified components in all registries."""
    log("=== Mode: components ===")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    report = {"unverified_by_registry": {}}
    for reg_name, reg in archive["registries"].items():
        if not isinstance(reg, dict):
            continue
        records = reg.get("records", [])
        if not isinstance(records, list):
            continue
        unverified = []
        for rec in records:
            # Check various verification fields
            prov = rec.get("provenance", {})
            verified = prov.get("verified") or rec.get("verified")
            if not verified:
                ident_id = rec.get("id") or rec.get("identity", {}).get("id", "?")
                ident_name = rec.get("name") or rec.get("identity", {}).get("name", "?")
                reasons = []
                if not prov.get("verified") and not rec.get("verified"):
                    reasons.append("no_verified_field")
                src = rec.get("source_url") or rec.get("source") or prov.get("source", "")
                if not src:
                    reasons.append("no_source")
                unverified.append({"id": ident_id, "name": ident_name, "reasons": reasons})
        if unverified:
            report["unverified_by_registry"][reg_name] = {
                "total": len(records),
                "unverified": len(unverified),
                "items": unverified[:10]
            }
            log(f"  {reg_name}: {len(unverified)}/{len(records)} unverified")
    
    out = os.path.join(REPO, "..", "download", "unverified_components_report.json")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"Report: {out}")

def main():
    parser = argparse.ArgumentParser(description="Unified unverified check (merged 2 scripts)")
    parser.add_argument("--mode", required=True, choices=["ascending", "components", "all"])
    args = parser.parse_args()
    
    if args.mode in ("ascending", "all"):
        check_ascending()
    if args.mode in ("components", "all"):
        check_components()
    
    log("=== DONE ===")

if __name__ == "__main__":
    main()
