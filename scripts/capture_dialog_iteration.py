#!/usr/bin/env python3
"""
Capture dialog iteration in real-time.
Saves user message + AI response to dialog/{date}/{ts}.md (merged format).

Usage:
  python3 scripts/capture_dialog_iteration.py --user "user text" --response "AI response text"
  python3 scripts/capture_dialog_iteration.py --user-file /tmp/user_msg.txt --response-file /tmp/ai_resp.txt

Called BEFORE git commit (before pre-commit hook) to ensure dialog is captured.
"""
import json
import os
import sys
import re
import argparse
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"


def capture_iteration(user_text, ai_response):
    """Save user message + AI response as merged .md in dialog/{date}/{ts}.md."""
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    ts_str = now.strftime("%H-%M-%S")
    iso_ts = now.isoformat()
    
    dialog_date_dir = os.path.join(DIALOG_DIR, date_str)
    os.makedirs(dialog_date_dir, exist_ok=True)
    
    filename = f"{ts_str}.md"
    filepath = os.path.join(dialog_date_dir, filename)
    
    # Handle duplicate timestamps (add suffix if file exists)
    counter = 1
    while os.path.exists(filepath):
        filename = f"{ts_str}_{counter}.md"
        filepath = os.path.join(dialog_date_dir, filename)
        counter += 1
    
    content = f"""---
date: {date_str}
time: {ts_str}
captured_at: {iso_ts}
---

# Iteration — {date_str} {ts_str.replace('-', ':')} UTC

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
        "latest_timestamp": ts_str,
        "latest_dir": f"dialog/{date_str}/",
        "files_in_latest": [filename],
        "merged": True,
        "last_updated": iso_ts,
        "session_id": "real-time-capture"
    }
    ctx_path = os.path.join(current_dir, "session_context.json")
    with open(ctx_path, "w", encoding="utf-8") as f:
        json.dump(session_ctx, f, ensure_ascii=False, indent=2)
    
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Capture dialog iteration")
    parser.add_argument("--user", help="User message text")
    parser.add_argument("--response", help="AI response text")
    parser.add_argument("--user-file", help="File containing user message")
    parser.add_argument("--response-file", help="File containing AI response")
    args = parser.parse_args()
    
    # Get user text
    user_text = args.user or ""
    if args.user_file:
        with open(args.user_file, "r", encoding="utf-8") as f:
            user_text = f.read()
    
    # Get response text
    response_text = args.response or ""
    if args.response_file:
        with open(args.response_file, "r", encoding="utf-8") as f:
            response_text = f.read()
    
    if not user_text:
        print("ERROR: No user text provided (--user or --user-file)")
        sys.exit(1)
    
    # Truncate if too long (keep first 5000 chars)
    if len(user_text) > 5000:
        user_text = user_text[:5000] + "\n...(truncated)"
    if len(response_text) > 5000:
        response_text = response_text[:5000] + "\n...(truncated)"
    
    filepath = capture_iteration(user_text, response_text or "(processing...)")
    
    rel_path = os.path.relpath(filepath, REPO_PATH)
    print(f"✓ Captured: {rel_path}")
    print(f"  Also updated: dialog/current/latest.md")


if __name__ == "__main__":
    main()
