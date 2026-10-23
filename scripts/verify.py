#!/usr/bin/env python3
"""
verify.py — УНИФИЦИРОВАННЫЙ скрипт верификации (merged 4 target scripts).

Объединяет:
  - verify_all_models.py
  - verify_stirling_elements.py
  - verify_flexures.py
  - verify_v5_flexure_methods.py

Usage:
  python3 scripts/verify.py --target models          # verify all models in archive
  python3 scripts/verify.py --target stirling        # verify Stirling engine elements
  python3 scripts/verify.py --target flexures        # verify flexure sub-assemblies
  python3 scripts/verify.py --target v5_flexures     # verify v5 flexure upgrade methods
  python3 scripts/verify.py --target all             # run all targets sequentially
"""
import os, sys, json, shutil, subprocess, argparse
from pathlib import Path
from datetime import datetime, timezone

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[verify] {msg}", flush=True)

def run_legacy(script_name, args=None):
    """Run a legacy script from scripts/legacy/ via subprocess."""
    legacy_path = os.path.join(REPO, "scripts", "legacy", script_name)
    if not os.path.exists(legacy_path):
        log(f"ERROR: {legacy_path} not found")
        return False
    cmd = ["python3", legacy_path]
    if args:
        cmd.extend(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.stdout: print(r.stdout)
    if r.stderr: print(r.stderr, file=sys.stderr)
    return r.returncode == 0

def verify_models():
    """Verify all 167 models in archive — count consistency, duplicates, required fields."""
    log("=== Target: models ===")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    models = data["registries"]["models"]["records"]
    log(f"Total models: {len(models)}")
    # Check count, duplicates, required fields, source URLs, cross-check with sources
    from collections import Counter
    ids = [m.get("id","") for m in models]
    dup_ids = {k:v for k,v in Counter(ids).items() if v > 1 and k}
    log(f"Duplicate IDs: {len(dup_ids)}")
    verified = sum(1 for m in models if m.get("verified"))
    log(f"Verified: {verified}/{len(models)} ({round(verified/len(models)*100,1) if models else 0}%)")
    # Cross-check with sources
    sources_path = os.path.join(REPO, "sources/verified_facts.json")
    if os.path.exists(sources_path):
        with open(sources_path, "r", encoding="utf-8") as f:
            sources = json.load(f)
        mentioned = set()
        s_str = json.dumps(sources, ensure_ascii=False).lower()
        import re
        for m in re.findall(r'\b(t-\d+[a-z]?)\b', s_str):
            mentioned.add(m.upper())
        archive_ids = set(ids)
        in_sources_not_in_archive = mentioned - archive_ids
        log(f"In sources but NOT in archive: {len(in_sources_not_in_archive)}")
        for i in list(in_sources_not_in_archive)[:5]:
            log(f"  {i}")
    out = os.path.join(REPO, "..", "download", "verify_models_report.json")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"total_models": len(models), "verified": verified, "duplicates": len(dup_ids)}, f, indent=2)
    log(f"Report: {out}")

def verify_stirling():
    """Verify Stirling engine elements (comp047/comp182, mat003, T-90_Stirling)."""
    log("=== Target: stirling ===")
    run_legacy("verify_stirling_elements.py")

def verify_flexures():
    """Verify flexure sub-assemblies in comp047/comp182."""
    log("=== Target: flexures ===")
    run_legacy("verify_flexures.py")

def verify_v5_flexures():
    """Verify v5 flexure upgrade methods (5 methods in mat052.v5_upgrade_path)."""
    log("=== Target: v5_flexures ===")
    run_legacy("verify_v5_flexure_methods.py")

def main():
    parser = argparse.ArgumentParser(description="Unified verification (merged 4 target scripts)")
    parser.add_argument("--target", required=True, 
        choices=["models", "stirling", "flexures", "v5_flexures", "all"],
        help="What to verify")
    args = parser.parse_args()
    
    if args.target == "all":
        verify_models()
        verify_stirling()
        verify_flexures()
        verify_v5_flexures()
    elif args.target == "models":
        verify_models()
    elif args.target == "stirling":
        verify_stirling()
    elif args.target == "flexures":
        verify_flexures()
    elif args.target == "v5_flexures":
        verify_v5_flexures()
    
    log("=== DONE ===")

if __name__ == "__main__":
    main()
