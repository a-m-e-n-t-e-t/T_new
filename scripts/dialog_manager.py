#!/usr/bin/env python3
"""
dialog_manager.py — УНИФИЦИРОВАННЫЙ скрипт управления диалогом.

Объединяет 4 dialog management scripts:
  - optimize_dialog_storage.py       (--action optimize)
  - scan_all_dialog_for_principles.py (--action scan_principles)
  - sync_dialog_from_worklog.py      (--action sync_worklog)
  - migrate_dialog_to_counter.py     (--action migrate_to_counter)

Usage:
  python3 scripts/dialog_manager.py --action optimize           # optimize dialog storage
  python3 scripts/dialog_manager.py --action scan_principles    # scan all dialog for principle keywords
  python3 scripts/dialog_manager.py --action sync_worklog       # sync dialog from worklog
  python3 scripts/dialog_manager.py --action migrate_to_counter # migrate to counter-based format
  python3 scripts/dialog_manager.py --action all                # run all actions
"""
import os, sys, subprocess, argparse

REPO = "/home/z/my-project/repo_structure"

def log(msg): print(f"[dialog-mgr] {msg}", flush=True)

def run_legacy(script_name):
    legacy_path = os.path.join(REPO, "scripts", "legacy", script_name)
    if not os.path.exists(legacy_path):
        # Try in main scripts dir (not yet moved to legacy)
        alt_path = os.path.join(REPO, "scripts", script_name)
        if os.path.exists(alt_path):
            legacy_path = alt_path
        else:
            log(f"  WARN: {script_name} not found")
            return False
    r = subprocess.run(["python3", legacy_path], capture_output=True, text=True, timeout=300)
    if r.stdout: print(r.stdout)
    if r.stderr: print(r.stderr, file=sys.stderr)
    return r.returncode == 0

ACTIONS = {
    "optimize": "optimize_dialog_storage.py",
    "scan_principles": "scan_all_dialog_for_principles.py",
    "sync_worklog": "sync_dialog_from_worklog.py",
    "migrate_to_counter": "migrate_dialog_to_counter.py",
}

def main():
    parser = argparse.ArgumentParser(description="Unified dialog manager (merged 4 scripts)")
    parser.add_argument("--action", required=True,
        choices=list(ACTIONS.keys()) + ["all"])
    args = parser.parse_args()
    
    if args.action == "all":
        for action_name, script in ACTIONS.items():
            log(f"\n=== Action: {action_name} ===")
            run_legacy(script)
    else:
        log(f"\n=== Action: {args.action} ===")
        run_legacy(ACTIONS[args.action])
    
    log("\n=== DONE ===")

if __name__ == "__main__":
    main()
