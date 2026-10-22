#!/usr/bin/env python3
"""
Capture dialog iteration in real-time.
Uses sequential counter (global across all dates).

Usage:
  python3 scripts/capture_dialog_iteration.py --user "user text" --response "AI response text"
"""
import json
import os
import re
import sys
import argparse
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"


def get_next_iteration_number():
    """Get next sequential iteration number (global counter)."""
    max_num = 0
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full):
            continue
        for fn in os.listdir(full):
            m = re.match(r"(\d+)\.md$", fn)
            if m:
                n = int(m.group(1))
                if n > max_num:
                    max_num = n
    return max_num + 1


def capture_iteration(user_text, ai_response):
    """Save user message + AI response as {NNN}.md (counter-based)."""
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

# Iteration #{iteration_num}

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
        "latest_file": filename,
        "last_updated": iso_ts,
        "format": "counter-based"
    }
    ctx_path = os.path.join(current_dir, "session_context.json")
    with open(ctx_path, "w", encoding="utf-8") as f:
        json.dump(session_ctx, f, ensure_ascii=False, indent=2)
    
    return filepath


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", help="User message text")
    parser.add_argument("--response", help="AI response text")
    args = parser.parse_args()
    
    user_text = args.user or ""
    response_text = args.response or ""
    
    if not user_text:
        print("ERROR: No user text (--user)")
        sys.exit(1)
    
    if len(user_text) > 5000:
        user_text = user_text[:5000] + "\n...(truncated)"
    if len(response_text) > 5000:
        response_text = response_text[:5000] + "\n...(truncated)"
    
    filepath = capture_iteration(user_text, response_text or "(processing...)")
    rel = os.path.relpath(filepath, REPO_PATH)
    print(f"✓ Captured: {rel} (iteration #{get_next_iteration_number() - 1})")


if __name__ == "__main__":
    main()
