#!/usr/bin/env python3
"""
Optimize dialog storage — eliminate redundancy + compress old iterations.

Problems with current dialog storage:
1. REDUNDANCY: summary.json duplicates content of user_request.md + ai_response.md
   (each iteration has 3 files containing the same data)
2. FILE COUNT: 290 files for 115 iterations (2.5 files/iteration avg)
3. NO COMPRESSION: Old iterations stay in flat .md files forever

Optimization actions:
1. MERGE 3 files → 1 markdown per iteration:
   - dialog/{date}/{ts}_user_request.md
   - dialog/{date}/{ts}_ai_response.md
   - dialog/{date}/{ts}_summary.json
   → dialog/{date}/{ts}.md (single file with structured sections + YAML front-matter)
   Eliminates summary.json redundancy (markdown is both human + machine-readable)

2. CURRENT/ SIMPLIFICATION:
   - dialog/current/latest_user_request.md + latest_ai_response.md + latest_summary.json
   → dialog/current/latest.md (single merged file)

3. AUTO-GZIP OLD: iterations older than 30 days → dialog/{date}/{ts}.md.gz
   (saves ~50-70% size for historical data)

4. UPDATE update_proposal_tracking.py to read new merged .md format

Usage:
  python3 scripts/optimize_dialog_storage.py          # perform all optimizations
  python3 scripts/optimize_dialog_storage.py --check  # report what would be done
"""
import json
import os
import sys
import re
import gzip
import shutil
from datetime import datetime, timezone, timedelta
from pathlib import Path

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"
OLD_AGE_DAYS = 30  # gzip files older than this


def find_iterations(date_dir):
    """Find all iterations in a date dir.
    Returns list of {ts, files} dicts."""
    iterations = {}
    for f in os.listdir(date_dir):
        m = re.match(r"(\d{2}-\d{2}-\d{2})_(user_request|ai_response|summary)\.(md|json)", f)
        if m:
            ts = m.group(1)
            iterations.setdefault(ts, []).append(f)
    return [{"ts": ts, "files": sorted(files)} for ts, files in sorted(iterations.items())]


def read_file_content(path):
    """Read file content safely."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def merge_iteration_files(date_dir, ts, files):
    """Merge 3 files (user_request.md, ai_response.md, summary.json) into one .md.
    
    Output format:
    ---
    timestamp: 2026-10-19T00:00:00Z
    date: 2026-10-19
    time: 00-00-00
    saved_at: 2026-10-19T23:55:00+08:00
    ---
    
    # Iteration — 2026-10-19 00:00:00 UTC
    
    ## User Request
    
    <user text>
    
    ## AI Response
    
    <ai summary text>
    """
    user_request = ""
    ai_response = ""
    metadata = {}
    
    for f in files:
        path = os.path.join(date_dir, f)
        content = read_file_content(path)
        if f.endswith("_summary.json"):
            try:
                metadata = json.loads(content)
                user_request = metadata.get("user_request", "")
                ai_response = metadata.get("ai_summary", "")
            except Exception:
                pass
        elif f.endswith("_user_request.md"):
            # Extract text after the header
            lines = content.split("\n")
            # Skip first H1 line + blank, take rest
            for i, line in enumerate(lines):
                if line.startswith("# "):
                    continue
                if line.strip() == "" and i < 3:
                    continue
                # First non-empty non-header line = start of request
                if line.strip():
                    user_request = "\n".join(lines[i:]).strip()
                    break
            if not user_request:
                user_request = content
        elif f.endswith("_ai_response.md"):
            lines = content.split("\n")
            for i, line in enumerate(lines):
                if line.startswith("# "):
                    continue
                if line.strip() == "" and i < 3:
                    continue
                if line.strip():
                    ai_response = "\n".join(lines[i:]).strip()
                    break
            if not ai_response:
                ai_response = content
    
    # Build merged markdown
    date_str = os.path.basename(date_dir)
    ts_str = ts
    timestamp_iso = metadata.get("saved_at", f"{date_str}T{ts_str.replace('-', ':')}:00Z")
    
    front_matter = "---\n"
    front_matter += f"date: {date_str}\n"
    front_matter += f"time: {ts_str}\n"
    if "saved_at" in metadata:
        front_matter += f"saved_at: {metadata['saved_at']}\n"
    front_matter += f"merged_at: {datetime.now(timezone.utc).isoformat()}\n"
    front_matter += "---\n\n"
    
    body = f"# Iteration — {date_str} {ts_str.replace('-', ':')} UTC\n\n"
    body += "## User Request\n\n"
    body += f"{user_request}\n\n"
    body += "## AI Response\n\n"
    body += f"{ai_response}\n"
    
    return front_matter + body


def optimize_date_dir(date_dir, check_only=False):
    """Merge 3-file iterations into single .md files in a date dir."""
    iterations = find_iterations(date_dir)
    if not iterations:
        return 0, 0
    
    merged_count = 0
    saved_bytes = 0
    
    for it in iterations:
        ts = it["ts"]
        files = it["files"]
        if len(files) < 2:
            continue  # already merged or partial
        
        merged_path = os.path.join(date_dir, f"{ts}.md")
        if os.path.exists(merged_path):
            continue  # already merged
        
        if check_only:
            # Just report
            total_size = sum(os.path.getsize(os.path.join(date_dir, f)) for f in files)
            saved_bytes += total_size  # estimate
            merged_count += 1
            continue
        
        # Merge
        merged_content = merge_iteration_files(date_dir, ts, files)
        with open(merged_path, "w", encoding="utf-8") as f:
            f.write(merged_content)
        
        # Calculate saved bytes
        old_size = sum(os.path.getsize(os.path.join(date_dir, f)) for f in files)
        new_size = os.path.getsize(merged_path)
        saved_bytes += max(0, old_size - new_size)
        
        # Remove old files
        for f in files:
            os.remove(os.path.join(date_dir, f))
        
        merged_count += 1
    
    return merged_count, saved_bytes


def gzip_old_files(check_only=False):
    """Gzip .md files older than OLD_AGE_DAYS."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=OLD_AGE_DAYS)
    
    gzipped_count = 0
    saved_bytes = 0
    
    for date_str in os.listdir(DIALOG_DIR):
        date_dir = os.path.join(DIALOG_DIR, date_str)
        if not os.path.isdir(date_dir) or not re.match(r"\d{4}-\d{2}-\d{2}", date_str):
            continue
        
        # Parse date
        try:
            file_date = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        
        if file_date >= cutoff:
            continue  # too recent
        
        # Gzip all .md files in old date dirs
        for f in os.listdir(date_dir):
            if not f.endswith(".md") or f.endswith(".md.gz"):
                continue
            md_path = os.path.join(date_dir, f)
            gz_path = md_path + ".gz"
            
            if os.path.exists(gz_path):
                continue
            
            if check_only:
                saved_bytes += os.path.getsize(md_path) // 2  # estimate 50% compression
                gzipped_count += 1
                continue
            
            # Gzip
            with open(md_path, "rb") as f_in:
                with gzip.open(gz_path, "wb") as f_out:
                    shutil.copyfileobj(f_in, f_out)
            
            old_size = os.path.getsize(md_path)
            new_size = os.path.getsize(gz_path)
            saved_bytes += max(0, old_size - new_size)
            
            os.remove(md_path)
            gzipped_count += 1
    
    return gzipped_count, saved_bytes


def optimize_current_dir(check_only=False):
    """Merge current/ 3 files → 1 latest.md."""
    current_dir = os.path.join(DIALOG_DIR, "current")
    if not os.path.isdir(current_dir):
        return False
    
    latest_md = os.path.join(current_dir, "latest.md")
    if os.path.exists(latest_md):
        return True  # already merged
    
    # Find the 3 latest_* files
    user_req = read_file_content(os.path.join(current_dir, "latest_user_request.md"))
    ai_resp = read_file_content(os.path.join(current_dir, "latest_ai_response.md"))
    summary_json = read_file_content(os.path.join(current_dir, "latest_summary.json"))
    
    if not user_req and not ai_resp:
        return False
    
    # Parse summary if exists
    metadata = {}
    if summary_json:
        try:
            metadata = json.loads(summary_json)
        except Exception:
            pass
    
    # Build merged content
    front_matter = "---\n"
    for k in ["date", "time", "latest_date", "latest_timestamp", "saved_at", "last_updated"]:
        if k in metadata:
            front_matter += f"{k}: {metadata[k]}\n"
    front_matter += f"merged_at: {datetime.now(timezone.utc).isoformat()}\n"
    front_matter += "---\n\n"
    
    body = "# Latest Iteration\n\n"
    body += "## User Request\n\n"
    # Extract text after header
    if user_req:
        lines = user_req.split("\n")
        for i, line in enumerate(lines):
            if line.startswith("# "):
                continue
            if line.strip() == "" and i < 3:
                continue
            if line.strip():
                body += "\n".join(lines[i:]) + "\n\n"
                break
    
    body += "## AI Response\n\n"
    if ai_resp:
        lines = ai_resp.split("\n")
        for i, line in enumerate(lines):
            if line.startswith("# "):
                continue
            if line.strip() == "" and i < 3:
                continue
            if line.strip():
                body += "\n".join(lines[i:]) + "\n"
                break
    
    if check_only:
        return True
    
    with open(latest_md, "w", encoding="utf-8") as f:
        f.write(front_matter + body)
    
    # Remove old 3 files
    for old_name in ["latest_user_request.md", "latest_ai_response.md", "latest_summary.json"]:
        old_path = os.path.join(current_dir, old_name)
        if os.path.exists(old_path):
            os.remove(old_path)
    
    return True


def main():
    check_only = "--check" in sys.argv
    
    print("=== Optimize Dialog Storage ===")
    
    # Show before stats
    total_files = 0
    total_size = 0
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full):
            continue
        for f in os.listdir(full):
            if f.endswith((".md", ".json", ".gz")):
                total_files += 1
                total_size += os.path.getsize(os.path.join(full, f))
    
    print(f"\n  Before: {total_files} files, {total_size/1024:.1f} KB")
    
    if check_only:
        print("\n  [Check mode — no writes]\n")
    else:
        print()
    
    # === Phase 1: Merge 3-file iterations → 1 .md per iteration ===
    print("  Phase 1: Merge 3-file iterations → single .md per iteration")
    merged_total = 0
    saved_total = 0
    for date_str in sorted(os.listdir(DIALOG_DIR)):
        date_dir = os.path.join(DIALOG_DIR, date_str)
        if not os.path.isdir(date_dir) or not re.match(r"\d{4}-\d{2}-\d{2}", date_str):
            continue
        merged, saved = optimize_date_dir(date_dir, check_only=check_only)
        merged_total += merged
        saved_total += saved
    print(f"    {'Would merge' if check_only else 'Merged'}: {merged_total} iterations, {'~' if check_only else ''}{saved_total/1024:.1f} KB saved")
    
    # === Phase 2: Merge current/ files ===
    print(f"\n  Phase 2: Merge dialog/current/ 3 files → latest.md")
    if check_only:
        current_merged = os.path.exists(os.path.join(DIALOG_DIR, "current", "latest.md"))
        print(f"    {'Already merged' if current_merged else 'Would merge to latest.md'}")
    else:
        optimize_current_dir(check_only=False)
        print(f"    ✓ Merged to latest.md")
    
    # === Phase 3: Gzip old iterations (>30 days) ===
    print(f"\n  Phase 3: Gzip iterations older than {OLD_AGE_DAYS} days")
    gz_count, gz_saved = gzip_old_files(check_only=check_only)
    print(f"    {'Would gzip' if check_only else 'Gzipped'}: {gz_count} files, {'~' if check_only else ''}{gz_saved/1024:.1f} KB saved")
    
    # Show after stats
    if not check_only:
        total_files_after = 0
        total_size_after = 0
        for date_dir in os.listdir(DIALOG_DIR):
            full = os.path.join(DIALOG_DIR, date_dir)
            if not os.path.isdir(full):
                continue
            for f in os.listdir(full):
                if f.endswith((".md", ".json", ".gz")):
                    total_files_after += 1
                    total_size_after += os.path.getsize(os.path.join(full, f))
        
        print(f"\n  After: {total_files_after} files, {total_size_after/1024:.1f} KB")
        print(f"  Reduction: {total_files - total_files_after} files ({(total_files - total_files_after)/total_files*100:.1f}%), "
              f"{(total_size - total_size_after)/1024:.1f} KB ({(total_size - total_size_after)/total_size*100:.1f}%)")
    
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
