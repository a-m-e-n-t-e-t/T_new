#!/usr/bin/env python3
"""
evolution_manager.py — УНИФИЦИРОВАННЫЙ скрипт управления эволюцией.

Объединяет 7 evolution scripts для stirling_engine chain:
  - apply_evolution_supersession.py     (--action supersede)
  - apply_transitions_format_to_reg_evolution.py (--action transitions)
  - create_evolution_diffs.py          (--action diffs)
  - move_evolution_chains_to_archive.py (--action move_to_archive)
  - move_v5_upgrade_to_comp182.py      (--action move_v5)
  - delete_comp047_and_finalize_evolution.py (--action delete_comp)
  - apply_TiN_AlN_superlattice_replacement.py (--action replace_TiN)

Usage:
  python3 scripts/evolution_manager.py --action supersede       # apply supersession rule
  python3 scripts/evolution_manager.py --action transitions    # apply transitions format
  python3 scripts/evolution_manager.py --action diffs          # create evolution diffs
  python3 scripts/evolution_manager.py --action move_to_archive # move evolution_chains to archive
  python3 scripts/evolution_manager.py --action move_v5         # move v5_upgrade to comp182
  python3 scripts/evolution_manager.py --action delete_comp    # delete comp047 (merge into comp182)
  python3 scripts/evolution_manager.py --action replace_TiN    # replace TiN with TiN/AlN superlattice
  python3 scripts/evolution_manager.py --action all             # run all actions in sequence
"""
import os, sys, subprocess, argparse

REPO = "/home/z/my-project/repo_structure"

def log(msg): print(f"[evo-mgr] {msg}", flush=True)

def run_legacy(script_name):
    legacy_path = os.path.join(REPO, "scripts", "legacy", script_name)
    if not os.path.exists(legacy_path):
        log(f"  WARN: {legacy_path} not found (may have been applied already)")
        return False
    r = subprocess.run(["python3", legacy_path], capture_output=True, text=True, timeout=300)
    if r.stdout: print(r.stdout)
    if r.stderr: print(r.stderr, file=sys.stderr)
    return r.returncode == 0

ACTIONS = {
    "supersede": "apply_evolution_supersession.py",
    "transitions": "apply_transitions_format_to_reg_evolution.py",
    "diffs": "create_evolution_diffs.py",
    "move_to_archive": "move_evolution_chains_to_archive.py",
    "move_v5": "move_v5_upgrade_to_comp182.py",
    "delete_comp": "delete_comp047_and_finalize_evolution.py",
    "replace_TiN": "apply_TiN_AlN_superlattice_replacement.py",
}

def main():
    parser = argparse.ArgumentParser(description="Unified evolution manager (merged 7 scripts)")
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
