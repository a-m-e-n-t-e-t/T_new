#!/usr/bin/env python3
"""
Auto-update principles/ — Phase 6 of transactional_update.py.

Principles are stored in:
- principles/current/principles.md (canonical latest)
- principles/v{version}/principles.md (historical, when modified)
- principles/INDEX.md (stats)
- principles/CHANGELOG.md (modification log)

Auto-update actions:
1. Read latest user requests from dialog/current/latest.md
2. Detect if any proposal modifies a principle (keyword-based)
3. If yes:
   - Save current principles → principles/v{version}/principles.md (historical)
   - Note modification in CHANGELOG.md
   - Bump version in principles/current/principles.md
4. Regenerate INDEX.md with stats
5. Update "last_updated" timestamp

This script is NON-DESTRUCTIVE — it doesn't modify principle text,
only tracks when modifications might be needed (user must manually edit text).

Usage:
  python3 scripts/update_principles.py          # check + update metadata
  python3 scripts/update_principles.py --check  # check only
"""
import json
import os
import sys
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

REPO_PATH = "/home/z/my-project/repo_structure"
PRINCIPLES_DIR = f"{REPO_PATH}/principles"
CURRENT_PRINCIPLES = f"{PRINCIPLES_DIR}/current/principles.md"
INDEX_PATH = f"{PRINCIPLES_DIR}/INDEX.md"
CHANGELOG_PATH = f"{PRINCIPLES_DIR}/CHANGELOG.md"
DIALOG_LATEST = f"{REPO_PATH}/dialog/current/latest.md"

# Keywords that indicate a user proposal might modify principles
PRINCIPLE_KEYWORDS = [
    "принцип", "principle",
    "правило", "rule",
    "V-rule", "v_rule",
    "schema-first", "schema primacy", "schema primacy",
    "главенств", "schema.*master", "master.*schema",
    "weakest-link", "weakest link", "наследован",
    "layered", "слоист",
    "transactional", "atomic", "атомарн",
    "AI-38", "гипотеза",
    "v5.*flexure", "пятиосев",
    "auto-update", "автообновл",
    "FK integrity", "FK целостност",
]


def read_current_principles():
    """Read current principles.md content."""
    if not os.path.exists(CURRENT_PRINCIPLES):
        return None
    with open(CURRENT_PRINCIPLES, "r", encoding="utf-8") as f:
        return f.read()


def parse_front_matter(content):
    """Parse YAML front-matter from markdown."""
    m = re.match(r"^---\n(.+?)\n---\n", content, re.DOTALL)
    if not m:
        return {}, content
    fm_text = m.group(1)
    body = content[m.end():]
    
    # Parse simple YAML (key: value)
    fm = {}
    for line in fm_text.split("\n"):
        if ":" in line:
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
    return fm, body


def get_principle_count(content):
    """Count ## Принцип N: headers."""
    return len(re.findall(r"^## Принцип \d+:", content, re.MULTILINE))


def detect_principle_modification_request():
    """Check if latest dialog user request mentions principle keywords.
    Also checks first message + scans all dialog for principle mentions."""
    if not os.path.exists(DIALOG_LATEST):
        return None
    
    with open(DIALOG_LATEST, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extract User Request section
    m = re.search(r"## User Request\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
    if not m:
        return None
    
    user_text = m.group(1).lower()
    
    matched_keywords = []
    for kw in PRINCIPLE_KEYWORDS:
        # Use regex for wildcards
        try:
            pattern = kw.replace(".*", ".*?").replace(" ", r"\s+")
            if re.search(pattern, user_text, re.IGNORECASE):
                matched_keywords.append(kw)
        except re.error:
            continue
    
    if matched_keywords:
        return {
            "matched_keywords": matched_keywords,
            "user_text_excerpt": user_text[:300],
            "scope": "latest"
        }
    return None


def scan_all_dialog_for_principles():
    """Scan ALL dialog files (not just latest) for principle keywords.
    Returns summary of files with matches + first message check."""
    all_files = []
    if not os.path.exists(DIALOG_DIR := f"{REPO_PATH}/dialog"):
        return None
    
    for date_dir in sorted(os.listdir(DIALOG_DIR)):
        full_dir = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full_dir) or not re.match(r"\d{4}-\d{2}-\d{2}", date_dir):
            continue
        for fn in sorted(os.listdir(full_dir)):
            if re.match(r"\d{2}-\d{2}-\d{2}\.md$", fn):
                all_files.append({
                    "path": os.path.join(full_dir, fn),
                    "date": date_dir,
                    "filename": fn,
                    "format": "merged"
                })
            elif re.match(r"\d{2}-\d{2}-\d{2}_user_request\.md$", fn):
                all_files.append({
                    "path": os.path.join(full_dir, fn),
                    "date": date_dir,
                    "filename": fn,
                    "format": "legacy"
                })
    
    if not all_files:
        return None
    
    files_with_matches = []
    for file_info in all_files:
        try:
            with open(file_info["path"], "r", encoding="utf-8") as f:
                content = f.read()
            
            # Extract user request
            m = re.search(r"## User Request\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
            if not m:
                m = re.search(r"## Полный текст запроса\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
            if not m:
                continue
            
            user_text = m.group(1).lower()
            matched_kws = []
            for kw in PRINCIPLE_KEYWORDS:
                try:
                    pattern = kw.replace(".*", ".*?").replace(" ", r"\s+")
                    if re.search(pattern, user_text, re.IGNORECASE):
                        matched_kws.append(kw)
                except re.error:
                    continue
            
            if matched_kws:
                files_with_matches.append({
                    "file": f"{file_info['date']}/{file_info['filename']}",
                    "matched_keywords": matched_kws,
                    "user_text_excerpt": user_text[:200]
                })
        except Exception:
            continue
    
    return {
        "total_files_scanned": len(all_files),
        "files_with_matches": len(files_with_matches),
        "first_file": all_files[0]["date"] + "/" + all_files[0]["filename"] if all_files else None,
        "first_message_has_keywords": any(
            f["file"] == (all_files[0]["date"] + "/" + all_files[0]["filename"])
            for f in files_with_matches
        ) if all_files else False,
        "files": files_with_matches
    }


def save_historical_version(version):
    """Save current principles as historical v{version}/."""
    hist_dir = os.path.join(PRINCIPLES_DIR, f"v{version}")
    os.makedirs(hist_dir, exist_ok=True)
    hist_path = os.path.join(hist_dir, "principles.md")
    shutil.copy(CURRENT_PRINCIPLES, hist_path)
    return hist_path


def update_principles_metadata(modification_info=None):
    """Update principles/current/principles.md metadata (last_updated, version)."""
    content = read_current_principles()
    if not content:
        return False
    
    fm, body = parse_front_matter(content)
    current_version = fm.get("version", "1.0")
    
    # Update last_updated
    fm["last_updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    # If modification detected, bump version + add note
    if modification_info:
        # Parse version (e.g., "1.0" → minor bump "1.1")
        parts = current_version.split(".")
        if len(parts) == 2:
            parts[1] = str(int(parts[1]) + 1)
            new_version = ".".join(parts)
        else:
            new_version = current_version + ".1"
        
        # Save historical
        save_historical_version(current_version)
        fm["version"] = new_version
        fm["last_modification"] = (
            f"User proposal detected with keywords: {', '.join(modification_info['matched_keywords'])}. "
            f"Review and apply manually if principle text needs update."
        )
    
    # Rebuild content
    fm_lines = ["---"]
    for k, v in fm.items():
        fm_lines.append(f"{k}: {v}")
    fm_lines.append("---")
    fm_lines.append("")
    
    new_content = "\n".join(fm_lines) + body
    
    with open(CURRENT_PRINCIPLES, "w", encoding="utf-8") as f:
        f.write(new_content)
    
    return True


def update_index():
    """Regenerate principles/INDEX.md with stats."""
    content = read_current_principles()
    if not content:
        return False
    
    fm, _ = parse_front_matter(content)
    principle_count = get_principle_count(content)
    version = fm.get("version", "?")
    last_updated = fm.get("last_updated", "?")
    
    # Count historical versions
    hist_versions = []
    if os.path.exists(PRINCIPLES_DIR):
        for d in os.listdir(PRINCIPLES_DIR):
            if d.startswith("v") and os.path.isdir(os.path.join(PRINCIPLES_DIR, d)):
                hist_versions.append(d)
    
    lines = [
        "# Principles — INDEX",
        "",
        "> Свод принципов, управляющих развитием репозитория Skynet Archive.",
        f"> Canonical: `principles/current/principles.md`",
        f"> Auto-updated by: `scripts/update_principles.py` (Phase 6 in transactional_update.py)",
        "",
        "## Статистика (auto-updated)",
        "",
        f"- **Total principles:** {principle_count}",
        f"- **Current version:** {version}",
        f"- **Last updated:** {last_updated}",
        f"- **Historical versions:** {len(hist_versions)} ({', '.join(sorted(hist_versions)) if hist_versions else 'none'})",
        f"- **Auto-update timestamp:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "## Workflow",
        "",
        "1. User proposal captured as hypothesis (AI-38, Принцип 3)",
        "2. update_principles.py detects principle-modification keywords",
        "3. If detected:",
        "   - Save current → `principles/v{version}/principles.md` (historical)",
        "   - Bump version in `principles/current/principles.md`",
        "   - Note in CHANGELOG.md",
        "4. User manually reviews + edits principle text",
        "5. Commit (transactional checks run)",
        "",
        "## Modification keywords (auto-detect)",
        "",
        ", ".join(f"`{kw}`" for kw in PRINCIPLE_KEYWORDS),
        "",
        "## Principle list (auto-extracted from current)",
        "",
    ]
    
    # Extract principle headers
    for m in re.finditer(r"^## (Принцип \d+: .+)$", content, re.MULTILINE):
        lines.append(f"- {m.group(1)}")
    
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    
    return True


def update_changelog(modification_info=None):
    """Update/create principles/CHANGELOG.md."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    if not os.path.exists(CHANGELOG_PATH):
        # Create new
        lines = [
            "# Principles — CHANGELOG",
            "",
            "Auto-tracked log of principle modifications.",
            "",
            f"## {today}",
            "",
            f"- Initial principles document created (12 principles, version 1.0)",
            f"- Extracted from pipeline_v3.py, transactional_update.py, worklog.md",
            "",
        ]
        with open(CHANGELOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return True
    
    # Append to existing
    with open(CHANGELOG_PATH, "r", encoding="utf-8") as f:
        existing = f.read()
    
    if modification_info:
        # Check if today's entry exists
        if today not in existing:
            new_entry = f"\n## {today}\n\n- Auto-detected: user proposal mentions principle keywords ({', '.join(modification_info['matched_keywords'])})\n"
            with open(CHANGELOG_PATH, "a", encoding="utf-8") as f:
                f.write(new_entry)
        else:
            # Append to today's section
            new_entry = f"- Auto-detected: user proposal mentions principle keywords ({', '.join(modification_info['matched_keywords'])})\n"
            # Find today's section and append
            lines = existing.split("\n")
            insert_idx = None
            for i, line in enumerate(lines):
                if line.startswith(f"## {today}"):
                    # Find next ## or end
                    for j in range(i + 1, len(lines)):
                        if lines[j].startswith("## "):
                            insert_idx = j
                            break
                    else:
                        insert_idx = len(lines)
                    break
            if insert_idx is not None:
                lines.insert(insert_idx, new_entry.rstrip("\n"))
                with open(CHANGELOG_PATH, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines))
    
    return True


def main():
    check_only = "--check" in sys.argv
    
    print("=== Phase 6: Auto-update principles/ ===")
    
    if not os.path.exists(CURRENT_PRINCIPLES):
        print(f"  ⚠ {CURRENT_PRINCIPLES} not found — skipping")
        return
    
    # === Step 1: Detect principle modification in latest dialog ===
    print("  [1/4] Detecting principle modification in LATEST dialog")
    modification_info = detect_principle_modification_request()
    
    if modification_info:
        print(f"    ⚠ LATEST message keywords: {', '.join(modification_info['matched_keywords'])}")
        print(f"    User text: {modification_info['user_text_excerpt'][:120]}...")
    else:
        print("    ✓ No principle keywords in latest dialog")
    
    # === Step 2: Scan ALL dialog for principle mentions ===
    print("\n  [2/4] Scanning ALL dialog history for principle mentions")
    scan_result = scan_all_dialog_for_principles()
    
    if scan_result:
        print(f"    Total files scanned: {scan_result['total_files_scanned']}")
        print(f"    Files with principle keywords: {scan_result['files_with_matches']}")
        print(f"    First dialog file: {scan_result.get('first_file', 'N/A')}")
        print(f"    First message has principle keywords: {scan_result.get('first_message_has_keywords', False)}")
        
        if scan_result['files']:
            print(f"\n    === Files with principle mentions ===")
            for entry in scan_result['files'][:10]:
                print(f"      • {entry['file']}: {', '.join(entry['matched_keywords'])}")
            if len(scan_result['files']) > 10:
                print(f"      ... +{len(scan_result['files']) - 10} more")
    
    if check_only:
        return
    
    # === Step 3: Update principles metadata (version bump if modification detected) ===
    print("\n  [3/4] Updating principles/current/principles.md metadata")
    if modification_info:
        content = read_current_principles()
        fm, _ = parse_front_matter(content)
        old_version = fm.get("version", "1.0")
        hist_path = save_historical_version(old_version)
        print(f"    ✓ Saved historical: principles/v{old_version}/principles.md")
    
    update_principles_metadata(modification_info)
    print(f"    ✓ Updated metadata (last_updated)")
    
    # === Step 4: Regenerate INDEX.md + update CHANGELOG.md ===
    print("\n  [4/4] Regenerating INDEX.md + updating CHANGELOG.md")
    update_index()
    print(f"    ✓ INDEX.md updated")
    
    update_changelog(modification_info)
    
    # Add comprehensive scan results to CHANGELOG if any matches
    if scan_result and scan_result['files_with_matches'] > 0:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with open(CHANGELOG_PATH, "r", encoding="utf-8") as f:
            existing = f.read()
        
        scan_entry = f"\n### {today} — Full dialog scan\n"
        scan_entry += f"Scanned {scan_result['total_files_scanned']} dialog files. "
        scan_entry += f"Found principle keywords in {scan_result['files_with_matches']} files.\n\n"
        scan_entry += "Files with principle mentions:\n"
        for entry in scan_result['files'][:20]:
            scan_entry += f"- `{entry['file']}`: {', '.join(entry['matched_keywords'])}\n"
        if len(scan_result['files']) > 20:
            scan_entry += f"- ... +{len(scan_result['files']) - 20} more\n"
        
        if today in existing:
            # Append to today's section
            with open(CHANGELOG_PATH, "a", encoding="utf-8") as f:
                f.write(scan_entry)
        else:
            with open(CHANGELOG_PATH, "a", encoding="utf-8") as f:
                f.write(f"\n## {today}\n{scan_entry}")
        
        print(f"    ✓ CHANGELOG.md updated with full scan results")
    elif modification_info:
        print(f"    ✓ CHANGELOG.md updated with modification note")
    else:
        print(f"    ✓ CHANGELOG.md (no changes today)")


if __name__ == "__main__":
    main()
