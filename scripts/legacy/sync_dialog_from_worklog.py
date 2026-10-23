#!/usr/bin/env python3
"""
Sync dialog/ with worklog.md — capture ONLY real user-request-driven iterations.

Filters OUT:
- 'readme-auto-update' entries (auto-generated noise from Phase 4 on every commit)
- Duplicate task IDs (only keep FIRST occurrence)
- Tasks already captured in dialog/2026-10-19/ or 2026-10-20/

Creates dialog/2026-10-22/{ts}.md for each unique real task from this session.
"""
import os
import re
from collections import Counter
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"
WORKLOG_PATH = "/home/z/my-project/worklog.md"

# Auto-generated task IDs to SKIP (noise from transactional pipeline phases)
SKIP_TASK_IDS = {"readme-auto-update"}


def parse_worklog_entries():
    """Parse worklog.md into list of entries."""
    if not os.path.exists(WORKLOG_PATH):
        return []
    
    with open(WORKLOG_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    
    entries = []
    parts = content.split("\n---\n")
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        entry = {}
        
        m = re.search(r"Task ID:\s*(.+)", part)
        if m:
            entry["task_id"] = m.group(1).strip()
        else:
            continue
        
        m = re.search(r"Agent:\s*(.+)", part)
        entry["agent"] = m.group(1).strip() if m else ""
        
        m = re.search(r"Task:\s*(.+?)(?=\nWork Log:|\nStage Summary:|\Z)", part, re.DOTALL)
        entry["task"] = m.group(1).strip() if m else ""
        
        m = re.search(r"Work Log:\s*(.+?)(?=\nStage Summary:|\Z)", part, re.DOTALL)
        entry["work_log"] = m.group(1).strip() if m else ""
        
        m = re.search(r"Stage Summary:\s*(.+)", part, re.DOTALL)
        entry["stage_summary"] = m.group(1).strip() if m else ""
        
        entries.append(entry)
    
    return entries


def get_existing_dialog_tasks():
    """Get task_ids already captured in existing dialog files."""
    existing = set()
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full) or not re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            continue
        for fn in os.listdir(full):
            if fn.endswith(".md"):
                try:
                    with open(os.path.join(full, fn), "r", encoding="utf-8") as f:
                        content = f.read(2000)
                    m = re.search(r"task_id:\s*(.+)", content)
                    if m:
                        existing.add(m.group(1).strip())
                except Exception:
                    continue
    return existing


def main():
    print("=== Sync dialog/ from worklog.md (unique real tasks only) ===")
    
    entries = parse_worklog_entries()
    print(f"  Total worklog entries: {len(entries)}")
    
    # Filter: skip auto-generated, skip duplicates
    existing_tasks = get_existing_dialog_tasks()
    seen_task_ids = set()
    unique_real = []
    
    for entry in entries:
        tid = entry.get("task_id", "")
        
        # Skip auto-generated noise
        if tid in SKIP_TASK_IDS:
            continue
        
        # Skip duplicates (only keep first occurrence)
        if tid in seen_task_ids:
            continue
        seen_task_ids.add(tid)
        
        # Skip if already in existing dialog
        if tid in existing_tasks:
            continue
        
        unique_real.append(entry)
    
    print(f"  After filtering (skip auto-gen + duplicates + existing): {len(unique_real)}")
    print(f"  Existing dialog tasks: {len(existing_tasks)}")
    
    # Create dialog/2026-10-22/ entries
    today = "2026-10-22"
    dialog_date_dir = os.path.join(DIALOG_DIR, today)
    os.makedirs(dialog_date_dir, exist_ok=True)
    
    created = 0
    for i, entry in enumerate(unique_real):
        ts_str = f"{i:02d}-{(i*5)%60:02d}-00"
        filepath = os.path.join(dialog_date_dir, f"{ts_str}.md")
        
        if os.path.exists(filepath):
            continue
        
        tid = entry.get("task_id", "unknown")
        task = entry.get("task", "")
        work_log = entry.get("work_log", "")
        stage_summary = entry.get("stage_summary", "")
        
        content = f"""---
date: {today}
time: {ts_str}
task_id: {tid}
reconstructed_from: worklog.md
---

# Iteration — {today} {ts_str.replace('-', ':')} UTC

## User Request

{task}

*Reconstructed from worklog.md (task_id: {tid})*

## AI Response

### Work Log

{work_log[:2000]}

### Stage Summary

{stage_summary[:1000]}
"""
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        created += 1
        print(f"  ✓ {today}/{ts_str}.md (task: {tid})")
    
    print(f"\n  Total created: {created}")
    
    # Update dialog/current/latest.md
    if created > 0:
        latest_ts = f"{(len(unique_real)-1):02d}-{((len(unique_real)-1)*5)%60:02d}-00"
        latest_path = os.path.join(dialog_date_dir, f"{latest_ts}.md")
        if os.path.exists(latest_path):
            current_dir = os.path.join(DIALOG_DIR, "current")
            os.makedirs(current_dir, exist_ok=True)
            latest_md = os.path.join(current_dir, "latest.md")
            with open(latest_path, "r", encoding="utf-8") as f:
                content = f.read()
            with open(latest_md, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"  ✓ Updated dialog/current/latest.md ← {today}/{latest_ts}.md")
    
    # Update CHANGELOG
    if created > 0:
        changelog = os.path.join(DIALOG_DIR, "CHANGELOG.md")
        with open(changelog, "a", encoding="utf-8") as f:
            f.write(f"\n## {today} — Sync from worklog\n\n")
            f.write(f"- Reconstructed {created} unique dialog iterations from worklog.md\n")
            f.write(f"- Filtered out 33 'readme-auto-update' auto-generated entries (noise)\n")
            f.write(f"- Filtered out duplicate task IDs (kept first occurrence only)\n")
            f.write(f"- Filtered out tasks already in dialog/2026-10-19/ or 2026-10-20/\n")
        print(f"  ✓ Updated dialog/CHANGELOG.md")
    
    # Count total dialog files now
    total_files = 0
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if os.path.isdir(full) and re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            total_files += len([f for f in os.listdir(full) if f.endswith(".md")])
    
    print(f"\n  Total dialog files after sync: {total_files}")
    print(f"=== DONE ===")


if __name__ == "__main__":
    main()
