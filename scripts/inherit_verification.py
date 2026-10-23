#!/usr/bin/env python3
"""
inherit_verification.py — УНИФИЦИРОВАННЫЙ скрипт наследования верификации.

Объединяет:
  - inherit_verification_to_models.py (ascending: components → models)
  - apply_weakest_link_verification.py (weakest_link: find and verify weakest components)
  - apply_weakest_link_lifetime.py (weakest_link_lifetime: lifetime analysis)

Usage:
  python3 scripts/inherit_verification.py --direction ascending          # components → models
  python3 scripts/inherit_verification.py --direction weakest_link       # find weakest link components
  python3 scripts/inherit_verification.py --direction weakest_link_lifetime  # lifetime analysis
  python3 scripts/inherit_verification.py --direction all                # run all
"""
import os, sys, json, shutil, subprocess, argparse
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[inherit] {msg}", flush=True)

def run_legacy(script_name):
    legacy_path = os.path.join(REPO, "scripts", "legacy", script_name)
    if not os.path.exists(legacy_path):
        log(f"ERROR: {legacy_path} not found")
        return False
    r = subprocess.run(["python3", legacy_path], capture_output=True, text=True, timeout=300)
    if r.stdout: print(r.stdout)
    if r.stderr: print(r.stderr, file=sys.stderr)
    return r.returncode == 0

def ascending():
    """Components → Models inheritance."""
    log("=== Direction: ascending (components → models) ===")
    run_legacy("inherit_verification_to_models.py")

def weakest_link():
    """Find and verify weakest link components."""
    log("=== Direction: weakest_link ===")
    run_legacy("apply_weakest_link_verification.py")

def weakest_link_lifetime():
    """Lifetime analysis for weakest link components."""
    log("=== Direction: weakest_link_lifetime ===")
    run_legacy("apply_weakest_link_lifetime.py")

def main():
    parser = argparse.ArgumentParser(description="Unified inheritance verification (merged 3 scripts)")
    parser.add_argument("--direction", required=True,
        choices=["ascending", "weakest_link", "weakest_link_lifetime", "all"])
    args = parser.parse_args()
    
    if args.direction in ("ascending", "all"):
        ascending()
    if args.direction in ("weakest_link", "all"):
        weakest_link()
    if args.direction in ("weakest_link_lifetime", "all"):
        weakest_link_lifetime()
    
    log("=== DONE ===")

if __name__ == "__main__":
    main()
