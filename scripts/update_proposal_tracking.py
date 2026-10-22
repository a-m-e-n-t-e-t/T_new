#!/usr/bin/env python3
"""
Auto-update proposal tracking directories — RESTORED AI-38 principle:
'ПРЕДЛОЖЕНИЕ ПОЛЬЗОВАТЕЛЯ → ГИПОТЕЗА'

Each user request in dialog/ should be captured as a hypothesis in hypotheses/pending/
(then lifecycle: pending → testing → accepted/rejected).

This script:
1. dialog/current/ — copy latest conversation files (latest_user_request.md, etc.)
2. hypotheses/ — RESTORE AI-38: create hypothesis files from new user requests
   - For each user_request.md in dialog/{date}/ that doesn't have a corresponding
     hypothesis file, CREATE one in hypotheses/pending/H{N}_{short_name}.md
   - Update INDEX.md with all hypotheses + stats
3. improvements/ — create/update INDEX.md + CHANGELOG.md

Restored principle from pipeline_v3.py phase1_create_hypothesis (AI-38).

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
    """Find latest date-stamped dir + latest timestamped merged .md file in it.
    Supports BOTH old format (3 files: user_request.md, ai_response.md, summary.json)
    AND new merged format (single {ts}.md file)."""
    if not os.path.exists(DIALOG_DIR):
        return None
    
    date_dirs = []
    for d in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, d)
        if os.path.isdir(full) and re.match(r"\d{4}-\d{2}-\d{2}", d):
            date_dirs.append((d, full))
    
    if not date_dirs:
        return None
    
    date_dirs.sort(key=lambda x: x[0], reverse=True)
    latest_date, latest_dir = date_dirs[0]
    
    # NEW format: merged {ts}.md files (one per iteration)
    merged_files = [f for f in os.listdir(latest_dir) if re.match(r"\d{2}-\d{2}-\d{2}\.md$", f)]
    if merged_files:
        # Use merged format
        latest_ts = sorted(merged_files, reverse=True)[0].replace(".md", "")
        return {
            "date": latest_date,
            "dir": latest_dir,
            "timestamp": latest_ts,
            "files": [latest_ts + ".md"],
            "merged": True
        }
    
    # OLD format: 3 files per iteration (user_request.md, ai_response.md, summary.json)
    by_ts = {}
    for f in os.listdir(latest_dir):
        m = re.match(r"(\d{2}-\d{2}-\d{2})_", f)
        if m:
            ts = m.group(1)
            by_ts.setdefault(ts, []).append(f)
    
    if not by_ts:
        return None
    
    latest_ts = sorted(by_ts.keys(), reverse=True)[0]
    return {
        "date": latest_date,
        "dir": latest_dir,
        "timestamp": latest_ts,
        "files": by_ts[latest_ts],
        "merged": False
    }


def update_dialog_current():
    """Update dialog/current/ with latest conversation file.
    NEW format: copies merged {ts}.md → latest.md (single file)
    OLD format: copies 3 files → latest_*.{md,json}"""
    print("  [1/3] dialog/current/ — copying latest conversation")
    
    info = find_latest_conversation()
    if not info:
        print("    ⚠ No date-stamped conversation dirs found — skipping")
        return False
    
    current_dir = os.path.join(DIALOG_DIR, "current")
    os.makedirs(current_dir, exist_ok=True)
    
    if info.get("merged"):
        # NEW merged format — copy single .md → latest.md
        src_path = os.path.join(info["dir"], info["files"][0])
        dst_path = os.path.join(current_dir, "latest.md")
        with open(src_path, "r", encoding="utf-8") as f_in:
            content = f_in.read()
        with open(dst_path, "w", encoding="utf-8") as f_out:
            f_out.write(content)
        print(f"    ✓ latest.md ← {info['date']}/{info['files'][0]}")
    else:
        # OLD format — copy 3 files
        type_map = {
            "user_request.md": "latest_user_request.md",
            "ai_response.md": "latest_ai_response.md",
            "summary.json": "latest_summary.json",
        }
        for orig_file in info["files"]:
            for src_suffix, dst_name in type_map.items():
                if orig_file.endswith(src_suffix):
                    src_path = os.path.join(info["dir"], orig_file)
                    dst_path = os.path.join(current_dir, dst_name)
                    with open(src_path, "r", encoding="utf-8") as f_in:
                        content = f_in.read()
                    with open(dst_path, "w", encoding="utf-8") as f_out:
                        f_out.write(content)
                    print(f"    ✓ {dst_name} ← {info['date']}/{orig_file}")
                    break
    
    # Update session_context.json
    session_ctx = {
        "latest_date": info["date"],
        "latest_timestamp": info["timestamp"],
        "latest_dir": f"dialog/{info['date']}/",
        "files_in_latest": info["files"],
        "merged": info.get("merged", False),
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "session_id": "auto-tracked"
    }
    with open(os.path.join(current_dir, "session_context.json"), "w", encoding="utf-8") as f:
        json.dump(session_ctx, f, ensure_ascii=False, indent=2)
    print(f"    ✓ session_context.json updated")
    
    return True


# === 2. HYPOTHESES — RESTORED AI-38 PRINCIPLE ===

def find_existing_hypothesis_numbers():
    """Find all existing H{N} numbers across all status dirs."""
    existing = []
    for status in ["pending", "testing", "accepted", "rejected"]:
        d = os.path.join(HYPOTHESES_DIR, status)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            m = re.match(r"(?:Meta_)?H(\d+)_", fn)
            if m:
                existing.append(int(m.group(1)))
    return existing


def get_dialog_user_requests():
    """Get all user_request entries from all date-stamped dialog dirs.
    Supports BOTH old (3 files) and new (merged .md) formats.
    Returns list of dicts with: date, timestamp, file, path, merged (bool)."""
    requests = []
    if not os.path.exists(DIALOG_DIR):
        return requests
    
    for d in sorted(os.listdir(DIALOG_DIR)):
        full_dir = os.path.join(DIALOG_DIR, d)
        if not os.path.isdir(full_dir) or not re.match(r"\d{4}-\d{2}-\d{2}", d):
            continue
        
        # NEW merged format: {ts}.md files
        for fn in sorted(os.listdir(full_dir)):
            m = re.match(r"(\d{2}-\d{2}-\d{2})\.md$", fn)
            if m:
                ts = m.group(1)
                requests.append({
                    "date": d, "timestamp": ts, "file": fn,
                    "path": os.path.join(full_dir, fn), "merged": True
                })
                continue
        
        # OLD format: {ts}_user_request.md files
        for fn in sorted(os.listdir(full_dir)):
            m = re.match(r"(\d{2}-\d{2}-\d{2})_user_request\.md$", fn)
            if m:
                ts = m.group(1)
                requests.append({
                    "date": d, "timestamp": ts, "file": fn,
                    "path": os.path.join(full_dir, fn), "merged": False
                })
    
    return requests


def hypothesis_exists_for_dialog(date, timestamp, existing_hyps):
    """Check if a hypothesis file already references this dialog entry."""
    for status in ["pending", "testing", "accepted", "rejected"]:
        d = os.path.join(HYPOTHESES_DIR, status)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if not fn.endswith(".md"):
                continue
            try:
                with open(os.path.join(d, fn), "r", encoding="utf-8") as f:
                    content = f.read(3000)
                # Look for either merged {ts}.md or old {ts}_user_request.md reference
                if f"dialog/{date}/{timestamp}_" in content or f"dialog/{date}/{timestamp}.md" in content:
                    return True
            except Exception:
                continue
    return False


def extract_user_request_brief(path, max_chars=200, merged=False):
    """Extract brief description from user_request file.
    For NEW merged format: extract from '## User Request' section.
    For OLD format: extract from after H1 header."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        
        if merged:
            # NEW format: find ## User Request section
            m = re.search(r"## User Request\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
            if m:
                brief = m.group(1).strip()
                for line in brief.split("\n"):
                    line = line.strip()
                    if line:
                        return line[:max_chars]
        else:
            # OLD format: find content after H1 header
            m = re.search(r"## Полный текст запроса\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
            if m:
                brief = m.group(1).strip()
                for line in brief.split("\n"):
                    line = line.strip()
                    if line:
                        return line[:max_chars]
            # Fallback: first non-empty non-header line
            for line in content.split("\n"):
                line = line.strip()
                if line and not line.startswith("#") and not line.startswith("---"):
                    return line[:max_chars]
        
        # Generic fallback
        for line in content.split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and not line.startswith("---"):
                return line[:max_chars]
    except Exception:
        pass
    return "User request"


def transliterate(text):
    """Transliterate Russian → Latin for filename."""
    tr_map = {
        'а':'a','б':'b','в':'v','г':'g','д':'d','е':'e','ё':'e','ж':'zh','з':'z',
        'и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r',
        'с':'s','т':'t','у':'u','ф':'f','х':'h','ц':'c','ч':'ch','ш':'sh','щ':'sch',
        'ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'
    }
    result = "".join(tr_map.get(c, c) for c in text.lower())
    # Keep only alphanumeric + -_
    result = re.sub(r"[^a-zA-Z0-9_-]", "", result.replace(" ", "_"))
    return result[:50].rstrip("_") or "user_request"


def create_hypothesis_from_dialog(dialog_info, hyp_num):
    """Create a hypothesis file in hypotheses/pending/ from a dialog user_request."""
    brief = extract_user_request_brief(dialog_info["path"], merged=dialog_info.get("merged", False))
    short_name = transliterate(brief)
    
    hyp_filename = f"H{hyp_num}_{short_name}.md"
    hyp_path = os.path.join(HYPOTHESES_DIR, "pending", hyp_filename)
    
    os.makedirs(os.path.dirname(hyp_path), exist_ok=True)
    
    # Source filename depends on format
    if dialog_info.get("merged"):
        source_file = f"{dialog_info['timestamp']}.md"
    else:
        source_file = f"{dialog_info['timestamp']}_user_request.md"
    
    content = f"""# Hypothesis H{hyp_num} (auto-captured from dialog)

> **AI-38 principle:** Каждое предложение пользователя = гипотеза, требующая проверки, доработки и оптимизации.

## Source

- **Dialog:** dialog/{dialog_info['date']}/{source_file}
- **Date:** {dialog_info['date']}
- **Time:** {dialog_info['timestamp'].replace('-', ':')} UTC
- **Status:** pending (auto-captured)
- **Format:** {"merged" if dialog_info.get("merged") else "legacy 3-file"}

## Brief

{brief}

## Full User Request

See source dialog file for full text.

## Lifecycle

- [x] **Phase 1:** Auto-captured from dialog (AI-38)
- [ ] **Phase 2:** Analysis (contradictions, duplicates, optimization)
- [ ] **Phase 3:** Web-search verification
- [ ] **Phase 4:** Schema analysis (if schema change needed)
- [ ] **Phase 5+:** Execution
- [ ] **Final:** Decision (accepted/rejected)

## Auto-generated

- **Captured:** {datetime.now(timezone.utc).isoformat()}
- **Method:** update_proposal_tracking.py (RESTORED AI-38 from pipeline_v3.py)
"""
    
    with open(hyp_path, "w", encoding="utf-8") as f:
        f.write(content)
    
    return hyp_filename


def update_hypotheses_index():
    """RESTORED AI-38: Auto-capture hypotheses from dialog + regenerate INDEX.md."""
    print("  [2/3] hypotheses/ — RESTORED AI-38 (user proposals → hypotheses)")
    
    if not os.path.exists(HYPOTHESES_DIR):
        print("    ⚠ hypotheses/ dir not found — skipping")
        return False
    
    # === Step A: Auto-capture hypotheses from new dialog entries ===
    existing_nums = find_existing_hypothesis_numbers()
    next_num = max(existing_nums, default=0) + 1
    
    dialog_requests = get_dialog_user_requests()
    created_count = 0
    for req in dialog_requests:
        if not hypothesis_exists_for_dialog(req["date"], req["timestamp"], existing_nums):
            # Create new hypothesis
            filename = create_hypothesis_from_dialog(req, next_num)
            print(f"    ✓ Auto-captured: pending/{filename}")
            print(f"      Source: dialog/{req['date']}/{req['timestamp']}_user_request.md")
            next_num += 1
            created_count += 1
    
    if created_count == 0:
        print(f"    ✓ All {len(dialog_requests)} dialog requests already have hypotheses")
    else:
        print(f"    ✓ Created {created_count} new hypotheses from dialog")
    
    # === Step B: Regenerate INDEX.md ===
    counts = {}
    all_hyps = {}
    for status in ["accepted", "pending", "testing", "rejected"]:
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
    
    lines = [
        "# Hypotheses — INDEX",
        "",
        "> Согласно AI-38 — каждое предложение пользователя трактуется как гипотеза, требующая проверки, доработки и оптимизации.",
        "> Каждый запрос пользователя в dialog/ автоматически создаёт гипотезу в pending/ (RESTORED принцип).",
        "",
        "## Статистика (auto-updated)",
        "",
        f"- **Total hypotheses:** {total}",
        f"- **Accepted:** {accepted}",
        f"- **Pending:** {counts.get('pending', 0)}",
        f"- **Testing:** {counts.get('testing', 0)}",
        f"- **Rejected:** {counts.get('rejected', 0)}",
        f"- **Acceptance rate:** {rate:.1f}% ({accepted}/{total})",
        f"- **Auto-captured this run:** {created_count}",
        f"- **Last updated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        "## Lifecycle (per AI-38 / pipeline_v3.py)",
        "",
        "1. User sends request → dialog/{date}/{ts}_user_request.md",
        "2. update_proposal_tracking.py auto-captures → hypotheses/pending/H{N}_*.md",
        "3. Phase 2-4: Analysis (contradictions, web-search, schema)",
        "4. Phase 5+: Execution",
        "5. Final: pending → testing → accepted/rejected (file moved between subdirs)",
        "",
    ]
    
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
    
    index_path = os.path.join(HYPOTHESES_DIR, "INDEX.md")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    
    print(f"    ✓ INDEX.md updated: {total} hypotheses ({accepted} accepted, {rate:.1f}% rate)")
    return True


def extract_hypothesis_brief(filepath):
    """Extract brief description from hypothesis file."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read(2000)
        # Try "## Brief" section first (our format)
        m = re.search(r"## Brief\s*\n\s*(.+?)(?:\n##|\Z)", content, re.DOTALL)
        if m:
            brief = m.group(1).strip()
            for line in brief.split("\n"):
                line = line.strip()
                if line:
                    return line[:200]
        # First H1 or H2
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("# "):
                return line[2:][:200]
            if line.startswith("## "):
                return line[3:][:200]
        for line in content.split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                return line[:200]
    except Exception:
        pass
    return ""


# === 3. IMPROVEMENTS AUTO-UPDATE ===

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
    
    # CHANGELOG
    changelog_path = os.path.join(IMPROVEMENTS_DIR, "CHANGELOG.md")
    if not os.path.exists(changelog_path):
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
        with open(changelog_path, "r", encoding="utf-8") as f:
            existing = f.read()
        today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
        if today not in existing:
            new_entry = f"\n## {today}\n\n- Auto-update: {total} improvements ({applied} applied, {counts.get('pending',0)} pending, {counts.get('rejected',0)} rejected)\n"
            with open(changelog_path, "a", encoding="utf-8") as f:
                f.write(new_entry)
            print(f"    ✓ CHANGELOG.md updated with today's entry")
    
    return True


def main():
    check_only = "--check" in sys.argv
    
    print("=== Update Proposal Tracking Dirs (RESTORED AI-38) ===")
    
    if check_only:
        print("  [Check mode — no writes]")
        info = find_latest_conversation()
        if info:
            print(f"  Latest dialog: {info['date']}/{info['timestamp']}")
            # Check if hypothesis exists for it
            existing_nums = find_existing_hypothesis_numbers()
            requests = get_dialog_user_requests()
            uncaptured = sum(1 for r in requests if not hypothesis_exists_for_dialog(r["date"], r["timestamp"], existing_nums))
            print(f"  Dialog requests without hypothesis: {uncaptured}")
        return
    
    updated_dialog = update_dialog_current()
    updated_hyp = update_hypotheses_index()
    updated_imp = update_improvements_index()
    
    print()
    print("=== Summary ===")
    print(f"  dialog/current/: {'✓ updated' if updated_dialog else '⚠ skipped'}")
    print(f"  hypotheses/ (RESTORED AI-38): {'✓ updated' if updated_hyp else '⚠ skipped'}")
    print(f"  improvements/: {'✓ updated' if updated_imp else '⚠ skipped'}")


if __name__ == "__main__":
    main()
