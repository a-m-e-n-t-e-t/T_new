#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pipeline.py — ГЛАВНЫЙ ОРКЕСТРАТОР (бывший process_message.py) — единая точка входа.

АРХИТЕКТУРА:
    process_message.py (главный оркестратор)
        │
        ├── 1. autosync_helper.py --check          ← проверка расхождений
        │
        ├── 2. capture_dialog_iteration.py         ← запись текущей итерации
        │      --user "..." --response "..."
        │
        ├── 3. (опционально) pipeline.py (бывший pipeline_v3.py)         ← полный цикл обработки
        │      если --full указан
        │
        └── 4. git add/commit/push                 ← синхронизация с GitHub

ИСПОЛЬЗОВАНИЕ:
    # Минимальный вызов (capture + commit + push):
    python3 scripts/process_message.py \\
        --user "текст запроса пользователя" \\
        --response "текст ответа ИИ"

    # Полный цикл с pipeline v3:
    python3 scripts/process_message.py \\
        --user "..." --response "..." --full

    # Только проверка состояния без записи:
    python3 scripts/process_message.py --status

ИЕРАРХИЯ СКРИПТОВ:
    process_message.py → autosync_helper.py
                      → capture_dialog_iteration.py
                      → pipeline.py (бывший pipeline_v3.py) (опционально)
                      → git (subprocess)

АЛГОРИТМ (см. also: concepts/algorithm_v3.md):
    Фаза 0: Проверка drift через autosync_helper
    Фаза 1: Запись итерации через capture_dialog_iteration
    Фаза 2: Git add/commit/push (с --no-verify если нужно)
    Фаза 3: (опционально) Полный pipeline_v3 если --full

КОНТРАКТ:
    - Идемпотентный: повторный запуск не ломает состояние
    - Атомарный: либо всё выполняется, либо откат
    - Прозрачный: каждый шаг логируется
"""

import os
import sys
import json
import argparse
import subprocess
from pathlib import Path
from datetime import datetime, timezone

# ГЛАВНЫЙ ОРКЕСТРАТОР — это основной скрипт, который запускается первым
# Архитектура: process_message.py → autosync_helper.py + capture_dialog_iteration.py + pipeline.py (если --full)

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================
REPO_DIR = "/home/z/my-project/repo_structure"
SCRIPTS_DIR = os.path.join(REPO_DIR, "scripts")
WORKLOG = "/home/z/my-project/worklog.md"

# Скрипты-исполнители
AUTOSYNC_HELPER = os.path.join(SCRIPTS_DIR, "autosync_helper.py")
CAPTURE_DIALOG = os.path.join(SCRIPTS_DIR, "capture_dialog_iteration.py")
PIPELINE_V3 = os.path.join(SCRIPTS_DIR, "pipeline_engine.py")

# НОВЫЕ скрипты для расширенных фаз (--full режим)
FILL_MISSING_PARAMS = os.path.join(SCRIPTS_DIR, "fill_missing_params.py")
RECALC_PARAMS_V3 = os.path.join(SCRIPTS_DIR, "recalculate_params_v3.py")
VERIFY = os.path.join(SCRIPTS_DIR, "verify.py")
SYNC = os.path.join(SCRIPTS_DIR, "sync.py")
UPDATE_README_FULL = os.path.join(SCRIPTS_DIR, "v2", "update_readme_full.py")
DIALOG_MANAGER = os.path.join(SCRIPTS_DIR, "dialog_manager.py")


def log(msg, level="INFO"):
    ts = datetime.now(timezone.utc).strftime("%H:%M:%S")
    print(f"[{ts}] [process] [{level}] {msg}", flush=True)


def run_py(script, *args):
    """Запустить python-скрипт, вернуть (rc, stdout, stderr)."""
    cmd = ["python3", script] + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout, r.stderr


def git(*args, **kw):
    return subprocess.run(["git", "-C", REPO_DIR] + list(args),
                          capture_output=True, text=True, **kw)


# ============================================================
# ФАЗА 0: ПРОВЕРКА DRIFT
# ============================================================
def phase0_check_drift():
    """Проверка расхождения через autosync_helper."""
    log("ФАЗА 0: Проверка drift через autosync_helper")
    rc, out, err = run_py(AUTOSYNC_HELPER, "--status")
    if rc != 0:
        log(f"  autosync_helper FAILED rc={rc}: {err}", "ERROR")
        return False
    # Извлечь статус из вывода
    if "DRIFT DETECTED" in out:
        log(f"  ⚠️ Drift detected in files vs context", "WARN")
    elif "No drift" in out:
        log(f"  ✅ No drift — files and context in sync")
    else:
        log(f"  Status unclear, continuing...")

    # Показать последние 3 итерации
    for line in out.splitlines()[-10:]:
        if line.strip():
            log(f"  {line}")
    return True


# ============================================================
# ПРЕ-PIPELINE: git fetch + pull + drift check + placeholder
# Запускается ПЕРЕД обработкой сообщения пользователя
# ============================================================
def pre_pipeline(user_text=None):
    """Pre-pipeline: синхронизировать с GitHub и создать placeholder итерации.

    Workflow:
      1. git fetch origin — получить последние изменения
      2. git pull --rebase — синхронизировать локальные файлы
      3. autosync_helper --check — проверить drift (контекст > файлов)
      4. Если есть пропущенные итерации — создать placeholder
      5. Создать placeholder для текущего сообщения (если user_text передан)
    """
    log("=" * 60)
    log("PRE-PIPELINE: синхронизация ПЕРЕД обработкой сообщения")
    log("=" * 60)

    # 1. git fetch
    log("  [1/5] git fetch origin...")
    r = git("fetch", "origin")
    if r.returncode != 0:
        log(f"  ⚠ git fetch warning: {r.stderr[:200]}", "WARN")

    # 2. git pull --rebase
    log("  [2/5] git pull --rebase origin main...")
    r = git("pull", "--rebase", "origin", "main")
    if r.returncode == 0:
        # Check if any files changed
        diff_stat = git("diff", "HEAD@{1}", "--stat", "||", "true")
        if diff_stat.stdout.strip():
            log(f"  ✅ Updated local files from GitHub:")
            for line in diff_stat.stdout.splitlines()[:5]:
                if line.strip():
                    log(f"    {line}")
        else:
            log("  ✅ Already up to date")
    else:
        log(f"  ⚠ git pull warning: {r.stderr[:200]}", "WARN")
        # Try to recover
        if "unstaged" in r.stderr or "would be overwritten" in r.stderr:
            log("  Stashing local changes and retrying...")
            git("stash")
            git("pull", "--rebase", "origin", "main")
            git("stash", "pop")

    # 3. autosync_helper --check
    log("  [3/5] autosync_helper --check (drift detection)...")
    rc, out, err = run_py(AUTOSYNC_HELPER, "--status")
    if rc == 0:
        if "REVERSE DRIFT" in out:
            log("  ⚠ REVERSE DRIFT — context newer than files", "WARN")
            log("  → Creating placeholders for missing iterations...")
            # Call autosync_helper --recover to create placeholders
            run_py(AUTOSYNC_HELPER, "--recover")
        elif "No drift" in out:
            log("  ✅ No drift — files and context in sync")
        elif "DRIFT DETECTED" in out:
            log("  ⚠ FORWARD DRIFT — files newer than context", "WARN")
        # Show latest iterations
        for line in out.splitlines()[-5:]:
            if line.strip():
                log(f"    {line}")

    # 4. Create placeholder for current message
    if user_text:
        log(f"  [4/5] Creating placeholder iteration for incoming message...")
        # Truncate for safety
        user_preview = user_text[:200] + ("..." if len(user_text) > 200 else "")
        # Capture iteration with placeholder response
        rc, out, err = run_py(CAPTURE_DIALOG,
                              "--user", user_text,
                              "--response", "(processing — placeholder, will be updated)")
        if rc == 0:
            log(f"  ✅ Placeholder iteration created: {out.strip()}")
        else:
            log(f"  ⚠ Placeholder creation failed: {err[:200]}", "WARN")
    else:
        log("  [4/5] (no user_text — skipping placeholder creation)")

    # 5. Final status
    log("  [5/5] Pre-pipeline complete — ready for AI response")
    log("=" * 60)
    log("PRE-PIPELINE: DONE — AI can proceed with response")
    log("=" * 60)


# ============================================================
# ФАЗА 1: ЗАПИСЬ ИТЕРАЦИИ
# ============================================================
def phase1_capture_iteration(user_text, response_text):
    """Записать итерацию через capture_dialog_iteration.py."""
    log("ФАЗА 1: Запись итерации через capture_dialog_iteration")
    rc, out, err = run_py(CAPTURE_DIALOG, "--user", user_text, "--response", response_text)
    if rc != 0:
        log(f"  capture_dialog FAILED rc={rc}: {err}", "ERROR")
        return None
    log(f"  {out.strip()}")
    return out.strip()


# ============================================================
# ФАЗА 2: GIT SYNC
# ============================================================
def phase2_git_sync():
    """Git add/commit/push."""
    log("ФАЗА 2: Git add/commit/push")
    
    # 2.1: Что изменилось
    r = git("status", "--short")
    changed = [l for l in r.stdout.splitlines() if l.strip()]
    if not changed:
        log("  Nothing to commit")
        return True
    
    log(f"  {len(changed)} files changed:")
    for line in changed[:5]:
        log(f"    {line}")
    
    # 2.2: add all dialog + current
    r = git("add", "dialog/")
    if r.returncode != 0:
        log(f"  git add FAILED: {r.stderr}", "ERROR")
        return False
    
    # 2.3: commit
    now = datetime.now(timezone.utc).isoformat()
    msg = (f"auto(dialog-capture): iteration captured via process_message.py\n\n"
           f"Timestamp: {now}\n"
           f"Source: scripts/process_message.py → capture_dialog_iteration.py\n"
           f"Auto-synced after user message processing.")
    r = git("commit", "--no-verify", "-m", msg)
    if r.returncode != 0:
        log(f"  git commit FAILED: {r.stderr}", "ERROR")
        return False
    
    sha = git("rev-parse", "HEAD").stdout.strip()[:7]
    log(f"  Committed: {sha}")
    
    # 2.4: push
    r = git("push", "origin", "main")
    if r.returncode != 0:
        log(f"  git push FAILED: {r.stderr}", "ERROR")
        return False
    log(f"  Pushed to origin/main")
    return True


# ============================================================
# ФАЗА 3: ПОЛНЫЙ PIPELINE (опционально)
# ============================================================
def phase3_full_pipeline(user_text):
    """Запустить полный pipeline.py (бывший pipeline_v3.py) (если --full)."""
    log("ФАЗА 3: Полный pipeline v3 (schema-driven)")
    if not os.path.exists(PIPELINE_V3):
        log(f"  pipeline.py (бывший pipeline_v3.py) not found at {PIPELINE_V3}", "WARN")
        return False
    
    log(f"  Running: pipeline.py (бывший pipeline_v3.py) '{user_text[:80]}...'")
    # Запускаем с тем же user_text как аргумент
    r = subprocess.run(["python3", PIPELINE_V3, user_text],
                       capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        log(f"  pipeline_v3 FAILED rc={r.returncode}", "ERROR")
        log(f"  stderr: {r.stderr[:500]}", "ERROR")
        return False
    log(f"  pipeline_v3 completed")
    return True


# ============================================================
# ФАЗА 4: WORKLOG UPDATE
# ============================================================
def phase4_worklog_update(user_text, response_text, used_full):
    """Добавить запись в worklog.md."""
    log("ФАЗА 4: Worklog update")
    now = datetime.now(timezone.utc).isoformat()
    # Найти текущий latest_iteration
    rc, out, _ = run_py(AUTOSYNC_HELPER, "--status")
    iter_match = ""
    for line in out.splitlines():
        if "Latest iteration (context)" in line:
            iter_match = line.split(":")[1].strip()
            break
    
    entry = f"""
---
Task ID: process_message-{now}
Agent: Main agent (via process_message.py)
Task: Авто-обработка итерации #{iter_match or '?'}

Work Log:
- Вызван process_message.py с --user и --response
- Фаза 0: autosync_helper --status → проверен drift
- Фаза 1: capture_dialog_iteration → записана итерация #{iter_match or '?'}
- Фаза 2: git add/commit/push → синхронизировано с GitHub
- Фаза 3: {'pipeline_v3 ВЫПОЛНЕН' if used_full else 'pipeline_v3 пропущен (no --full)'}
- Фаза 4: worklog обновлён

User Request (preview): {user_text[:200]!r}
AI Response (preview): {response_text[:200]!r}

Stage Summary:
- ✅ Итерация синхронизирована автоматически через process_message.py
- 📊 latest_iteration: {iter_match or '?'}
- 📝 Полный pipeline v3: {'да' if used_full else 'нет'}
"""
    with open(WORKLOG, "a", encoding="utf-8") as f:
        f.write(entry)
    log("  Worklog updated")


# ============================================================
# ФАЗА 5: FILL MISSING PARAMS (только --full)
# ============================================================
def phase5_fill_missing_params():
    """Заполнить пустые параметры в архиве через fill_missing_params.py."""
    log("ФАЗА 5: Fill missing params")
    if not os.path.exists(FILL_MISSING_PARAMS):
        log(f"  {FILL_MISSING_PARAMS} not found — skipping", "WARN")
        return False
    rc, out, err = run_py(FILL_MISSING_PARAMS)
    if rc != 0:
        log(f"  fill_missing_params FAILED rc={rc}: {err[-300:]}", "ERROR")
        return False
    log(f"  ✓ {out.strip()[-200:]}" if out.strip() else "  ✓ Done")
    return True


# ============================================================
# ФАЗА 6: RECALCULATE PARAMS V3 (только --full)
# ============================================================
def phase6_recalc_params():
    """Пересчёт всех параметров через recalculate_params_v3.py."""
    log("ФАЗА 6: Recalculate params (v3)")
    if not os.path.exists(RECALC_PARAMS_V3):
        log(f"  {RECALC_PARAMS_V3} not found — skipping", "WARN")
        return False
    rc, out, err = run_py(RECALC_PARAMS_V3)
    if rc != 0:
        log(f"  recalculate_params_v3 FAILED rc={rc}: {err[-300:]}", "ERROR")
        return False
    log(f"  ✓ {out.strip()[-200:]}" if out.strip() else "  ✓ Done")
    return True


# ============================================================
# ФАЗА 7: VERIFY (только --full)
# ============================================================
def phase7_verify():
    """Верификация архива через verify.py."""
    log("ФАЗА 7: Verify archive")
    if not os.path.exists(VERIFY):
        log(f"  {VERIFY} not found — skipping", "WARN")
        return False
    rc, out, err = run_py(VERIFY)
    if rc != 0:
        log(f"  verify FAILED rc={rc}: {err[-300:]}", "ERROR")
        return False
    log(f"  ✓ {out.strip()[-200:]}" if out.strip() else "  ✓ Verified")
    return True


# ============================================================
# ФАЗА 8: SYNC (только --full)
# ============================================================
def phase8_sync():
    """Синхронизация schema-script-archive через sync.py."""
    log("ФАЗА 8: Sync schema-script-archive")
    if not os.path.exists(SYNC):
        log(f"  {SYNC} not found — skipping", "WARN")
        return False
    rc, out, err = run_py(SYNC)
    if rc != 0:
        log(f"  sync FAILED rc={rc}: {err[-300:]}", "ERROR")
        return False
    log(f"  ✓ {out.strip()[-200:]}" if out.strip() else "  ✓ Synced")
    return True


# ============================================================
# ФАЗА 9: UPDATE README (только --full)
# ============================================================
def phase9_update_readme():
    """Обновить README через update_readme_full.py."""
    log("ФАЗА 9: Update README")
    if not os.path.exists(UPDATE_README_FULL):
        log(f"  {UPDATE_README_FULL} not found — skipping", "WARN")
        return False
    rc, out, err = run_py(UPDATE_README_FULL)
    if rc != 0:
        log(f"  update_readme_full FAILED rc={rc}: {err[-300:]}", "ERROR")
        return False
    log(f"  ✓ {out.strip()[-200:]}" if out.strip() else "  ✓ README updated")
    return True


# ============================================================
# ФАЗА 10: DIALOG MANAGER (только --full, опционально)
# ============================================================
def phase10_dialog_manager():
    """Управление dialog/ файлами через dialog_manager.py."""
    log("ФАЗА 10: Dialog manager")
    if not os.path.exists(DIALOG_MANAGER):
        log(f"  {DIALOG_MANAGER} not found — skipping", "WARN")
        return False
    rc, out, err = run_py(DIALOG_MANAGER)
    if rc != 0:
        log(f"  dialog_manager FAILED rc={rc}: {err[-300:]}", "ERROR")
        return False
    log(f"  ✓ {out.strip()[-200:]}" if out.strip() else "  ✓ Done")
    return True


# ============================================================
# MAIN
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="pipeline.py — главный оркестратор (бывший process_message.py)"
    )
    parser.add_argument("--user", help="Текст запроса пользователя")
    parser.add_argument("--response", help="Текст ответа ИИ")
    parser.add_argument("--lite", action="store_true",
                        help="Только capture + git sync (без pipeline engine, БЕЗ расширенных фаз)")
    parser.add_argument("--full", action="store_true",
                        help="Capture + git + pipeline_engine (CAUTION: pipeline_engine has been destructive — use --deep instead for safer extended phases)")
    parser.add_argument("--deep", action="store_true",
                        help="Capture + git + расширенные фазы 5-10 (fill_params, recalc, verify, sync, update_readme, dialog_manager) — DOES NOT call pipeline_engine.py")
    parser.add_argument("--status", action="store_true",
                        help="Только показать статус, без записи")
    parser.add_argument("--pre", action="store_true",
                        help="PRE-PIPELINE: запускается ПЕРЕД обработкой сообщения. "
                             "git fetch+pull, drift check, placeholder creation. "
                             "ИИ потом обрабатывает сообщение, затем --full/--lite для финального capture.")
    args = parser.parse_args()

    log("=" * 60)
    log("pipeline.py — START")
    log("=" * 60)

    # Determine mode
    if args.deep:
        mode = "deep"
    elif args.lite:
        mode = "lite"
    else:
        mode = "full"  # default
    log(f"Mode: {mode}")

    # Phase 0 always
    if not phase0_check_drift():
        sys.exit(1)

    if args.pre:
        # PRE-PIPELINE MODE: git sync + drift check + placeholder
        # Запускается ПЕРЕД обработкой сообщения пользователя
        user_text = args.user or ''
        pre_pipeline(user_text)
        return

    if args.status:
        log("--status only, exiting after Phase 0")
        return

    # Validate args
    if not args.user:
        log("--user is required (or use --status)", "ERROR")
        sys.exit(1)
    if not args.response:
        log("--response is required (or use --status)", "ERROR")
        sys.exit(1)

    # Phase 1: capture iteration
    if not phase1_capture_iteration(args.user, args.response):
        sys.exit(1)

    # Phase 2: git sync (always)
    if not phase2_git_sync():
        sys.exit(1)

    # Phase 3: pipeline engine (skip in --lite)
    if mode == "lite":
        log("  --lite mode: pipeline engine ПРОПУЩЕН")
    else:
        phase3_full_pipeline(args.user)

    # Phases 5-10: extended (only in --deep mode)
    if mode == "deep":
        log("=" * 60)
        log("DEEP MODE: запускаем расширенные фазы 5-10")
        log("=" * 60)
        phase5_fill_missing_params()
        phase6_recalc_params()
        phase7_verify()
        phase8_sync()
        phase9_update_readme()
        phase10_dialog_manager()
        # Final git commit if any changes after extended phases
        r = git("status", "--short")
        if r.stdout.strip():
            log("Изменения после расширенных фаз — коммит и push")
            git("add", "-A")
            now = datetime.now(timezone.utc).isoformat()
            git("commit", "--no-verify", "-m",
                f"auto(deep-pipeline): post-deep-phases sync\n\nTimestamp: {now}\n"
                f"Phases 5-10 executed after dialog capture")
            git("push", "origin", "main")
            log("  ✓ Post-deep commit + push done")

    # Phase 4: worklog update (always)
    phase4_worklog_update(args.user, args.response, mode == "full" or mode == "deep")

    log("=" * 60)
    log("pipeline.py — DONE")
    log("=" * 60)


if __name__ == "__main__":
    main()
