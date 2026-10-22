#!/usr/bin/env python3
"""
Auto-update prompts/ — Phase 7 of transactional_update.py.

IMPORTANT: The prompt file is IMMUTABLE — it's the frozen snapshot of the initial
concept (v5.0). It's stored as HISTORY (snapshot of where we started).

The LIVE principles (which can be modified) live in `principles/current/principles.md`,
NOT in the prompt file.

This script:
1. Verifies prompt file exists (immutable snapshot)
2. Detects prompt revision proposals in latest dialog
3. If detected: notes in CHANGELOG (does NOT modify prompt itself)
4. New prompt versions (if user provides them externally) go to prompts/v{version}/prompt.md
   as separate immutable snapshots — current/ stays as the original v5.0

Usage:
  python3 scripts/update_prompts.py          # check + verify
  python3 scripts/update_prompts.py --check  # check only
"""
import json
import os
import sys
import re
import shutil
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
PROMPTS_DIR = f"{REPO_PATH}/prompts"
CURRENT_PROMPT = f"{PROMPTS_DIR}/current/prompt.md"
INDEX_PATH = f"{PROMPTS_DIR}/INDEX.md"
CHANGELOG_PATH = f"{PROMPTS_DIR}/CHANGELOG.md"
EXTERNAL_PROMPT = "/home/z/my-project/upload/skynet_archive_prompt_v5.0.md"
DIALOG_LATEST = f"{REPO_PATH}/dialog/current/latest.md"
FIRST_DIALOG = f"{REPO_PATH}/dialog/2026-10-19/00-00-00.md"

# Keywords indicating prompt revision proposals
PROMPT_KEYWORDS = [
    "промпт", "prompt",
    "v5.1", "v5.2", "v5.3", "v6.0",
    "revision", "ревизия",
    "AI-N12", "meta.*hypothesis",
    "system prompt", "системный промпт",
    "Skynet Archive Manager v5",
    "rule.*revision", "правило.*ревизия",
]


def reimport_external_prompt():
    """Do NOT re-import external prompt — current/ is IMMUTABLE snapshot of v5.0.
    New prompt versions go to prompts/v{version}/prompt.md as separate immutable snapshots."""
    if not os.path.exists(EXTERNAL_PROMPT):
        return False, "external prompt not found"
    
    if not os.path.exists(CURRENT_PROMPT):
        # Initial import only (one-time)
        shutil.copy(EXTERNAL_PROMPT, CURRENT_PROMPT)
        return True, "initial import (one-time, prompt is now IMMUTABLE)"
    
    # Current prompt exists — it's IMMUTABLE, do NOT overwrite
    # If user provides new version externally, it goes to prompts/v{new_version}/
    return False, "prompt is IMMUTABLE (snapshot of v5.0, not overwritten)"


def detect_prompt_revision_request():
    """Check if latest dialog mentions prompt revision."""
    if not os.path.exists(DIALOG_LATEST):
        return None
    
    with open(DIALOG_LATEST, "r", encoding="utf-8") as f:
        content = f.read()
    
    m = re.search(r"## User Request\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
    if not m:
        return None
    
    user_text = m.group(1).lower()
    
    matched = []
    for kw in PROMPT_KEYWORDS:
        try:
            pattern = kw.replace(".*", ".*?").replace(" ", r"\s+")
            if re.search(pattern, user_text, re.IGNORECASE):
                matched.append(kw)
        except re.error:
            continue
    
    if matched:
        return {
            "matched_keywords": matched,
            "user_text_excerpt": user_text[:300]
        }
    return None


def update_first_dialog_reference():
    """Update first dialog message to reference attached prompt."""
    if not os.path.exists(FIRST_DIALOG):
        return False
    
    with open(FIRST_DIALOG, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Check if already references prompt
    if "prompts/current/prompt.md" in content:
        return False  # already references
    
    # Add prompt reference after front-matter
    # Find end of front-matter (---)
    m = re.search(r"^---\n.+?\n---\n", content, re.DOTALL | re.MULTILINE)
    if m:
        insert_pos = m.end()
        prompt_ref = f"\n> **Attached prompt:** `prompts/current/prompt.md` (v5.0, 798 lines)\n> Source: `/home/z/my-project/upload/skynet_archive_prompt_v5.0.md`\n\n"
        new_content = content[:insert_pos] + prompt_ref + content[insert_pos:]
        
        with open(FIRST_DIALOG, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True
    return False


def get_prompt_stats():
    """Get stats from current prompt."""
    if not os.path.exists(CURRENT_PROMPT):
        return {}
    
    with open(CURRENT_PROMPT, "r", encoding="utf-8") as f:
        content = f.read()
    
    line_count = content.count("\n") + 1
    size_kb = os.path.getsize(CURRENT_PROMPT) / 1024
    
    # Extract version from first # header
    version_match = re.search(r"v(\d+\.\d+)", content[:500])
    version = version_match.group(1) if version_match else "5.0"
    
    return {
        "line_count": line_count,
        "size_kb": size_kb,
        "version": version,
        "char_count": len(content)
    }


def save_historical_version(version):
    """Save current prompt as historical v{version}/."""
    hist_dir = os.path.join(PROMPTS_DIR, f"v{version}")
    os.makedirs(hist_dir, exist_ok=True)
    hist_path = os.path.join(hist_dir, "prompt.md")
    shutil.copy(CURRENT_PROMPT, hist_path)
    return hist_path


def update_index(modification_info=None):
    """Regenerate prompts/INDEX.md with stats."""
    stats = get_prompt_stats()
    
    # Count historical versions
    hist_versions = []
    if os.path.exists(PROMPTS_DIR):
        for d in os.listdir(PROMPTS_DIR):
            if d.startswith("v") and os.path.isdir(os.path.join(PROMPTS_DIR, d)):
                hist_versions.append(d)
    
    lines = [
        "# Prompts — INDEX",
        "",
        "> CANONICAL system prompt defining all operational rules for the Skynet Archive agent.",
        f"> Canonical: `prompts/current/prompt.md`",
        f"> Auto-updated by: `scripts/update_prompts.py` (Phase 7 in transactional_update.py)",
        "",
        "## Статистика (auto-updated)",
        "",
        f"- **Current version:** v{stats.get('version', '?')}",
        f"- **Line count:** {stats.get('line_count', '?')}",
        f"- **Size:** {stats.get('size_kb', 0):.1f} KB",
        f"- **Char count:** {stats.get('char_count', '?')}",
        f"- **Last updated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Historical versions:** {len(hist_versions)} ({', '.join(sorted(hist_versions)) if hist_versions else 'none'})",
        f"- **External source:** `/home/z/my-project/upload/skynet_archive_prompt_v5.0.md`",
        f"- **Attached to first dialog:** `dialog/2026-10-19/00-00-00.md`",
        "",
    ]
    
    if modification_info:
        lines.append(f"## Latest modification request")
        lines.append(f"")
        lines.append(f"- **Keywords:** {', '.join(modification_info['matched_keywords'])}")
        lines.append(f"- **User text:** {modification_info['user_text_excerpt'][:200]}...")
        lines.append(f"")
    
    lines.append("## Workflow")
    lines.append("")
    lines.append("1. User provides prompt externally (`/home/z/my-project/upload/...`)")
    lines.append("2. update_prompts.py re-imports to `prompts/current/prompt.md` if newer")
    lines.append("3. Detects prompt revision proposals in dialog (keywords: промпт, prompt, v5.1, etc.)")
    lines.append("4. If detected: save historical + bump version + log in CHANGELOG")
    lines.append("5. User manually applies revision (per AI-N12, agent doesn't modify prompt directly)")
    lines.append("6. Commit (transactional checks run)")
    lines.append("")
    lines.append("## Modification keywords (auto-detect)")
    lines.append("")
    lines.append(", ".join(f"`{kw}`" for kw in PROMPT_KEYWORDS))
    lines.append("")
    
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def update_changelog(modification_info=None, reimported=False):
    """Update prompts/CHANGELOG.md."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    
    if not os.path.exists(CHANGELOG_PATH):
        # Create new
        lines = [
            "# Prompts — CHANGELOG",
            "",
            "Auto-tracked log of prompt modifications.",
            "",
            f"## {today}",
            "",
            "- Initial prompt imported from external source",
            "",
        ]
        with open(CHANGELOG_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return
    
    # Append to existing
    with open(CHANGELOG_PATH, "r", encoding="utf-8") as f:
        existing = f.read()
    
    if today not in existing:
        new_entry = f"\n## {today}\n"
        if reimported:
            new_entry += f"- Re-imported from external source (newer modification time)\n"
        if modification_info:
            new_entry += f"- Auto-detected prompt revision request: {', '.join(modification_info['matched_keywords'])}\n"
        if not reimported and not modification_info:
            new_entry += f"- Auto-update check (no changes)\n"
        with open(CHANGELOG_PATH, "a", encoding="utf-8") as f:
            f.write(new_entry)
    elif modification_info:
        new_entry = f"- Auto-detected prompt revision request: {', '.join(modification_info['matched_keywords'])}\n"
        with open(CHANGELOG_PATH, "a", encoding="utf-8") as f:
            f.write(new_entry)


def main():
    check_only = "--check" in sys.argv
    
    print("=== Phase 7: Auto-update prompts/ (IMMUTABLE snapshot) ===")
    
    # === Step 1: Verify prompt file exists (immutable) ===
    print("  [1/4] Verify prompt file (IMMUTABLE snapshot of v5.0)")
    reimported, msg = reimport_external_prompt()
    print(f"    {msg}")
    
    # === Step 2: Detect prompt revision proposals in latest dialog ===
    print("\n  [2/4] Detect prompt revision proposals in latest dialog")
    modification_info = detect_prompt_revision_request()
    if modification_info:
        print(f"    ⚠ Keywords detected: {', '.join(modification_info['matched_keywords'])}")
        print(f"    User text: {modification_info['user_text_excerpt'][:120]}...")
        print(f"    NOTE: prompt is IMMUTABLE — new versions go to prompts/v{{version}}/")
        print(f"    LIVE principles modification goes to principles/current/principles.md")
    else:
        print(f"    ✓ No prompt revision keywords in latest dialog")
    
    if check_only:
        return
    
    # === Step 3: Update prompts metadata (NOTE: prompt content NOT modified) ===
    print("\n  [3/4] Update prompts/current/prompt.md metadata (IMMUTABLE — no content change)")
    # We only update INDEX.md + CHANGELOG.md, NOT the prompt.md itself
    print(f"    ✓ Prompt content unchanged (IMMUTABLE snapshot)")
    
    # === Step 4: Update INDEX + CHANGELOG + first dialog reference ===
    print("\n  [4/4] Update INDEX.md + CHANGELOG.md + first dialog reference")
    update_index(modification_info)
    print(f"    ✓ INDEX.md updated")
    
    update_changelog(modification_info, reimported)
    print(f"    ✓ CHANGELOG.md updated")
    
    # Update first dialog message to reference prompt (one-time)
    updated_first = update_first_dialog_reference()
    if updated_first:
        print(f"    ✓ First dialog message now references attached prompt")
    else:
        print(f"    ✓ First dialog message already references prompt (or not found)")


if __name__ == "__main__":
    main()
