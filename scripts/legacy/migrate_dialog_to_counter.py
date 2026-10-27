#!/usr/bin/env python3
"""
Migrate dialog storage from timestamp-based to counter-based filenames.

Before: dialog/{date}/{HH-MM-SS}.md (timestamps, can collide, hard to navigate)
After:  dialog/{date}/{NNN}.md (sequential counter, unique, clear order)

Global counter across all days:
  dialog/2026-10-19/001.md through 056.md
  dialog/2026-10-20/057.md through 112.md
  dialog/2026-10-22/113.md through 201.md

Each file = 1 iteration (user request + AI response pair)
"""
import os
import re
import sys
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"


def collect_all_dialog_files():
    """Collect all dialog .md files, sorted chronologically by (date, timestamp)."""
    files = []
    for date_dir in sorted(os.listdir(DIALOG_DIR)):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full) or not re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            continue
        for fn in os.listdir(full):
            if not fn.endswith(".md"):
                continue
            # Extract timestamp or existing counter
            # Old formats: {HH-MM-SS}.md or {HH-MM-SS}_{N}.md
            # New format: {NNN}.md
            m = re.match(r"(\d{2}-\d{2}-\d{2})(?:_(\d+))?\.md$", fn)
            if m:
                ts = m.group(1)
                suffix = m.group(2)
                sort_key = (date_dir, ts, int(suffix) if suffix else 0)
            else:
                # Already counter-based or other
                m2 = re.match(r"(\d+)\.md$", fn)
                if m2:
                    sort_key = (date_dir, f"zzz-{int(m2.group(1)):06d}", 0)
                else:
                    sort_key = (date_dir, fn, 0)
            
            files.append({
                "date_dir": date_dir,
                "full_dir": full,
                "filename": fn,
                "filepath": os.path.join(full, fn),
                "sort_key": sort_key
            })
    
    files.sort(key=lambda x: x["sort_key"])
    return files


def migrate_to_counter():
    """Rename all dialog files to use global sequential counter."""
    files = collect_all_dialog_files()
    print(f"  Total dialog files found: {len(files)}")
    
    if not files:
        print("  ⚠ No dialog files to migrate")
        return 0
    
    # First pass: rename to temporary names (to avoid collisions)
    print("  Phase 1: Rename to temporary names...")
    for i, f in enumerate(files):
        old_path = f["filepath"]
        tmp_name = f"__tmp_{i+1:04d}__.md"
        tmp_path = os.path.join(f["full_dir"], tmp_name)
        if os.path.exists(old_path):
            os.rename(old_path, tmp_path)
            f["tmp_path"] = tmp_path
    
    # Second pass: rename to final counter-based names
    print("  Phase 2: Rename to counter-based names...")
    counter = 1
    for f in files:
        tmp_path = f.get("tmp_path")
        if not tmp_path or not os.path.exists(tmp_path):
            continue
        
        new_name = f"{counter:03d}.md"
        new_path = os.path.join(f["full_dir"], new_name)
        
        # Update content: add counter to front-matter
        try:
            with open(tmp_path, "r", encoding="utf-8") as fh:
                content = fh.read()
            
            # Add/update iteration_number in front-matter
            if content.startswith("---"):
                # Check if iteration_number already exists
                if "iteration_number:" not in content:
                    content = content.replace("---\n", f"---\niteration_number: {counter}\n", 1)
                else:
                    content = re.sub(r"iteration_number: \d+", f"iteration_number: {counter}", content)
            else:
                content = f"---\niteration_number: {counter}\n---\n\n" + content
            
            with open(new_path, "w", encoding="utf-8") as fh:
                fh.write(content)
        except Exception as e:
            print(f"    ⚠ Error processing {f['filename']}: {e}")
            # Just rename without content update
            os.rename(tmp_path, new_path)
            counter += 1
            continue
        
        # Remove temp file
        if tmp_path != new_path:
            os.remove(tmp_path)
        
        counter += 1
    
    print(f"  ✓ Renamed {counter - 1} files to counter-based format")
    
    # Update dialog/current/latest.md
    # Find the last file (highest counter)
    latest_file = None
    latest_counter = 0
    for date_dir in sorted(os.listdir(DIALOG_DIR), reverse=True):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full) or not re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            continue
        for fn in os.listdir(full):
            m = re.match(r"(\d+)\.md$", fn)
            if m:
                n = int(m.group(1))
                if n > latest_counter:
                    latest_counter = n
                    latest_file = os.path.join(full, fn)
    
    if latest_file:
        current_dir = os.path.join(DIALOG_DIR, "current")
        os.makedirs(current_dir, exist_ok=True)
        latest_path = os.path.join(current_dir, "latest.md")
        with open(latest_file, "r", encoding="utf-8") as f:
            content = f.read()
        with open(latest_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"  ✓ Updated dialog/current/latest.md ← iteration #{latest_counter}")
    
    return counter - 1


def update_capture_script():
    """Update capture_dialog_iteration.py to use counter instead of timestamp."""
    script_path = os.path.join(REPO_PATH, "scripts", "capture_dialog_iteration.py")
    if not os.path.exists(script_path):
        print("  ⚠ capture_dialog_iteration.py not found")
        return
    
    with open(script_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Replace timestamp-based naming with counter-based
    # Find the next available counter across all dialog files
    new_capture_logic = '''def get_next_iteration_number():
    """Get next sequential iteration number (global counter across all dates)."""
    max_num = 0
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full):
            continue
        for fn in os.listdir(full):
            m = re.match(r"(\\d+)\\.md$", fn)
            if m:
                n = int(m.group(1))
                if n > max_num:
                    max_num = n
    return max_num + 1


def capture_iteration(user_text, ai_response):
    """Save user message + AI response as numbered .md in dialog/{date}/{NNN}.md."""
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    iso_ts = now.isoformat()
    
    iteration_num = get_next_iteration_number()
    
    dialog_date_dir = os.path.join(DIALOG_DIR, date_str)
    os.makedirs(dialog_date_dir, exist_ok=True)
    
    filename = f"{iteration_num:03d}.md"
    filepath = os.path.join(dialog_date_dir, filename)
    
    content = f"""---
date: {date_str}
iteration_number: {iteration_num}
captured_at: {iso_ts}
---

# Iteration #{iteration_num} — {date_str}

## User Request

{user_text}

## AI Response

{ai_response}
"""
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    
    # Update dialog/current/latest.md
    current_dir = os.path.join(DIALOG_DIR, "current")
    os.makedirs(current_dir, exist_ok=True)
    latest_path = os.path.join(current_dir, "latest.md")
    with open(latest_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    # Update session_context.json
    session_ctx = {
        "latest_date": date_str,
        "latest_iteration": iteration_num,
        "latest_dir": f"dialog/{date_str}/",
        "latest_file": filename,
        "last_updated": iso_ts,
        "session_id": "real-time-capture"
    }
    ctx_path = os.path.join(current_dir, "session_context.json")
    with open(ctx_path, "w", encoding="utf-8") as f:
        json.dump(session_ctx, f, ensure_ascii=False, indent=2)
    
    return filepath'''
    
    # Find and replace the capture_iteration function
    pattern = re.compile(r"def capture_iteration\(user_text, ai_response\):.*?(?=\ndef |\ndef main|\nif __name__)", re.DOTALL)
    new_content = pattern.sub(new_capture_logic + "\n\n", content)
    
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    
    print(f"  ✓ Updated capture_dialog_iteration.py to use counter")


def main():
    print("=== Migrate dialog to counter-based filenames ===")
    
    renamed = migrate_to_counter()
    print(f"\n  Total renamed: {renamed}")
    
    update_capture_script()
    
    # Update CHANGELOG
    changelog = os.path.join(DIALOG_DIR, "CHANGELOG.md")
    with open(changelog, "a", encoding="utf-8") as f:
        f.write(f"\n## 2026-10-22 — Counter-based migration\n")
        f.write(f"- Migrated {renamed} dialog files from timestamp-based to counter-based\n")
        f.write(f"- Format: dialog/{{date}}/{{NNN}}.md (sequential global counter)\n")
        f.write(f"- Each file = 1 iteration (user request + AI response pair)\n")
    
    # Show stats
    total = 0
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if os.path.isdir(full) and re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            count = len([f for f in os.listdir(full) if re.match(r"\d+\.md$", f)])
            print(f"  {date_dir}: {count} files (001-{count:03d})")
            total += count
    
    print(f"\n  Total: {total} dialog iterations")
    print(f"  Next iteration will be: {total + 1:03d}.md")
    print(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
