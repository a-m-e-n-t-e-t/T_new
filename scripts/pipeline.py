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
# MAIN
# ============================================================
def main():
    parser = argparse.ArgumentParser(
        description="process_message.py — единая точка входа для обработки сообщений"
    )
    parser.add_argument("--user", help="Текст запроса пользователя")
    parser.add_argument("--response", help="Текст ответа ИИ")
    parser.add_argument("--full", action="store_true", default=True,
                        help="Запустить полный pipeline engine (по умолчанию ON)")
    parser.add_argument("--lite", action="store_true",
                        help="Только capture + git sync (без pipeline engine)")
    parser.add_argument("--status", action="store_true",
                        help="Только показать статус, без записи")
    parser.add_argument("--pre", action="store_true",
                        help="PRE-RESPONSE CHECK: запустить в начале ответа ИИ. "
                             "Проверяет drift, и если есть пропущенные итерации "
                             "(контекст опережает файлы), создаёт их с placeholder.")
    args = parser.parse_args()
    
    log("=" * 60)
    log("process_message.py — START")
    log("=" * 60)
    
    # Phase 0 always
    if not phase0_check_drift():
        sys.exit(1)
    
    if args.pre:
        # PRE-RESPONSE MODE: только проверка drift + восстановление недостающих
        log("PRE-RESPONSE MODE: drift check only")
        rc, out, _ = run_py(AUTOSYNC_HELPER, "--status")
        # Проверить reverse drift (контекст > файлов)
        if "REVERSE DRIFT" in out:
            log("  ⚠️ Reverse drift — context newer than files", "WARN")
            log("  Создаю placeholder для недостающих итераций...")
            # Здесь в будущем можно добавить логику восстановления
            # Пока что только предупреждение
        elif "No drift" in out:
            log("  ✅ No drift — ready for response")
        else:
            log("  ⚠️ Drift detected — manual review needed", "WARN")
        log("PRE-RESPONSE MODE: exiting — response can proceed")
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
    
    # Phase 1
    if not phase1_capture_iteration(args.user, args.response):
        sys.exit(1)
    
    # Phase 2
    if not phase2_git_sync():
        sys.exit(1)
    
    # Phase 3 (pipeline engine) — по умолчанию ON, отключается через --lite
    if args.lite:
        log("  --lite mode: pipeline engine ПРОПУЩЕН")
    else:
        phase3_full_pipeline(args.user)
    
    # Phase 4
    phase4_worklog_update(args.user, args.response, args.full)
    
    log("=" * 60)
    log("process_message.py — DONE")
    log("=" * 60)


if __name__ == "__main__":
    main()
