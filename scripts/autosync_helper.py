#!/usr/bin/env python3
"""
autosync_helper.py — Проверка расхождения между latest_iteration и реальным состоянием.

Использование:
  python3 scripts/autosync_helper.py --check        # проверить расхождение
  python3 scripts/autosync_helper.py --status       # показать текущее состояние
  python3 scripts/autosync_helper.py --history N   # последние N итераций

Используется в НАЧАЛЕ каждого ответа ИИ для проверки,
не пропущены ли итерации.
"""

import os
import re
import json
import sys
import argparse
from pathlib import Path
from datetime import datetime, timezone

REPO = "/home/z/my-project/repo_structure"
DIALOG_DIR = os.path.join(REPO, "dialog")
CURRENT_JSON = os.path.join(DIALOG_DIR, "current", "session_context.json")


def get_max_iter():
    """Найти максимальный номер итерации в dialog/."""
    max_n = 0
    for root, _, files in os.walk(DIALOG_DIR):
        for fn in files:
            m = re.match(r"(\d+)\.md$", fn)
            if m:
                n = int(m.group(1))
                if n > max_n:
                    max_n = n
    return max_n


def get_session_context():
    """Прочитать session_context.json."""
    if not os.path.exists(CURRENT_JSON):
        return None
    with open(CURRENT_JSON, "r", encoding="utf-8") as f:
        return json.load(f)


def list_last_iterations(n=5):
    """Получить последние N итераций."""
    all_iters = []
    for root, _, files in os.walk(DIALOG_DIR):
        for fn in files:
            m = re.match(r"(\d+)\.md$", fn)
            if m:
                num = int(m.group(1))
                all_iters.append((num, os.path.join(root, fn)))
    all_iters.sort(key=lambda x: x[0])
    return all_iters[-n:]


def show_iteration_summary(path, num):
    """Показать краткое содержимое итерации."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    # Front-matter
    fm_match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
    fm = {}
    if fm_match:
        for line in fm_match.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip()
    # User text preview
    m = re.search(r'## User Request\n+(.*?)(\n+## AI Response|\Z)', content, re.DOTALL)
    user_text = m.group(1).strip()[:80] if m else ""
    return {
        "num": num,
        "path": path,
        "date": fm.get("date", "?"),
        "time": fm.get("time", "?"),
        "source": fm.get("source", "?"),
        "user_preview": user_text,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Check for drift")
    parser.add_argument("--status", action="store_true", help="Show current status")
    parser.add_argument("--history", type=int, default=5, help="Last N iterations")
    args = parser.parse_args()
    
    if args.status or (not args.check and not args.history):
        ctx = get_session_context()
        max_iter = get_max_iter()
        print(f"=== Dialog autosync status ===")
        print(f"Latest iteration (files):     #{max_iter}")
        if ctx:
            print(f"Latest iteration (context):   #{ctx.get('latest_iteration', '?')}")
            print(f"Latest file (context):        {ctx.get('latest_file', '?')}")
            print(f"Last updated:                 {ctx.get('last_updated', '?')}")
            print(f"Format:                       {ctx.get('format', '?')}")
            print(f"Autosync status:               {ctx.get('autosync_status', 'NOT SET')}")
        drift = max_iter - (ctx.get("latest_iteration", 0) if ctx else 0)
        if drift > 0:
            print(f"\n⚠️  DRIFT DETECTED: {drift} iterations not in session_context.json")
        elif drift < 0:
            print(f"\n⚠️  REVERSE DRIFT: session_context newer than files by {-drift}")
        else:
            print(f"\n✅ No drift — session_context and files are in sync")
    
    if args.check or args.status or (not args.history):
        # Show last iterations
        last = list_last_iterations(args.history)
        print(f"\n=== Last {len(last)} iterations ===")
        for num, path in last:
            info = show_iteration_summary(path, num)
            print(f"  #{num:03d}  {info['date']} {info['time']}  source={info['source'][:30]}")
            print(f"        user: {info['user_preview'][:80]!r}")


if __name__ == "__main__":
    main()
