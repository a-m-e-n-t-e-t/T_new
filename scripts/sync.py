#!/usr/bin/env python3
"""
sync.py — УНИФИЦИРОВАННЫЙ скрипт синхронизации.

Объединяет 7 sync scripts:
  - sync_full.py                (--mode full)
  - sync_scripts_to_github.py   (--mode scripts_github)
  - sync_scripts_to_repo.py     (--mode scripts_repo)
  - sync_real_conversation.py   (--mode conversation)
  - sync_dialog_from_worklog.py (--mode dialog_worklog)
  - autosync_helper.py          (--mode autosync)
  - check_article_sync.py       (--mode article)

Usage:
  python3 scripts/sync.py --mode autosync          # check drift (autosync_helper)
  python3 scripts/sync.py --mode full             # emergency full sync
  python3 scripts/sync.py --mode scripts_github   # sync scripts to github
  python3 scripts/sync.py --mode scripts_repo     # sync scripts to repo
  python3 scripts/sync.py --mode conversation     # sync real conversation from HTML
  python3 scripts/sync.py --mode dialog_worklog   # sync dialog from worklog
  python3 scripts/sync.py --mode article          # check article sync
  python3 scripts/sync.py --mode all              # run all modes
"""
import os, sys, subprocess, argparse

REPO = "/home/z/my-project/repo_structure"
PROJECT_SCRIPTS = "/home/z/my-project/scripts"

def log(msg): print(f"[sync] {msg}", flush=True)

def run_script(script_path, args=None):
    if not os.path.exists(script_path):
        log(f"  WARN: {script_path} not found")
        return False
    cmd = ["python3", script_path]
    if args:
        cmd.extend(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.stdout: print(r.stdout)
    if r.stderr: print(r.stderr, file=sys.stderr)
    return r.returncode == 0

MODES = {
    "full": os.path.join(PROJECT_SCRIPTS, "sync_full.py"),
    "scripts_github": os.path.join(PROJECT_SCRIPTS, "sync_scripts_to_github.py"),
    "scripts_repo": os.path.join(REPO, "scripts", "sync_scripts_to_repo.py"),
    "conversation": os.path.join(REPO, "scripts", "sync_real_conversation.py"),
    "dialog_worklog": os.path.join(REPO, "scripts", "sync_dialog_from_worklog.py"),
    "autosync": os.path.join(REPO, "scripts", "autosync_helper.py"),
    "article": os.path.join(REPO, "scripts", "check_article_sync.py"),
}

def main():
    parser = argparse.ArgumentParser(description="Unified sync (merged 7 scripts)")
    parser.add_argument("--mode", required=True,
        choices=list(MODES.keys()) + ["all"])
    parser.add_argument("--status", action="store_true", help="Quick status check (autosync only)")
    args, unknown = parser.parse_known_args()
    
    if args.status:
        run_script(MODES["autosync"], ["--status"])
        return
    
    if args.mode == "all":
        for mode_name, script_path in MODES.items():
            log(f"\n=== Mode: {mode_name} ===")
            run_script(script_path, unknown)
    else:
        log(f"\n=== Mode: {args.mode} ===")
        run_script(MODES[args.mode], unknown)
    
    log("\n=== DONE ===")

if __name__ == "__main__":
    main()
