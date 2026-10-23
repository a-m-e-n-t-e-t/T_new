#!/usr/bin/env python3
"""
Scan ALL dialog messages for principle modification keywords.
Generates a report showing which dialog iterations mention principles.

Modes:
  default: scan all dialog + generate report (no modifications)
  --apply: also update principles/CHANGELOG.md with detected mentions
  --check: just print report

Scans:
- ALL merged .md files in dialog/{date}/ dirs
- ALL legacy 3-file iterations (if any remain)
- dialog/current/latest.md (already done by update_principles.py)
"""
import json
import os
import sys
import re
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict

REPO_PATH = "/home/z/my-project/repo_structure"
DIALOG_DIR = f"{REPO_PATH}/dialog"
PRINCIPLES_CHANGELOG = f"{REPO_PATH}/principles/CHANGELOG.md"

# Principle keywords to detect
PRINCIPLE_KEYWORDS = [
    "принцип", "principle",
    "правило", "rule",
    "V-rule", "v_rule",
    "schema-first", "schema primacy",
    "главенств",
    "weakest-link", "weakest link",
    "наследован",
    "layered", "слоист",
    "transactional", "атомарн",
    "AI-38", "гипотеза",
    "v5.*flexure", "пятиосев",
    "auto-update", "автообновл",
    "FK integrity", "FK целостност",
    "deep hierarchy", "глубок.*иерарх",
    "schema.*master", "master.*schema",
    "current/", "current dir",
    "pre-commit", "pre commit",
    "merge.*dialog", "merge.*storage",
    "reg_dgp", "reg_ali",
    "Schema Primacy", "Weakest-Link",
]


def extract_user_request(content):
    """Extract user request text from merged .md or legacy format."""
    # Merged format: ## User Request
    m = re.search(r"## User Request\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Legacy format: ## Полный текст запроса
    m = re.search(r"## Полный текст запроса\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Fallback: whole content
    return content


def scan_dialog_file(filepath):
    """Scan a single dialog file for principle keywords.
    Returns list of (keyword, context_excerpt) matches."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception:
        return []
    
    user_text = extract_user_request(content).lower()
    matches = []
    
    for kw in PRINCIPLE_KEYWORDS:
        # Use regex for wildcards (v5.*flexure, etc.)
        try:
            pattern = kw.replace(".*", ".*?").replace(" ", r"\s+")
            for m in re.finditer(pattern, user_text, re.IGNORECASE):
                # Get context around match (60 chars before + after)
                start = max(0, m.start() - 60)
                end = min(len(user_text), m.end() + 60)
                context = user_text[start:end].replace("\n", " ").strip()
                matches.append({
                    "keyword": kw,
                    "context": context[:200],
                    "position": m.start()
                })
        except re.error:
            # Skip invalid regex
            continue
    
    return matches


def find_all_dialog_files():
    """Find all dialog .md files (merged + legacy formats)."""
    files = []
    if not os.path.exists(DIALOG_DIR):
        return files
    
    for date_dir in sorted(os.listdir(DIALOG_DIR)):
        full_dir = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full_dir) or not re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            continue
        for fn in sorted(os.listdir(full_dir)):
            # Merged format: {ts}.md
            if re.match(r"\d{2}-\d{2}-\d{2}\.md$", fn):
                files.append({
                    "path": os.path.join(full_dir, fn),
                    "date": date_dir,
                    "timestamp": fn.replace(".md", ""),
                    "filename": fn,
                    "format": "merged"
                })
            # Legacy format: {ts}_user_request.md
            elif re.match(r"\d{2}-\d{2}-\d{2}_user_request\.md$", fn):
                files.append({
                    "path": os.path.join(full_dir, fn),
                    "date": date_dir,
                    "timestamp": fn.split("_")[0],
                    "filename": fn,
                    "format": "legacy"
                })
    
    return files


def main():
    apply_mode = "--apply" in sys.argv
    check_only = "--check" in sys.argv
    
    print("=== Scan ALL Dialog for Principle Keywords ===")
    
    all_files = find_all_dialog_files()
    print(f"  Total dialog files to scan: {len(all_files)}")
    
    if not all_files:
        print("  ⚠ No dialog files found")
        return
    
    # === Scan ALL files ===
    print(f"\n  [1/2] Scanning all dialog files...")
    
    matches_by_file = []  # list of {file_info, matches}
    total_matches = 0
    
    for file_info in all_files:
        matches = scan_dialog_file(file_info["path"])
        if matches:
            matches_by_file.append({
                **file_info,
                "matches": matches,
                "match_count": len(matches)
            })
            total_matches += len(matches)
    
    print(f"    Files with principle keywords: {len(matches_by_file)}/{len(all_files)}")
    print(f"    Total keyword matches: {total_matches}")
    
    # === Report ===
    print(f"\n  [2/2] Generating report")
    
    # Show summary by keyword
    by_keyword = defaultdict(int)
    for entry in matches_by_file:
        for m in entry["matches"]:
            by_keyword[m["keyword"]] += 1
    
    print(f"\n  === Matches by keyword ===")
    for kw, cnt in sorted(by_keyword.items(), key=lambda x: -x[1]):
        print(f"    {cnt:4}  {kw}")
    
    # Show chronological list of files with matches
    print(f"\n  === Chronological list of files with principle mentions ===")
    for entry in sorted(matches_by_file, key=lambda x: (x["date"], x["timestamp"])):
        print(f"    {entry['date']}/{entry['filename']} ({entry['match_count']} matches)")
        # Show first 2 matches
        for m in entry["matches"][:2]:
            print(f"      [{m['keyword']}] ...{m['context']}...")
        if entry["match_count"] > 2:
            print(f"      ... +{entry['match_count'] - 2} more matches")
    
    # === Find FIRST dialog message ===
    if all_files:
        first_file = all_files[0]
        print(f"\n  === First dialog message ===")
        print(f"    File: dialog/{first_file['date']}/{first_file['filename']}")
        print(f"    Date: {first_file['date']}, Time: {first_file['timestamp']}")
        
        first_matches = scan_dialog_file(first_file["path"])
        if first_matches:
            print(f"    Principle keywords detected: {len(first_matches)}")
            for m in first_matches[:5]:
                print(f"      [{m['keyword']}] ...{m['context']}...")
        else:
            print(f"    No principle keywords detected in first message")
    
    # === Apply mode: update CHANGELOG with all detected mentions ===
    if apply_mode and matches_by_file:
        print(f"\n  [Apply mode] Updating principles/CHANGELOG.md")
        
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        
        # Build summary
        lines = []
        lines.append(f"\n## {today} — Historical scan\n")
        lines.append(f"Scanned {len(all_files)} dialog files, found principle keywords in {len(matches_by_file)} files ({total_matches} total matches).")
        lines.append("")
        lines.append("### Files with principle mentions:")
        lines.append("")
        for entry in sorted(matches_by_file, key=lambda x: (x["date"], x["timestamp"])):
            lines.append(f"- `{entry['date']}/{entry['filename']}` ({entry['match_count']} matches)")
        
        lines.append("")
        lines.append("### Top keywords:")
        lines.append("")
        for kw, cnt in sorted(by_keyword.items(), key=lambda x: -x[1])[:10]:
            lines.append(f"- `{kw}`: {cnt} matches")
        
        with open(PRINCIPLES_CHANGELOG, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"    ✓ CHANGELOG.md updated with historical scan")
    
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
