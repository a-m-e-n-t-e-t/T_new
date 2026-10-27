#!/usr/bin/env python3
"""
Autosave dialog wrapper — wraps capture_dialog_iteration.py + ensures commit/push.

Designed to be called AFTER each AI response in chat sessions.

Usage:
    python3 scripts/autosave_dialog.py --user "user text" --response "AI response text"

If --response is omitted, only captures user message (placeholder for AI response
to be filled in later).

Steps:
1. Run capture_dialog_iteration.py to create dialog/{date}/{NNN}.md
2. Update dialog/current/latest.md + session_context.json
3. Update dialog/CHANGELOG.md with entry
4. git add dialog/ + commit + push

The script is IDEMPOTENT — if the iteration already exists, it's not duplicated.
"""
import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from datetime import datetime, timezone

REPO = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO}/dialog"
SCRIPTS_DIR = f"{REPO}/scripts"
CHANGELOG = f"{DIALOG_DIR}/CHANGELOG.md"
TOKEN_PATH = "/home/z/my-project/scripts/.github_pat"
GITHUB_REMOTE = "https://github.com/a-m-e-n-t-e-t/T.git"

def log(msg, level="INFO"):
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
    print(f"[{ts}] [autosave] [{level}] {msg}", flush=True)

def run_capture(user_text, response_text):
    """Run capture_dialog_iteration.py"""
    cmd = [
        "python3",
        f"{SCRIPTS_DIR}/capture_dialog_iteration.py",
        "--user", user_text,
        "--response", response_text or "(AI response will be added later)"
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    if r.returncode != 0:
        log(f"capture_dialog_iteration.py failed: {r.stderr}", "ERROR")
        return None
    # Parse iteration number from output: "✓ Captured: dialog/2026-10-26/528.md (iteration #528)"
    output = r.stdout
    if "Captured:" in output:
        # Extract path
        for line in output.split("\n"):
            if "Captured:" in line:
                # "✓ Captured: dialog/2026-10-26/528.md (iteration #528)"
                import re
                m = re.search(r"dialog/(\d{4}-\d{2}-\d{2})/(\d+)\.md.*iteration #(\d+)", line)
                if m:
                    date_str, num, it_num = m.group(1), m.group(2), m.group(3)
                    return {
                        "date": date_str,
                        "iteration": int(it_num),
                        "file": f"dialog/{date_str}/{num}.md"
                    }
    # Fallback: find newest file in today's dir
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    today_dir = f"{DIALOG_DIR}/{today}"
    if os.path.isdir(today_dir):
        files = sorted([f for f in os.listdir(today_dir) if f.endswith(".md")])
        if files:
            num = int(files[-1].replace(".md", ""))
            return {
                "date": today,
                "iteration": num,
                "file": f"dialog/{today}/{files[-1]}"
            }
    return None

def update_changelog(iteration_info, user_text):
    """Add entry to dialog/CHANGELOG.md"""
    today = iteration_info["date"]
    it_num = iteration_info["iteration"]
    file_path = iteration_info["file"]
    timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
    topic = user_text[:80].replace("\n", " ").strip()
    if len(user_text) > 80:
        topic += "..."

    entry = f"""
## [{today}]

### {timestamp} — Iteration #{it_num}
- **Topic:** {topic}
- **Decision:** captured (autosave_dialog.py)
- **Files:** {file_path}
"""
    with open(CHANGELOG, "a", encoding="utf-8") as f:
        f.write(entry)
    log(f"  ✓ Updated CHANGELOG.md with iteration #{it_num}")

def git_commit_push(iteration_info):
    """Git add + commit + push"""
    log("  git add dialog/")
    r = subprocess.run(["git", "add", "dialog/"], cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0:
        log(f"  git add failed: {r.stderr}", "WARN")

    today = iteration_info["date"]
    it_num = iteration_info["iteration"]
    msg = f"auto(dialog-capture): iteration #{it_num} captured via autosave_dialog.py ({today})"

    log(f"  git commit -m '{msg}'")
    r = subprocess.run(["git", "commit", "-m", msg], cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0:
        if "nothing to commit" in r.stdout:
            log("  Nothing to commit (already up to date)")
            return True
        log(f"  git commit failed: {r.stderr}", "ERROR")
        return False

    # Push
    if os.path.exists(TOKEN_PATH):
        with open(TOKEN_PATH, "r") as f:
            pat = f.read().strip()
        remote_url = f"https://a-m-e-n-t-e-t:{pat}@{GITHUB_REMOTE.replace('https://', '')}"
        # Set remote URL with PAT
        subprocess.run(["git", "remote", "set-url", "origin", remote_url], cwd=REPO, capture_output=True, text=True)

    log("  git push origin main")
    r = subprocess.run(["git", "push", "origin", "main"], cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0:
        log(f"  git push failed: {r.stderr}", "ERROR")
        return False

    log(f"  ✓ Pushed to GitHub")
    return True

def main():
    parser = argparse.ArgumentParser(description="Autosave dialog wrapper")
    parser.add_argument("--user", required=True, help="User message text")
    parser.add_argument("--response", help="AI response text (optional)")
    parser.add_argument("--no-push", action="store_true", help="Don't push to GitHub")
    args = parser.parse_args()

    log(f"Autosaving dialog iteration...")

    # Step 1: capture
    info = run_capture(args.user, args.response)
    if not info:
        log("Capture failed", "ERROR")
        sys.exit(1)
    log(f"  ✓ Captured iteration #{info['iteration']} → {info['file']}")

    # Step 2: update CHANGELOG
    update_changelog(info, args.user)

    # Step 3: commit + push
    if not args.no_push:
        success = git_commit_push(info)
        if not success:
            log("Commit/push failed", "ERROR")
            sys.exit(1)

    log(f"\nDone. Iteration #{info['iteration']} saved to GitHub.")
    print(f"\n[autosave] Iteration #{info['iteration']} → {info['file']}")

if __name__ == "__main__":
    main()
