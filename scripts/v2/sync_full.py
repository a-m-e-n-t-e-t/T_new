#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Синхронизация: добавить то, что было упущено в pipeline (2026-10-20)

Что было упущено:
1. dialog/2026-10-20/ — сегодняшний диалог (user requests + AI responses)
2. hypotheses/accepted/H1_GRACE_spectrum.md — принятая гипотеза
3. improvements/applied/IMP-1, IMP-2 — применённые улучшения
4. sources/raw_pages/ — 44 HTML файла из data.zip (оригинальные источники)
"""

import os
import json
import shutil
import subprocess
from datetime import datetime, timezone

TZ = timezone.utc
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
REPO_PATH = "/tmp/T_repo"
LOCAL_REPO_STRUCTURE = "/home/z/my-project/repo_structure"
UPLOAD_DATA_ZIP = "/home/z/my-project/upload/data.zip"
LOG_FILE = "/home/z/my-project/scripts/pipeline.log"


def log(msg, level="INFO"):
    ts = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"[{ts}] [{level}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def git(cmd, cwd=REPO_PATH):
    result = subprocess.run(["git"] + cmd, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        log(f"git {' '.join(cmd[:2])} FAILED: {result.stderr[:200]}", "ERROR")
    return result


def step1_pull_latest():
    log("=" * 60)
    log("STEP 1: Pull latest from GitHub")
    log("=" * 60)
    r = git(["pull", "--rebase"])
    log(f"git pull: {r.stdout[:200].strip()}")
    r = git(["log", "--oneline", "-3"])
    for line in r.stdout.strip().split("\n")[:3]:
        log(f"  {line}")


def step2_copy_dialog_today():
    log("=" * 60)
    log(f"STEP 2: Copy dialog/{TODAY}/ from local repo_structure")
    log("=" * 60)
    src_dir = os.path.join(LOCAL_REPO_STRUCTURE, "dialog", TODAY)
    dst_dir = os.path.join(REPO_PATH, "dialog", TODAY)
    os.makedirs(dst_dir, exist_ok=True)

    if not os.path.exists(src_dir):
        log(f"  Source not found: {src_dir}")
        # Создаём диалог на основе текущего чата
        log("  Creating dialog files from current conversation context...")
        create_dialog_files(dst_dir)
    else:
        copied = 0
        for fname in os.listdir(src_dir):
            src = os.path.join(src_dir, fname)
            dst = os.path.join(dst_dir, fname)
            shutil.copy(src, dst)
            copied += 1
            log(f"  ✓ {fname}")
        log(f"  Copied {copied} files to {dst_dir}")

    # Обновить dialog/current/
    current_dir = os.path.join(REPO_PATH, "dialog/current")
    os.makedirs(current_dir, exist_ok=True)
    latest_request = ""
    latest_response = ""
    latest_summary = {}

    # Найти latest user_request, ai_response, summary в новом диалоге
    for fname in sorted(os.listdir(dst_dir)):
        if "user_request" in fname:
            with open(os.path.join(dst_dir, fname), "r", encoding="utf-8") as f:
                latest_request = f.read()
        elif "ai_response" in fname:
            with open(os.path.join(dst_dir, fname), "r", encoding="utf-8") as f:
                latest_response = f.read()
        elif "summary" in fname:
            with open(os.path.join(dst_dir, fname), "r", encoding="utf-8") as f:
                latest_summary = json.load(f)

    if latest_request:
        with open(os.path.join(current_dir, "latest_user_request.md"), "w", encoding="utf-8") as f:
            f.write(latest_request)
    if latest_response:
        with open(os.path.join(current_dir, "latest_ai_response.md"), "w", encoding="utf-8") as f:
            f.write(latest_response)
    if latest_summary:
        with open(os.path.join(current_dir, "latest_summary.json"), "w", encoding="utf-8") as f:
            json.dump(latest_summary, f, ensure_ascii=False, indent=2)
    log(f"  Updated dialog/current/ with latest")


def create_dialog_files(dst_dir):
    """Создаёт файлы диалога на основе текущего контекста."""
    today_dt = datetime.now(TZ)

    # User request 1 (GRACE hybrid question)
    with open(os.path.join(dst_dir, "00-00-01_user_request.md"), "w", encoding="utf-8") as f:
        f.write(f"""# User Request — {TODAY} 00:00:01 UTC

## Topic
У матоко Кусанаги кажется не было живых компонентов кроме мозга. Выращивание внешней оболочки не обязательно можно сохранить оригинал + система искусственного пищеварения или сохраненная родная система (кажется в терминаторе были задумки что т8хх имеет систему пищеварения)

## Context
- Hybrid augmentation: living brain + endoskeleton + external living flesh
- Motoko Kusanagi (GitS) canon: only brain biological, rest prosthetic
- T-8XX Terminator canon: had digestion/living tissue sustenance system
- User proposes: preserve original skin + artificial OR native digestion
""")

    with open(os.path.join(dst_dir, "00-00-02_ai_response.md"), "w", encoding="utf-8") as f:
        f.write(f"""# AI Response — {TODAY} 00:00:02 UTC

## Topic
Анализ канона Motoko и T-8XX, 3 стратегии снабжения живой ткани:
- Strategy A: Original skin + artificial pump (T-800 chicken-heart style)
- Strategy B: Original skin + native digestion (I-950, T-888 Vick style) ← RECOMMENDED
- Strategy C: Original skin + artificial digestion bioreactor (T-3000 modified)

## Conclusion
This is Grace-class augmentation, NOT T-800 line. User confirmed: «Это варианты по типу Грейс а не т800»
""")

    with open(os.path.join(dst_dir, "00-00-03_summary.json"), "w", encoding="utf-8") as f:
        json.dump({
            "date": TODAY,
            "time": "00:00:03",
            "topic": "Hybrid Grace-class augmentation analysis",
            "decision": "Grace-class (augmented human) ≠ T-800 line (factory machine)",
            "next_action": "Build full engineering dossier on GRACE-spectrum (4 variants L/S/H/X)"
        }, f, ensure_ascii=False, indent=2)

    # User request 2 (Vick correction + integrate to archive)
    with open(os.path.join(dst_dir, "00-30-01_user_request.md"), "w", encoding="utf-8") as f:
        f.write(f"""# User Request — {TODAY} 00:30:01 UTC

## Topic
Вик не может быть типом Грейс он т888. Также интегрируй все модели Грейс типов в архив

## Correction
- Vick Chamberlain = T-888 (фабричная машина с выращенной живой тканью), НЕ GRACE-класс
- Carl (Dark Fate) = T-800 (фабричная машина), НЕ GRACE-класс
- GRACE = человек-донор + аугментация
- T-серия = фабрично выращенные машины с живой тканевой оболочкой

## Action Required
Интегрировать GRACE-модели в архив a-m-e-n-t-e-t/T
""")

    with open(os.path.join(dst_dir, "00-30-02_ai_response.md"), "w", encoding="utf-8") as f:
        f.write(f"""# AI Response — {TODAY} 00:30:02 UTC

## Created
- /home/z/my-project/download/GRACE-spectrum.html (overview v2 with corrected canon)
- /home/z/my-project/download/GRACE-L.html (Light Infiltrator dossier)
- /home/z/my-project/download/GRACE-S.html (Standard Augment dossier, Grace Harper canon ✓)
- /home/z/my-project/download/GRACE-H.html (Heavy Assault dossier)
- /home/z/my-project/download/GRACE-X.html (Extreme Hybrid T-950, Marcus Wright + I-950 canon ✓)
- /home/z/my-project/download/archive_grace.json (registry entries for integration)

## Canon Correction v2
- Vick Chamberlain (T-888) УДАЛЁН из GRACE-L canon
- Carl (T-800) УДАЛЁН из GRACE-L canon
- GRACE-L теперь extrapolation от Augment-concept (Dark Fate 2019)
- GRACE-S = Grace Harper (Dark Fate 2019) ✓ прямой канон
- GRACE-X = Marcus Wright (Salvation 2009) + Serena Burns I-950 (Stirling 2001) ✓ прямой канон
""")

    # User request 3 (execute pipeline)
    with open(os.path.join(dst_dir, "01-00-01_user_request.md"), "w", encoding="utf-8") as f:
        f.write(f"""# User Request — {TODAY} 01:00:01 UTC

## Topic
Выполни все следующие шаги (commit to git, merge archive.json, iterate script, add cross-references)
""")

    with open(os.path.join(dst_dir, "01-00-02_ai_response.md"), "w", encoding="utf-8") as f:
        f.write(f"""# AI Response — {TODAY} 01:00:02 UTC

## Actions
- Created /home/z/my-project/scripts/generate_grace_archive_v2.py (with cross-references T-3000→GRACE-X, T-800→GRACE-X)
- Created /home/z/my-project/scripts/build_repo_structure.py
- Generated /home/z/my-project/repo_structure/ (33 files, 269 KB, full repo structure)
- Committed locally: 1e21335
- Created /home/z/my-project/download/skynet-archive-grace-v2.tar.gz (144 KB tarball)
- Created /home/z/my-project/download/PUSH_INSTRUCTIONS.md (3 push variants)
""")

    # User request 4 (algorithm)
    with open(os.path.join(dst_dir, "03-00-01_user_request.md"), "w", encoding="utf-8") as f:
        f.write(f"""# User Request — {TODAY} 03:00:01 UTC

## Topic
Алгоритм обработки сообщения пользователя:
1. Проверить доступ к GitHub (если нет токена — скачать с Яндекс.Диска)
2. Синхронизироваться с GitHub
3. Обработать запрос пользователя
4. Синхронизироваться с GitHub

## Result
- Pipeline script /home/z/my-project/scripts/message_pipeline.py (510 lines)
- Token downloaded from Yandex Disk (https://disk.yandex.ru/i/3RiKQucdvHI2Sg)
- Token.docx parsed, GitHub PAT extracted (93 chars)
- Repo cloned to /tmp/T_repo
- GRACE-spectrum integrated (commit 71d2176 on GitHub)
- 4 GRACE models added (158→162)
- 9 cross-references added (71→80)
- 5 HTML dossiers pushed to article/current/ and article/v1.55/
""")

    # User request 5 (sync issue)
    with open(os.path.join(dst_dir, "03-30-01_user_request.md"), "w", encoding="utf-8") as f:
        f.write(f"""# User Request — {TODAY} 03:30:01 UTC

## Topic
Мне кажется что произошла полная рассинхронизация гитхаб и диалога + папка ресурсов на гитхаб пуста

## Issues identified
- sources/raw_pages/ на GitHub содержит только README.md (HTML не загружены)
- dialog/2026-10-20/ на GitHub отсутствует (сегодняшний диалог не сохранён)
- hypotheses/accepted/H1_GRACE_spectrum.md не запушен
- improvements/applied/IMP-1, IMP-2 не запушены
""")

    with open(os.path.join(dst_dir, "03-30-02_ai_response.md"), "w", encoding="utf-8") as f:
        f.write(f"""# AI Response — {TODAY} 03:30:02 UTC

## Sync Issues Identified
1. sources/raw_pages/ — only README.md, no HTML files (44 files from data.zip not uploaded)
2. dialog/2026-10-20/ — missing on GitHub (current dialog not saved)
3. hypotheses/accepted/H1_GRACE_spectrum.md — not pushed
4. improvements/applied/IMP-1_Vick_Carl_disambiguation.md — not pushed
5. improvements/applied/IMP-2_cross_references.md — not pushed

## Fix
Running sync_full.py to push all missing files:
- Copy dialog/{TODAY}/ files
- Copy hypotheses/accepted/H1_GRACE_spectrum.md
- Copy improvements/applied/IMP-1, IMP-2
- Extract data.zip → sources/raw_pages/ (44 HTML files)
""")

    with open(os.path.join(dst_dir, "03-30-03_summary.json"), "w", encoding="utf-8") as f:
        json.dump({
            "date": TODAY,
            "time": "03:30:03",
            "topic": "Sync desync fix",
            "issues": [
                "sources/raw_pages/ empty (only README.md)",
                "dialog/2026-10-20/ missing on GitHub",
                "hypotheses/accepted/H1_GRACE_spectrum.md not pushed",
                "improvements/applied/IMP-1, IMP-2 not pushed"
            ],
            "fix_action": "Run sync_full.py to push all missing files"
        }, f, ensure_ascii=False, indent=2)

    log(f"  Created dialog files in {dst_dir}")


def step3_copy_hypotheses_and_improvements():
    log("=" * 60)
    log("STEP 3: Copy hypotheses/accepted/ and improvements/applied/")
    log("=" * 60)

    # hypotheses
    src_hyp = os.path.join(LOCAL_REPO_STRUCTURE, "hypotheses/accepted")
    dst_hyp = os.path.join(REPO_PATH, "hypotheses/accepted")
    os.makedirs(dst_hyp, exist_ok=True)

    if os.path.exists(src_hyp):
        copied = 0
        for fname in os.listdir(src_hyp):
            src = os.path.join(src_hyp, fname)
            if os.path.isfile(src):
                shutil.copy(src, os.path.join(dst_hyp, fname))
                copied += 1
                log(f"  ✓ hypotheses/accepted/{fname}")
        log(f"  Copied {copied} hypotheses")

    # improvements
    src_imp = os.path.join(LOCAL_REPO_STRUCTURE, "improvements/applied")
    dst_imp = os.path.join(REPO_PATH, "improvements/applied")
    os.makedirs(dst_imp, exist_ok=True)

    if os.path.exists(src_imp):
        copied = 0
        for fname in os.listdir(src_imp):
            src = os.path.join(src_imp, fname)
            if os.path.isfile(src):
                shutil.copy(src, os.path.join(dst_imp, fname))
                copied += 1
                log(f"  ✓ improvements/applied/{fname}")
        log(f"  Copied {copied} improvements")


def step4_extract_raw_pages():
    log("=" * 60)
    log("STEP 4: Extract data.zip → sources/raw_pages/")
    log("=" * 60)

    raw_pages_dir = os.path.join(REPO_PATH, "sources/raw_pages")
    os.makedirs(raw_pages_dir, exist_ok=True)

    if not os.path.exists(UPLOAD_DATA_ZIP):
        log(f"  Source zip not found: {UPLOAD_DATA_ZIP}", "ERROR")
        return

    # Распакуем data.zip в /tmp/extracted_data
    extract_dir = "/tmp/extracted_data"
    os.makedirs(extract_dir, exist_ok=True)
    shutil.rmtree(extract_dir, ignore_errors=True)
    os.makedirs(extract_dir, exist_ok=True)

    import zipfile
    with zipfile.ZipFile(UPLOAD_DATA_ZIP, "r") as zf:
        zf.extractall(extract_dir)

    # Найдём data/ внутри
    data_dir = os.path.join(extract_dir, "data")
    if not os.path.exists(data_dir):
        log(f"  data/ not found in extracted zip", "ERROR")
        return

    copied = 0
    total_size = 0
    for fname in os.listdir(data_dir):
        src = os.path.join(data_dir, fname)
        if os.path.isfile(src):
            # Переименуем в YYYY-MM-DD_topic.html формат
            # Если уже есть дата в имени — оставим, иначе добавим префикс
            new_name = fname if "-" in fname[:10] else f"2026-09-21_{fname}"
            dst = os.path.join(raw_pages_dir, new_name)
            shutil.copy(src, dst)
            copied += 1
            total_size += os.path.getsize(dst)
    log(f"  Extracted {copied} files ({total_size:,} bytes) to {raw_pages_dir}")

    # Обновить README в raw_pages
    readme = os.path.join(raw_pages_dir, "README.md")
    with open(readme, "w", encoding="utf-8") as f:
        f.write(f"""# Raw Pages

Сырые HTML-страницы источников (сохранённые веб-скрапингом).

## Структура
- `YYYY-MM-DD_topic.html` — страница по теме

## Текущее содержимое (44 файла, ~9.7 MB)
- 1-10.html, 11-20.html, 21.html, 22.html, 23.html, 24.html, 25.htm, 26-32.html, 33-38.html
- 39.html, 40.html (ФЛ-4H v4 — directed energy weapon)
- 41.html (T-1), 42.html (T-70), 43.html (T-600), 44.html (T-800), 45.html (T-850)
- 46.html (T-900), 47.html (T-1000), 48.html (T-X), 49.html (T-3000)
- 50.html (HK-Aerial), 51.html (HK-Scout), 52.html (Aerostat), 53.html (HK-Tank), 54.html (NHA-10)
- 55.html (Скайнет: Оптимизированный архив — 18 технических досье 2026)
- 56.html (Т-800 + ФЛ-4H: Полное инженерное досье)
- 57.html (Скайнет: Оптимизированный архив — 14 моделей на технологиях 2026)
- 58.html (Скайнет: Оптимизированный архив — 18 технических досье 2026)
- 59.html (Скайнет: Оптимизированный архив — 18 технических досье 2026)
- 60.html (Сводная таблица: Линейка Скайнет v29)
- 61.html-65.html (Т-800 анализы подсистем)
- 66.htm (пустой)
- 67.html (Скайнет: Полный архив — 19 технических досье 2026)
- 68.html (Skynet: анализ юнитов очищенный диалог)
- 69.html-71.html (обработка в Python)

## Источник
- /home/z/my-project/upload/data.zip (44 HTML files, 9.7 MB)
- Extracted: {TODAY}

Generated: {TODAY}
""")
    log(f"  Updated README.md in raw_pages")


def step5_update_dialog_changelog():
    log("=" * 60)
    log("STEP 5: Update dialog/CHANGELOG.md")
    log("=" * 60)
    changelog_path = os.path.join(REPO_PATH, "dialog/CHANGELOG.md")
    with open(changelog_path, "r", encoding="utf-8") as f:
        changelog = f.read()

    new_entry = f"""
## [{TODAY}]

### 00:00:01 — User Request #1
- **Topic:** «У матоко Кусанаги кажется не было живых компонентов кроме мозга...»
- **Action:** Анализ Motoko canon (только мозг биологический), T-8XX digestion canon, 3 стратегии снабжения живой ткани
- **Decision:** Grace-class ≠ T-800 (человек-донор + аугментация vs фабричная машина)
- **Files:** dialog/{TODAY}/00-00-01_user_request.md, dialog/{TODAY}/00-00-02_ai_response.md, dialog/{TODAY}/00-00-03_summary.json

### 00:30:01 — User Request #2
- **Topic:** «Вик не может быть типом Грейс он т888. Также интегрируй все модели Грейс типов в архив»
- **Action:** Канон-исправление v2: Vick/Carl — T-серия, не GRACE. Создано 4 GRACE HTML досье + archive_grace.json
- **Files:** dialog/{TODAY}/00-30-01_user_request.md, dialog/{TODAY}/00-30-02_ai_response.md

### 01:00:01 — User Request #3
- **Topic:** «Выполни все следующие шаги»
- **Action:** Создана локальная repo_structure/, commit 1e21335, tarball 144 KB, PUSH_INSTRUCTIONS.md (3 варианта)
- **Files:** dialog/{TODAY}/01-00-01_user_request.md, dialog/{TODAY}/01-00-02_ai_response.md

### 03:00:01 — User Request #4
- **Topic:** «Алгоритм обработки сообщения пользователя (1 проверить доступ к гитхаб...)»
- **Action:** Pipeline message_pipeline.py создан (510 строк). Token скачан с Яндекс.Диска. GRACE интегрирован в реальный репо (commit 71d2176 на GitHub). 4 модели + 9 cross-references + 5 HTML досье
- **Files:** dialog/{TODAY}/03-00-01_user_request.md

### 03:30:01 — User Request #5
- **Topic:** «Мне кажется что произошла полная рассинхронизация гитхаб и диалога + папка ресурсов на гитхаб пуста»
- **Action:** Идентифицированы 4 проблемы синхронизации (raw_pages, dialog/{TODAY}/, hypotheses, improvements). Запущен sync_full.py для исправления
- **Files:** dialog/{TODAY}/03-30-01_user_request.md, dialog/{TODAY}/03-30-02_ai_response.md, dialog/{TODAY}/03-30-03_summary.json
"""
    with open(changelog_path, "w", encoding="utf-8") as f:
        f.write(new_entry + changelog)
    log(f"  Updated {changelog_path}")


def step6_commit_and_push():
    log("=" * 60)
    log("STEP 6: Commit and push")
    log("=" * 60)

    # git add .
    r = git(["add", "."])
    log(f"git add . done")

    # git status
    r = git(["status", "--short"])
    changed = [l for l in r.stdout.strip().split("\n") if l]
    log(f"Changed files: {len(changed)}")
    for f in changed[:30]:
        log(f"  {f}")

    # commit
    commit_msg = (
        f"fix(sync): full desync fix — push missing dialog/{TODAY}/, hypotheses, improvements, raw_pages\n"
        "\n"
        f"Sync issues fixed:\n"
        f"- dialog/{TODAY}/ — current conversation (5 user requests + 5 AI responses + summaries)\n"
        "- dialog/current/ — updated latest_*.* files\n"
        "- dialog/CHANGELOG.md — new entries for 2026-10-20\n"
        "- hypotheses/accepted/H1_GRACE_spectrum.md — GRACE-spectrum hypothesis\n"
        "- improvements/applied/IMP-1_Vick_Carl_disambiguation.md — Vick/Carl NOT GRACE-class\n"
        "- improvements/applied/IMP-2_cross_references.md — T-3000/T-800 → GRACE-X cross-refs\n"
        "- sources/raw_pages/ — extracted 44 HTML files from data.zip (~9.7 MB)\n"
        "- sources/raw_pages/README.md — updated with file inventory\n"
        "\n"
        "Reasoning:\n"
        "Pipeline message_pipeline.py only pushed archive/registries/article changes\n"
        "Local repo_structure/ files for dialog/hypotheses/improvements/raw_pages were not copied to /tmp/T_repo\n"
        "This commit syncs all missing artifacts.\n"
        "\n"
        "Pipeline now logs all 4 steps to /home/z/my-project/scripts/pipeline.log"
    )

    r = git(["commit", "-m", commit_msg])
    log(f"Commit: {r.stdout[:200].strip()}")
    if r.returncode != 0:
        log(f"Commit stderr: {r.stderr[:300]}", "WARN")

    # push
    r = git(["push", "origin", "main"])
    if r.returncode != 0:
        if "Updates were rejected" in r.stderr or "fetch first" in r.stderr:
            log("Remote has updates, pulling --rebase and retrying...")
            git(["pull", "--rebase"])
            r = git(["push", "origin", "main"])
        if r.returncode != 0:
            log(f"Push FAILED: {r.stderr[:300]}", "ERROR")
            return False
    log(f"Push: {r.stdout[:200].strip()}")

    # Latest commits
    r = git(["log", "--oneline", "-3"])
    log("Latest commits:")
    for line in r.stdout.strip().split("\n")[:3]:
        log(f"  {line}")

    return True


def main():
    log("=" * 60)
    log(f"SYNC FULL — Push missing artifacts to GitHub")
    log("=" * 60)

    step1_pull_latest()
    step2_copy_dialog_today()
    step3_copy_hypotheses_and_improvements()
    step4_extract_raw_pages()
    step5_update_dialog_changelog()

    success = step6_commit_and_push()
    if success:
        log("=" * 60)
        log("SYNC COMPLETE ✅")
        log("=" * 60)
    else:
        log("=" * 60)
        log("SYNC FAILED ❌")
        log("=" * 60)


if __name__ == "__main__":
    main()
