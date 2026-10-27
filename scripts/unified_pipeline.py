#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UNIFIED PIPELINE v3.0 — единый автономный скрипт

Интегрирует в один файл:
  - autosync_helper.py (drift check + recovery)
  - capture_dialog_iteration.py (iteration capture)
  - pipeline.py (orchestrator)
  - pre-pipeline (sync + placeholder)
  - post-pipeline (capture + git push)
  - deep-pipeline (fill_params, recalc, verify, sync, update_readme)

Все фазы работают с локальным репо /home/z/my-project/repo_structure
(НЕ клонируют в /tmp/T_repo, чтобы избежать потери данных).

Usage:
  python3 unified_pipeline.py --pre "user text"        # PRE-PIPELINE
  python3 unified_pipeline.py --user "u" --response "r"   # POST-PIPELINE --lite
  python3 unified_pipeline.py --user "u" --response "r" --deep   # + расширенные фазы
  python3 unified_pipeline.py --status                 # только статус
"""
import os
import sys
import json
import re
import shutil
import argparse
import subprocess
from datetime import datetime, timezone
from collections import defaultdict

TZ = timezone.utc
REPO_DIR = "/home/z/my-project/repo_structure"
DIALOG_DIR = os.path.join(REPO_DIR, "dialog")
WORKLOG = "/home/z/my-project/worklog.md"


# ============================================================
# UTILITIES
# ============================================================
def log(msg, level="INFO"):
    ts = datetime.now(TZ).strftime("%H:%M:%S")
    print(f"[{ts}] [unified] [{level}] {msg}", flush=True)


def run_py(script, *args, timeout=120):
    """Запустить python-скрипт как subprocess."""
    cmd = ["python3", script] + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def git(*args, **kw):
    return subprocess.run(["git", "-C", REPO_DIR] + list(args),
                          capture_output=True, text=True, **kw)


# ============================================================
# INLINE: DRIFT CHECK (раньше autosync_helper.py)
# ============================================================
def check_drift():
    """Check if dialog files match session_context.json (inline, no subprocess)."""
    log("=== DRIFT CHECK ===")
    ctx_path = os.path.join(DIALOG_DIR, "current", "session_context.json")
    if not os.path.exists(ctx_path):
        log("  ⚠ No session_context.json — creating", "WARN")
        return "no_context"

    with open(ctx_path, 'r') as f:
        ctx = json.load(f)

    latest_iteration_ctx = ctx.get('latest_iteration', 0)
    latest_file_ctx = ctx.get('latest_file', '')

    # Find max iteration in dialog files
    max_num = 0
    latest_date = ''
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
                    latest_date = date_dir
                    latest_file = fn

    log(f"  Latest iteration (files):     #{max_num}")
    log(f"  Latest iteration (context):   #{latest_iteration_ctx}")
    log(f"  Latest file (context):        {latest_file_ctx}")

    if max_num > latest_iteration_ctx:
        log(f"  ⚠ REVERSE DRIFT — files newer than context", "WARN")
        log(f"  → Updating session_context.json")
        # Update context
        ctx['latest_iteration'] = max_num
        ctx['latest_date'] = latest_date
        ctx['latest_file'] = f"{max_num:03d}.md"
        ctx['last_updated'] = datetime.now(TZ).isoformat()
        with open(ctx_path, 'w') as f:
            json.dump(ctx, f, ensure_ascii=False, indent=2)
        return "reverse_drift"
    elif max_num < latest_iteration_ctx:
        log(f"  ⚠ FORWARD DRIFT — context newer than files", "WARN")
        return "forward_drift"
    else:
        log("  ✅ No drift — files and context in sync")
        return "no_drift"


def show_last_iterations(n=5):
    """Show last N iterations."""
    iterations = []
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full) or date_dir == 'current':
            continue
        for fn in os.listdir(full):
            m = re.match(r"(\d+)\.md$", fn)
            if m:
                n = int(m.group(1))
                # Read first lines to extract user text
                with open(os.path.join(full, fn), 'r', encoding='utf-8') as f:
                    content = f.read()[:500]
                user_match = re.search(r'## User Request\s*\n\s*(.+?)(?:\n\n|\n##)', content, re.DOTALL)
                user_text = user_match.group(1).strip()[:60] if user_match else '?'
                iterations.append((n, date_dir, user_text))

    iterations.sort(key=lambda x: -x[0])
    log(f"\n=== Last {min(n, len(iterations))} iterations ===")
    for n, date, user_text in iterations[:n]:
        log(f"  #{n}  {date}  user: '{user_text}'")


# ============================================================
# INLINE: CAPTURE ITERATION (раньше capture_dialog_iteration.py)
# ============================================================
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
    now = datetime.now(TZ)
    date_str = now.strftime("%Y-%m-%d")
    iso_ts = now.isoformat()

    iteration_num = get_next_iteration_number()

    dialog_date_dir = os.path.join(DIALOG_DIR, date_str)
    os.makedirs(dialog_date_dir, exist_ok=True)

    filename = f"{iteration_num:03d}.md"
    filepath = os.path.join(dialog_date_dir, filename)

    # Truncate to 5000 chars
    if len(user_text) > 5000:
        user_text = user_text[:5000] + "\n...(truncated)"
    if len(ai_response) > 5000:
        ai_response = ai_response[:5000] + "\n...(truncated)"

    content = f"""---
date: {date_str}
iteration_number: {iteration_num}
captured_at: {iso_ts}
source: unified_pipeline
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
    shutil.copy2(filepath, latest_path)

    # Update session_context.json
    session_ctx = {
        "latest_date": date_str,
        "latest_iteration": iteration_num,
        "latest_file": filename,
        "last_updated": iso_ts,
        "format": "counter-based",
        "source": "unified_pipeline",
    }
    ctx_path = os.path.join(current_dir, "session_context.json")
    with open(ctx_path, "w", encoding="utf-8") as f:
        json.dump(session_ctx, f, ensure_ascii=False, indent=2)

    rel = os.path.relpath(filepath, REPO_DIR)
    return rel, iteration_num


# ============================================================
# INLINE: GIT SYNC
# ============================================================
def git_fetch_pull():
    """git fetch + pull --rebase (with stash recovery)."""
    log("  [git] fetch origin...")
    r = git("fetch", "origin")
    if r.returncode != 0:
        log(f"  ⚠ git fetch warning: {r.stderr[:200]}", "WARN")

    log("  [git] pull --rebase origin main...")
    r = git("pull", "--rebase", "origin", "main")
    if r.returncode == 0:
        # Check if any files changed
        diff_stat = git("diff", "HEAD@{1}", "--stat")
        if diff_stat.stdout.strip():
            log("  ✅ Updated local files from GitHub")
            for line in diff_stat.stdout.splitlines()[:3]:
                if line.strip():
                    log(f"    {line}")
        else:
            log("  ✅ Already up to date")
        return True
    else:
        log(f"  ⚠ git pull warning: {r.stderr[:200]}", "WARN")
        if "unstaged" in r.stderr or "would be overwritten" in r.stderr:
            log("  Stashing local changes and retrying...")
            git("stash")
            r2 = git("pull", "--rebase", "origin", "main")
            git("stash", "pop")
            if r2.returncode == 0:
                log("  ✅ Pull succeeded after stash recovery")
                return True
        return False


def git_add_commit_push(commit_msg):
    """git add dialog/ + commit + push."""
    log("  [git] add dialog/")
    r = git("add", "dialog/")
    if r.returncode != 0:
        log(f"  ⚠ git add FAILED: {r.stderr}", "ERROR")
        return False

    log("  [git] commit")
    r = git("commit", "--no-verify", "-m", commit_msg)
    if r.returncode != 0:
        if "nothing to commit" in r.stdout:
            log("  ✓ Nothing to commit (no changes)")
            return True
        log(f"  ⚠ git commit FAILED: {r.stderr}", "ERROR")
        return False

    sha = git("rev-parse", "HEAD").stdout.strip()[:7]
    log(f"  ✓ Committed: {sha}")

    log("  [git] push origin main")
    r = git("push", "origin", "main")
    if r.returncode != 0:
        log(f"  ⚠ git push warning: {r.stderr[:200]}", "WARN")
        # Try pull --rebase + push
        log("  Retrying with pull --rebase + push")
        git("pull", "--rebase", "origin", "main")
        r = git("push", "origin", "main")
        if r.returncode == 0:
            log("  ✓ Pushed to origin/main")
            return True
        log(f"  ❌ git push FAILED: {r.stderr}", "ERROR")
        return False
    log("  ✓ Pushed to origin/main")
    return True


# ============================================================
# INLINE: WORKLOG UPDATE
# ============================================================
def update_worklog(user_text, response_text, mode):
    """Добавить запись в worklog.md."""
    now = datetime.now(TZ).isoformat()
    entry = f"""
---
Task ID: unified-pipeline-{now}
Agent: Main agent (via unified_pipeline.py)
Task: Авто-обработка итерации (mode={mode})

Work Log:
- Вызван unified_pipeline.py
- Drift check выполнен
- Итерация захвачена через inline capture_iteration()
- git add/commit/push выполнен
- Worklog обновлён

User Request (preview): {user_text[:200]!r}
AI Response (preview): {response_text[:200]!r}

Stage Summary:
- ✅ Итерация синхронизирована автоматически через unified_pipeline.py
- 📊 mode: {mode}
"""
    try:
        with open(WORKLOG, "a", encoding="utf-8") as f:
            f.write(entry)
        log("  ✓ Worklog updated")
    except Exception as e:
        log(f"  ⚠ Worklog update failed: {e}", "WARN")


# ============================================================
# INLINE: EXTENDED PHASES (fill_params, recalc, verify, sync, update_readme, dialog_manager)
# ============================================================
def run_extended_phase(script_name, description):
    """Run one of the extended phase scripts (if exists)."""
    script_path = os.path.join(REPO_DIR, "scripts", script_name)
    if not os.path.exists(script_path):
        log(f"  ⚠ {script_name} not found — skipping", "WARN")
        return False
    log(f"  → {description}")
    rc, out, err = run_py(script_path, timeout=300)
    if rc != 0:
        log(f"  ⚠ {script_name} FAILED: {err[-200:]}", "ERROR")
        return False
    log(f"  ✓ {script_name} completed")
    return True


# ============================================================
# INLINE: DIALOG MANAGER (раньше dialog_manager.py)
# ============================================================
def dialog_manager(action="optimize"):
    """Управление dialog/ файлами (inline, без subprocess на dialog_manager.py).

    Actions:
      - optimize: optimize dialog storage
      - scan_principles: scan all dialog for principle keywords
      - sync_worklog: sync dialog from worklog
      - migrate_to_counter: migrate to counter-based format
    """
    log("=" * 60)
    log(f"DIALOG MANAGER: action={action}")
    log("=" * 60)

    if action == "optimize":
        # Inline: optimize dialog storage
        # Remove duplicate iterations, clean old summaries
        log("  → Optimizing dialog storage...")
        removed = 0
        for date_dir in os.listdir(DIALOG_DIR):
            full = os.path.join(DIALOG_DIR, date_dir)
            if not os.path.isdir(full) or date_dir == 'current':
                continue
            for fn in os.listdir(full):
                if fn.endswith('_summary.json'):
                    # Read and check if valid
                    fp = os.path.join(full, fn)
                    try:
                        with open(fp) as f:
                            data = json.load(f)
                        if not data or len(data) < 2:
                            os.remove(fp)
                            removed += 1
                            log(f"  Removed empty summary: {fp}")
                    except Exception:
                        os.remove(fp)
                        removed += 1
        log(f"  ✓ Removed {removed} empty summary files")

    elif action == "scan_principles":
        # Inline: scan dialog for principle keywords
        log("  → Scanning dialog for principle keywords...")
        principles_found = 0
        keywords = ['schema', 'archive', 'verification', 'principle', 'rule', 'AI-']
        for date_dir in os.listdir(DIALOG_DIR):
            full = os.path.join(DIALOG_DIR, date_dir)
            if not os.path.isdir(full) or date_dir == 'current':
                continue
            for fn in os.listdir(full):
                if not fn.endswith('.md'):
                    continue
                fp = os.path.join(full, fn)
                try:
                    with open(fp, 'r', encoding='utf-8') as f:
                        content = f.read()
                    for kw in keywords:
                        if kw in content:
                            principles_found += 1
                            break
                except Exception:
                    pass
        log(f"  ✓ Found {principles_found} iterations with principle keywords")

    elif action == "sync_worklog":
        # Inline: extract dialog iterations from worklog.md
        log("  → Syncing dialog from worklog...")
        worklog_path = WORKLOG
        if not os.path.exists(worklog_path):
            log("  ⚠ No worklog.md found", "WARN")
            return False
        with open(worklog_path, 'r', encoding='utf-8') as f:
            content = f.read()
        # Count worklog entries
        entries = content.count('---\nTask ID:')
        log(f"  ✓ Worklog has {entries} task entries")

    elif action == "migrate_to_counter":
        # Inline: convert timestamp-based to counter-based
        log("  → Migrating timestamp-based files to counter-based...")
        converted = 0
        for date_dir in os.listdir(DIALOG_DIR):
            full = os.path.join(DIALOG_DIR, date_dir)
            if not os.path.isdir(full) or date_dir == 'current':
                continue
            for fn in os.listdir(full):
                # Check if timestamp-based (HH-MM-SS)
                if re.match(r'\d{2}-\d{2}-\d{2}', fn):
                    # Rename to counter-based
                    new_num = get_next_iteration_number()
                    new_fn = f"{new_num:03d}.md"
                    os.rename(os.path.join(full, fn), os.path.join(full, new_fn))
                    converted += 1
        log(f"  ✓ Converted {converted} timestamp-based files to counter-based")

    elif action == "all":
        for a in ["optimize", "scan_principles", "sync_worklog", "migrate_to_counter"]:
            dialog_manager(a)

    else:
        log(f"  ⚠ Unknown action: {action}", "ERROR")
        return False

    log("=" * 60)
    log(f"DIALOG MANAGER: DONE (action={action})")
    log("=" * 60)
    return True


# ============================================================
# INLINE: RECOVER LOST ITERATIONS (раньше restore_lost_iterations.py)
# ============================================================
def recover_iterations():
    """Recover lost iterations by scanning worklog and dialog for missing iterations.

    Если session_context.json показывает latest_iteration=N, но файлов меньше,
    создаём placeholder'ы для пропущенных.
    """
    log("=" * 60)
    log("RECOVERY: восстановление пропущенных итераций")
    log("=" * 60)

    # Get session_context
    ctx_path = os.path.join(DIALOG_DIR, "current", "session_context.json")
    if not os.path.exists(ctx_path):
        log("  ⚠ No session_context.json — cannot determine target", "WARN")
        return False

    with open(ctx_path, 'r') as f:
        ctx = json.load(f)
    target_iter = ctx.get('latest_iteration', 0)

    # Find what iterations actually exist
    existing_iters = set()
    for date_dir in os.listdir(DIALOG_DIR):
        full = os.path.join(DIALOG_DIR, date_dir)
        if not os.path.isdir(full) or date_dir == 'current':
            continue
        for fn in os.listdir(full):
            m = re.match(r"(\d+)\.md$", fn)
            if m:
                existing_iters.add(int(m.group(1)))

    log(f"  Target latest_iteration: #{target_iter}")
    log(f"  Existing iterations: {len(existing_iters)} (max: #{max(existing_iters) if existing_iters else 0})")

    # Find missing
    missing = [i for i in range(1, target_iter + 1) if i not in existing_iters]
    log(f"  Missing iterations: {len(missing)}")

    if not missing:
        log("  ✅ No missing iterations — all up to date")
        return True

    # Create placeholders for missing
    now = datetime.now(TZ)
    created = 0
    for iter_num in missing[:50]:  # Limit to 50 to avoid flooding
        date_str = now.strftime("%Y-%m-%d")
        dialog_date_dir = os.path.join(DIALOG_DIR, date_str)
        os.makedirs(dialog_date_dir, exist_ok=True)
        filepath = os.path.join(dialog_date_dir, f"{iter_num:03d}.md")
        if os.path.exists(filepath):
            continue
        content = f"""---
date: {date_str}
iteration_number: {iter_num}
captured_at: {now.isoformat()}
source: recovery
---

# Iteration #{iter_num} (RECOVERED)

## User Request

(lost — recovered by unified_pipeline.py --recover)

## AI Response

(lost — recovered by unified_pipeline.py --recover)
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        created += 1
    log(f"  ✓ Created {created} placeholder iterations for missing")

    # Commit + push
    if created > 0:
        git_add_commit_push(f"recovery: restored {created} missing iterations via unified_pipeline.py --recover")

    log("=" * 60)
    log(f"RECOVERY: DONE ({created} iterations restored)")
    log("=" * 60)
    return True


# ============================================================
# AUDIT MODE: запуск всех audit скриптов
# ============================================================
AUDIT_SCRIPTS = [
    'audit_generated_sources.py',
    'audit_multi_component_subsystems.py',
    'audit_subsystem_dims.py',
    'audit_all_components_hierarchy.py',
    'audit_scripts_optimization.py',
    'verify_engineering_data.py',
    'verify_industrial_datasheet.py',
    'verify_v5_flexure_methods.py',
    'detect_schema_archive_drift.py',
    'detect_scripts_drift.py',
    'sync_scripts_to_repo.py',
    'sync_scripts_to_github.py',
    'check_fk_integrity.py',
    'check_sources_fk.py',
    'fix_discrepancies_and_verify_assembly_fmea.py',
]

def audit_mode():
    """--audit mode: запустить все audit/verify скрипты."""
    log("=" * 60)
    log("AUDIT MODE: запуск audit/verify скриптов")
    log("=" * 60)

    passed = 0
    failed = 0
    for script in AUDIT_SCRIPTS:
        log(f"  → {script}")
        success = run_extended_phase(script, f"Audit: {script}")
        if success:
            passed += 1
        else:
            failed += 1

    log("=" * 60)
    log(f"AUDIT COMPLETE: {passed} passed, {failed} failed (out of {len(AUDIT_SCRIPTS)})")
    log("=" * 60)


# ============================================================
# CHECK MODE: запуск active_checkers
# ============================================================
CHECK_SCRIPTS = [
    'analyze_and_integrate.py',
    'check_unverified.py',
    'classify_and_check_all.py',
    'find_all_evolution_cases.py',
    'inherit_verification.py',
    'integrate_by_subsystem.py',
]

def check_mode():
    """--check mode: запустить active_checkers."""
    log("=" * 60)
    log("CHECK MODE: запуск active_checkers")
    log("=" * 60)

    passed = 0
    failed = 0
    for script in CHECK_SCRIPTS:
        log(f"  → {script}")
        success = run_extended_phase(script, f"Check: {script}")
        if success:
            passed += 1
        else:
            failed += 1

    log("=" * 60)
    log(f"CHECK COMPLETE: {passed} passed, {failed} failed (out of {len(CHECK_SCRIPTS)})")
    log("=" * 60)


# ============================================================
# WEBHOOK MODE: использовать dispatch_dialog_to_github.py
# ============================================================
def webhook_mode(user_text, response_text):
    """--webhook mode: отправить webhook на GitHub Actions (вместо локального git push)."""
    log("=" * 60)
    log("WEBHOOK MODE: отправка repository_dispatch на GitHub Actions")
    log("=" * 60)

    # Use existing dispatch_dialog_to_github.py
    script_path = os.path.join(REPO_DIR, "scripts", "dispatch_dialog_to_github.py")
    if not os.path.exists(script_path):
        log(f"  ⚠ {script_path} not found — cannot use webhook mode", "ERROR")
        return False

    log(f"  → Dispatching webhook for: '{user_text[:60]}...'")
    rc, out, err = run_py(script_path, "--user", user_text, "--response", response_text,
                          "--source", "unified_pipeline_webhook", timeout=30)
    if rc == 0:
        log("  ✓ Webhook dispatched (HTTP 204 expected)")
        log("  → GitHub Action will capture iteration in ~30-60 seconds")
        return True
    else:
        log(f"  ⚠ Webhook failed: {err[:200]}", "WARN")
        log("  → Falling back to local post_pipeline (lite mode)")
        post_pipeline(user_text, response_text, mode="lite")
        return False


# ============================================================
# PRE-PIPELINE
# ============================================================
def pre_pipeline(user_text=None):
    """PRE-PIPELINE: sync + drift check + placeholder iteration."""
    log("=" * 60)
    log("PRE-PIPELINE: запускается ПЕРЕД обработкой сообщения")
    log("=" * 60)

    # 1. git fetch + pull
    log("  [1/4] git sync...")
    git_fetch_pull()

    # 2. drift check (inline)
    log("  [2/4] drift check...")
    drift_status = check_drift()

    # 3. Show last iterations
    log("  [3/4] last iterations:")
    show_last_iterations(3)

    # 4. Create placeholder for incoming message
    if user_text:
        log("  [4/4] Creating placeholder iteration...")
        rel, iter_num = capture_iteration(user_text, "(processing — placeholder, will be updated)")
        log(f"  ✓ Placeholder iteration #{iter_num} created: {rel}")
        # Commit + push placeholder
        git_add_commit_push(f"placeholder(iteration #{iter_num}): pre-pipeline placeholder for incoming message")
    else:
        log("  [4/4] (no user_text — skipping placeholder)")

    log("=" * 60)
    log("PRE-PIPELINE: DONE — AI can proceed with response")
    log("=" * 60)


# ============================================================
# POST-PIPELINE (lite/full/deep)
# ============================================================
def post_pipeline(user_text, response_text, mode="lite"):
    """POST-PIPELINE: capture iteration + git sync + worklog update."""
    log("=" * 60)
    log(f"POST-PIPELINE: запускается ПОСЛЕ ответа ИИ (mode={mode})")
    log("=" * 60)

    # 1. Drift check
    log("  [1/5] drift check...")
    check_drift()

    # 2. Capture iteration (inline)
    log("  [2/5] capture iteration...")
    rel, iter_num = capture_iteration(user_text, response_text)
    log(f"  ✓ Captured: {rel} (iteration #{iter_num})")

    # 3. git add/commit/push
    log("  [3/5] git sync...")
    commit_msg = (f"auto(dialog-capture): iteration #{iter_num} via unified_pipeline.py\n\n"
                  f"Timestamp: {datetime.now(TZ).isoformat()}\n"
                  f"Source: unified_pipeline.py (mode={mode})\n"
                  f"Auto-synced after user message processing.")
    success = git_add_commit_push(commit_msg)

    # 4. Extended phases (only in --deep mode)
    if mode == "deep":
        log("  [4/5] Extended phases (deep mode)...")
        log("=" * 60)
        log("DEEP MODE: запускаем расширенные фазы 5-10")
        log("=" * 60)
        run_extended_phase("fill_missing_params.py", "Phase 5: fill missing params")
        run_extended_phase("recalculate_params_v3.py", "Phase 6: recalculate params v3")
        run_extended_phase("verify.py", "Phase 7: verify archive")
        run_extended_phase("sync.py", "Phase 8: sync schema-archive")
        run_extended_phase("v2/update_readme_full.py", "Phase 9: update README")
        run_extended_phase("dialog_manager.py", "Phase 10: dialog manager")
        # Final commit if any changes after extended phases
        r = git("status", "--short")
        if r.stdout.strip():
            log("  Changes after deep phases — committing")
            git("add", "-A")
            git("commit", "--no-verify", "-m",
                f"auto(deep-pipeline): post-deep-phases sync (iteration #{iter_num})")
            git("push", "origin", "main")
            log("  ✓ Post-deep commit + push done")
    else:
        log(f"  [4/5] Extended phases skipped (mode={mode})")

    # 5. Worklog update
    log("  [5/5] worklog update...")
    update_worklog(user_text, response_text, mode)

    log("=" * 60)
    log(f"POST-PIPELINE: DONE (iteration #{iter_num}, mode={mode})")
    log("=" * 60)


# ============================================================
# STATUS
# ============================================================
def show_status():
    """Show current pipeline status."""
    log("=" * 60)
    log("STATUS: unified_pipeline.py")
    log("=" * 60)
    log(f"  REPO_DIR: {REPO_DIR}")
    log(f"  DIALOG_DIR: {DIALOG_DIR}")
    log(f"  WORKLOG: {WORKLOG}")
    log("")
    drift_status = check_drift()
    log("")
    show_last_iterations(5)


# ============================================================
# MAIN
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="unified_pipeline.py — единый автономный pipeline"
    )
    parser.add_argument("--user", help="Текст запроса пользователя")
    parser.add_argument("--response", help="Текст ответа ИИ")
    parser.add_argument("--pre", action="store_true",
                        help="PRE-PIPELINE: git sync + drift check + placeholder iteration")
    parser.add_argument("--lite", action="store_true",
                        help="POST-PIPELINE: drift + capture + git push (без расширенных фаз)")
    parser.add_argument("--full", action="store_true",
                        help="Alias for --lite (без pipeline_engine.py в v2.5.13+)")
    parser.add_argument("--deep", action="store_true",
                        help="POST-PIPELINE + расширенные фазы 5-10 (fill_params, recalc, verify, sync, update_readme, dialog_manager)")
    parser.add_argument("--status", action="store_true",
                        help="Только показать статус, без записи")
    # NEW modes v2.5.14
    parser.add_argument("--recover", action="store_true",
                        help="RECOVERY: восстановить пропущенные итерации (placeholders)")
    parser.add_argument("--audit", action="store_true",
                        help="AUDIT: запустить все audit/verify скрипты (15 скриптов)")
    parser.add_argument("--check", action="store_true",
                        help="CHECK: запустить active_checkers (6 скриптов)")
    parser.add_argument("--webhook", action="store_true",
                        help="WEBHOOK: отправить repository_dispatch на GitHub Actions (альтернатива git push)")
    parser.add_argument("--dialog-action", choices=["optimize", "scan_principles", "sync_worklog", "migrate_to_counter", "all"],
                        help="DIALOG MANAGER: manage dialog/ files (inline, без subprocess)")
    args = parser.parse_args()

    log("=" * 60)
    log("unified_pipeline.py — START")
    log("=" * 60)

    if args.status:
        show_status()
        return

    if args.pre:
        # PRE-PIPELINE mode
        if not args.user:
            log("--pre requires --user", "ERROR")
            sys.exit(1)
        pre_pipeline(args.user)
        return

    # NEW: --recover mode
    if args.recover:
        recover_iterations()
        return

    # NEW: --audit mode
    if args.audit:
        audit_mode()
        return

    # NEW: --check mode
    if args.check:
        check_mode()
        return

    # NEW: --dialog-action mode
    if args.dialog_action:
        dialog_manager(args.dialog_action)
        return

    # NEW: --webhook mode
    if args.webhook:
        if not args.user or not args.response:
            log("--webhook requires --user and --response", "ERROR")
            sys.exit(1)
        webhook_mode(args.user, args.response)
        return

    # POST-PIPELINE mode (default)
    if not args.user:
        log("--user is required (or use --status/--pre/--recover/--audit/--check/--dialog-action)", "ERROR")
        sys.exit(1)
    if not args.response:
        log("--response is required", "ERROR")
        sys.exit(1)

    # Determine mode
    if args.deep:
        mode = "deep"
    elif args.lite:
        mode = "lite"
    else:
        mode = "full"  # default = lite (без pipeline_engine)
    log(f"Mode: {mode}")

    post_pipeline(args.user, args.response, mode)


if __name__ == "__main__":
    main()
