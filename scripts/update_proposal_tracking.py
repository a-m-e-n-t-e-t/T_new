#!/usr/bin/env python3
"""
Auto-update proposal tracking directories:
1. dialog/current/ — copy latest conversation files from latest date-stamped dir
2. hypotheses/INDEX.md — regenerate stats + list of all hypotheses
3. improvements/INDEX.md + CHANGELOG.md — create if missing, auto-update stats

Used by transactional_update.py as Phase 5 (after schema/archive/scripts checks).

Usage:
  python3 scripts/update_proposal_tracking.py          # update all 3
  python3 scripts/update_proposal_tracking.py --check  # check if updates needed
"""
import json
import os
import sys
import re
from datetime import datetime, timezone
from pathlib import Path

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"
HYPOTHESES_DIR = f"{REPO_PATH}/hypotheses"
IMPROVEMENTS_DIR = f"{REPO_PATH}/improvements"


# === 1. DIALOG/CURRENT AUTO-UPDATE ===

def find_latest_conversation():
    """Find latest date-stamped dir + latest timestamped files in it."""
    if not os.path.exists(DIALOG_DIR):
        return None
    
    # Find latest date dir (YYYY-MM-DD format)
    date_dirs = []
    for d in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, d)
        if os.path.isdir(full) and re.match(r"\d{4}-\d{2}-\d{2}", d):
            date_dirs.append((d, full))
    
    if not date_dirs:
        return None
    
    # Sort by date (dir name is YYYY-MM-DD)
    date_dirs.sort(key=lambda x: x[0], reverse=True)
    latest_date, latest_dir = date_dirs[0]
    
    # Find latest timestamp prefix (HH-MM-SS format)
    files_in_dir = os.listdir(latest_dir)
    # Group by timestamp prefix
    by_ts = {}
    for f in files_in_dir:
        m = re.match(r"(\d{2}-\d{2}-\d{2})_", f)
        if m:
            ts = m.group(1)
            by_ts.setdefault(ts, []).append(f)
    
    if not by_ts:
        return None
    
    # Find latest timestamp
    latest_ts = sorted(by_ts.keys(), reverse=True)[0]
    latest_files = by_ts[latest_ts]
    
    return {
        "date": latest_date,
        "dir": latest_dir,
        "timestamp": latest_ts,
        "files": latest_files
    }


def update_dialog_current():
    """Update dialog/current/ with latest conversation files."""
    print("  [1/3] dialog/current/ — copying latest conversation files")
    
    info = find_latest_conversation()
    if not info:
        print("    ⚠ No date-stamped conversation dirs found — skipping")
        return False
    
    current_dir = os.path.join(DIALOG_DIR, "current")
    os.makedirs(current_dir, exist_ok=True)
    
    # Map original file types to latest_* names
    type_map = {
        "user_request.md": "latest_user_request.md",
        "ai_response.md": "latest_ai_response.md",
        "summary.json": "latest_summary.json",
    }
    
    copied = 0
    for orig_file in info["files"]:
        for src_suffix, dst_name in type_map.items():
            if orig_file.endswith(src_suffix):
                src_path = os.path.join(info["dir"], orig_file)
                dst_path = os.path.join(current_dir, dst_name)
                with open(src_path, "r", encoding="utf-8") as f_in:
                    content = f_in.read()
                with open(dst_path, "w", encoding="utf-8") as f_out:
                    f_out.write(content)
                copied += 1
                print(f"    ✓ {dst_name} ← {info['date']}/{orig_file}")
                break
    
    # Update session_context.json
    session_ctx = {
        "latest_date": info["date"],
        "latest_timestamp": info["timestamp"],
        "latest_dir": f"dialog/{info['date']}/",
        "files_in_latest": info["files"],
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "session_id": "auto-tracked"
    }
    with open(os.path.join(current_dir, "session_context.json"), "w", encoding="utf-8") as f:
        json.dump(session_ctx, f, ensure_ascii=False, indent=2)
    print(f"    ✓ session_context.json updated")
    
    return copied > 0


# === 2. HYPOTHESES/INDEX.MD AUTO-UPDATE ===

def extract_hypothesis_brief(filepath):
    """Extract first heading + brief description from hypothesis file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read(2000)
        # First H1 or H2
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("# "):
                return line[2:][:200]
            if line.startswith("## "):
                return line[3:][:200]
        # First non-empty non-header line
        for line in content.split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                return line[:200]
    except Exception:
        pass
    return ""


def update_hypotheses_index():
    """Update hypotheses/INDEX.md with current stats."""
    print("  [2/3] hypotheses/INDEX.md — regenerating stats")
    
    if not os.path.exists(HYPOTHESES_DIR):
        print("    ⚠ hypotheses/ dir not found — skipping")
        return False
    
    counts = {}
    all_hyps = {}
    for status in ["accepted", "pending", "rejected", "testing"]:
        subdir = os.path.join(HYPOTHESES_DIR, status)
        if not os.path.isdir(subdir):
            continue
        files = sorted([f for f in os.listdir(subdir) if f.endswith(".md")])
        counts[status] = len(files)
        all_hyps[status] = []
        for f in files:
            brief = extract_hypothesis_brief(os.path.join(subdir, f))
            all_hyps[status].append({"file": f, "brief": brief})
    
    total = sum(counts.values())
    accepted = counts.get("accepted", 0)
    rate = (accepted / total * 100) if total else 0
    
    # Generate INDEX.md
    lines = [
        "# Hypotheses — INDEX",
        "",
        "> Согласно AI-38 — каждое предложение пользователя трактуется как гипотеза, требующая проверки, доработки и оптимизации.",
        "",
        "## Статистика (auto-updated)",
        "",
        f"- **Total hypotheses:** {total}",
        f"- **Accepted:** {accepted}",
        f"- **Pending:** {counts.get('pending', 0)}",
        f"- **Testing:** {counts.get('testing', 0)}",
        f"- **Rejected:** {counts.get('rejected', 0)}",
        f"- **Acceptance rate:** {rate:.1f}% ({accepted}/{total})",
        f"- **Last updated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
    ]
    
    # List all by status
    for status in ["accepted", "pending", "testing", "rejected"]:
        if not all_hyps.get(status):
            continue
        lines.append(f"## {status.capitalize()} ({counts[status]})")
        lines.append("")
        for h in all_hyps[status]:
            lines.append(f"### {h['file']}")
            if h["brief"]:
                lines.append(f"**{h['brief'][:120]}**")
            lines.append("")
    
    # Save
    index_path = os.path.join(HYPOTHESES_DIR, "INDEX.md")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    
    print(f"    ✓ INDEX.md updated: {total} hypotheses ({accepted} accepted, {rate:.1f}% rate)")
    return True


# === 3. IMPROVEMENTS/INDEX.MD + CHANGELOG.MD AUTO-UPDATE ===

def update_improvements_index():
    """Create/update improvements/INDEX.md + CHANGELOG.md."""
    print("  [3/3] improvements/INDEX.md + CHANGELOG.md")
    
    if not os.path.exists(IMPROVEMENTS_DIR):
        print("    ⚠ improvements/ dir not found — skipping")
        return False
    
    counts = {}
    all_imps = {}
    for status in ["applied", "pending", "rejected"]:
        subdir = os.path.join(IMPROVEMENTS_DIR, status)
        if not os.path.isdir(subdir):
            continue
        files = sorted([f for f in os.listdir(subdir) if f.endswith(".md")])
        counts[status] = len(files)
        all_imps[status] = []
        for f in files:
            brief = extract_hypothesis_brief(os.path.join(subdir, f))
            all_imps[status].append({"file": f, "brief": brief})
    
    total = sum(counts.values())
    applied = counts.get("applied", 0)
    rate = (applied / total * 100) if total else 0
    
    # Generate INDEX.md
    lines = [
        "# Improvements — INDEX",
        "",
        "> Tracker of applied/pending/rejected improvements to the Skynet Archive.",
        "",
        "## Статистика (auto-updated)",
        "",
        f"- **Total improvements:** {total}",
        f"- **Applied:** {applied}",
        f"- **Pending:** {counts.get('pending', 0)}",
        f"- **Rejected:** {counts.get('rejected', 0)}",
        f"- **Application rate:** {rate:.1f}% ({applied}/{total})",
        f"- **Last updated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
    ]
    
    for status in ["applied", "pending", "rejected"]:
        if not all_imps.get(status):
            continue
        lines.append(f"## {status.capitalize()} ({counts[status]})")
        lines.append("")
        for imp in all_imps[status]:
            lines.append(f"### {imp['file']}")
            if imp["brief"]:
                lines.append(f"**{imp['brief'][:120]}**")
            lines.append("")
    
    index_path = os.path.join(IMPROVEMENTS_DIR, "INDEX.md")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"    ✓ INDEX.md: {total} improvements ({applied} applied, {rate:.1f}% rate)")
    
    # Generate CHANGELOG.md (only if missing or stale)
    changelog_path = os.path.join(IMPROVEMENTS_DIR, "CHANGELOG.md")
    if not os.path.exists(changelog_path):
        # Create new CHANGELOG
        lines = [
            "# Improvements — CHANGELOG",
            "",
            "Auto-tracked log of improvement applications.",
            "",
            f"## {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
            "",
            f"- Created INDEX.md ({total} improvements: {applied} applied, {counts.get('pending',0)} pending, {counts.get('rejected',0)} rejected)",
            "",
        ]
        with open(changelog_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"    ✓ CHANGELOG.md created")
    else:
        # Update existing CHANGELOG with current stats
        with open(changelog_path, "r", encoding="utf-8") as f:
            existing = f.read()
        # Add today's entry if not exists
        today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        if today not in existing:
            new_entry = f"\n## {today}\n\n- Auto-update: {total} improvements ({applied} applied, {counts.get('pending',0)} pending, {counts.get('rejected',0)} rejected)\n"
            with open(changelog_path, "a", encoding="utf-8") as f:
                f.write(new_entry)
            print(f"    ✓ CHANGELOG.md updated with today's entry")
    
    return True


def main():
    check_only = "--check" in sys.argv
    
    print("=== Update Proposal Tracking Dirs ===")
    
    if check_only:
        # Just check if updates needed (no writes)
        print("  [Check mode — no writes]")
        # dialog/current check
        info = find_latest_conversation()
        if info:
            current_session = os.path.join(DIALOG_DIR, "current", "session_context.json")
            if os.path.exists(current_session):
                with open(current_session) as f:
                    ctx = json.load(f)
                if ctx.get("latest_date") == info["date"] and ctx.get("latest_timestamp") == info["timestamp"]:
                    print("  ✓ dialog/current/ up to date")
                else:
                    print(f"  ⚠ dialog/current/ STALE — needs update (latest: {info['date']}/{info['timestamp']})")
        return
    
    # Update all 3
    updated_dialog = update_dialog_current()
    updated_hyp = update_hypotheses_index()
    updated_imp = update_improvements_index()
    
    print()
    print("=== Summary ===")
    print(f"  dialog/current/: {'✓ updated' if updated_dialog else '⚠ skipped'}")
    print(f"  hypotheses/INDEX.md: {'✓ updated' if updated_hyp else '⚠ skipped'}")
    print(f"  improvements/INDEX.md: {'✓ updated' if updated_imp else '⚠ skipped'}")


if __name__ == "__main__":
    main()
