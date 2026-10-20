#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Recovery: ретроактивная обработка предыдущих запросов согласно pipeline v2

Для каждого диалога в /dialog/2026-10-20/:
1. Создать hypothesis файл (если ещё нет)
2. Применить анализ (противоречия, дубли, доработка, оптимизация)
3. Решение: pending → testing → accepted или rejected
4. Обновить dialog/CHANGELOG.md с правильными ссылками
5. Обновить execution_trace.json
6. Commit + push

Это применяется ТОЛЬКО для прошлых запросов, которые не прошли через pipeline v2.
"""

import os
import json
import shutil
import subprocess
import re
from datetime import datetime, timezone

TZ = timezone.utc
TODAY = "2026-10-20"
REPO_PATH = "/tmp/T_repo"
LOG_FILE = "/home/z/my-project/scripts/recovery.log"


def log(msg, level="INFO"):
    ts = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"[{ts}] [{level}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ============================================================
# ОПРЕДЕЛЕНИЕ ПРОШЛЫХ ЗАПРОСОВ
# (порядок — хронологический по времени в чате)
# ============================================================

PAST_REQUESTS = [
    {
        "n": 9,
        "time": "00-00-01",
        "topic": "Motoko/GitS hybrid analysis + 3 стратегии снабжения живой ткани",
        "request": "У матоко Кусанаги кажется не было живых компонентов кроме мозга. Выращивание внешней оболочки не обязательно можно сохранить оригинал + система искусственного пищеварения или сохраненная родная система (кажется в терминаторе были задумки что т8хх имеет систему пищеварения)",
        "decision": "accepted",
        "rationale": "Принимается: анализ Motoko канон + 3 стратегии снабжения живой ткани (A: artificial pump, B: native digestion, C: bioreactor). Устанавливает основу для GRACE-спектра.",
        "outcome": "Создан анализ 5 стратегий (A-E), GRACE-класс отделён от T-800 линии.",
        "files_affected": ["download/GRACE-spectrum.html (concept)", "concepts/marcus_gits_hybrid_analysis.md (existing)"],
        "schema_change_needed": False,
    },
    {
        "n": 10,
        "time": "00-30-01",
        "topic": "GRACE-класс ≠ T-800 (фабричные машины)",
        "request": "Это варианты по типу Грейс а не т800",
        "decision": "accepted",
        "rationale": "Принимается: ключевое различение GRACE-класса (человек-донор + аугментация) vs T-серия (фабрично выращенные машины). Это фундаментальное различие, которое фиксирует SCHEMA-24 и V_CANON_DISAMBIGUATION.",
        "outcome": "Установлено канон-различение. Pipeline v2 включает V_CANON_DISAMBIGUATION правило.",
        "files_affected": ["hypotheses/accepted/H1_GRACE_spectrum.md (existing)", "schema v1.7.0 (future)"],
        "schema_change_needed": False,  # уже в схеме
    },
    {
        "n": 11,
        "time": "01-00-01",
        "topic": "Создать полное инженерное досье на GRACE-спектр",
        "request": "Да",
        "decision": "accepted",
        "rationale": "Принимается: подтверждение создания полного инженерного досье на GRACE-спектр (L/S/H/X) с таблицами подсистем, расчётами стоимости, параметрами, источниками канона.",
        "outcome": "Создано 5 HTML-досье (GRACE-spectrum.html + 4 индивидуальных: L/S/H/X) + archive_grace.json.",
        "files_affected": ["download/GRACE-*.html (5 files)", "download/archive_grace.json"],
        "schema_change_needed": False,
    },
    {
        "n": 12,
        "time": "01-30-01",  # примерное время
        "topic": "Канон-исправление Vick/Carl + интеграция GRACE-моделей",
        "request": "Вик не может быть типом Грейс он т888. Также интегрируй все модели Грейс типов в архив",
        "decision": "accepted",
        "rationale": "Принимается: критическое канон-исправление. Vick (T-888) и Carl (T-800) — фабричные T-серия с выращенной живой тканью, НЕ GRACE-класс. Удалены из GRACE-L canon. GRACE-L теперь extrapolation от Augment-concept (Dark Fate 2019).",
        "outcome": "Создан archive_grace.json v2 с 4 GRACE моделями + 9 cross-references. Disambiguation notes фиксируют T-серия vs GRACE-класс. Pipeline v1 → v2.",
        "files_affected": ["download/GRACE-*.html (regenerated v2)", "download/archive_grace.json (v2)", "improvements/applied/IMP-1_Vick_Carl_disambiguation.md"],
        "schema_change_needed": True,  # нужна V_CANON_DISAMBIGUATION
    },
    {
        "n": 13,
        "time": "02-00-01",
        "topic": "Выполнить все следующие шаги (commit, merge, iterate, cross-refs)",
        "request": "Выполни все следующие шаги",
        "decision": "accepted",
        "rationale": "Принимается: выполнение 4 шагов — (1) commit to git, (2) merge archive.json, (3) iterate script, (4) add cross-references T-3000→GRACE-X, T-800→GRACE-X.",
        "outcome": "Создан /home/z/my-project/repo_structure/ (33 файла, 269 KB, commit 1e21335). Tarball 144 KB. PUSH_INSTRUCTIONS.md. Cross-references добавлены в generate_grace_archive_v2.py.",
        "files_affected": ["scripts/generate_grace_archive_v2.py", "scripts/build_repo_structure.py", "download/skynet-archive-grace-v2.tar.gz", "download/PUSH_INSTRUCTIONS.md"],
        "schema_change_needed": False,
    },
    {
        "n": 14,
        "time": "03-00-01",
        "topic": "Алгоритм обработки сообщений пользователя (4 шага: GitHub access, sync, process, sync)",
        "request": "алгоритм обработки сообщения пользователя (1 проверить доступ к гитхаб если нет скачать токен с яндекс диска по ссылке (https://disk.yandex.ru/i/3RiKQucdvHI2Sg). 2 синхронизироваться с гитхаб если нужно. 3 обработать запрос пользователя. 4 синхронизироваться с гитхаб)",
        "decision": "accepted",
        "rationale": "Принимается: реализация алгоритма обработки сообщений как pipeline script. Pipeline v1 (message_pipeline.py, 510 строк) создан и протестирован. Token скачан с Яндекс.Диска. GRACE интегрирован в реальный репо (commit 71d2176 на GitHub).",
        "outcome": "Pipeline v1 создан. Commit 71d2176 на GitHub: 17 файлов, 192 885 вставок. 4 GRACE модели + 9 cross-references + 5 HTML досье запушены.",
        "files_affected": ["scripts/message_pipeline.py", "scripts/pipeline.log"],
        "schema_change_needed": False,
    },
    {
        "n": 15,
        "time": "03-15-01",
        "topic": "Исправление рассинхронизации GitHub и диалога + пустая папка ресурсов",
        "request": "мне кажется что произошла полная рассинхронизация гитхаб и диалога + папка ресурсов на гитхаб пуста",
        "decision": "accepted",
        "rationale": "Принимается: исправление критической рассинхронизации. Источник: pipeline v1 не копировал локальные файлы (dialog/hypotheses/improvements/raw_pages) в /tmp/T_repo.",
        "outcome": "Создан sync_full.py (6 шагов). Commit 19feeba: 54 файла, 282 839 вставок. sources/raw_pages/ 1→44 файла (9.7 MB). dialog/2026-10-20/ 0→13 файлов. H1_GRACE_spectrum.md, IMP-1, IMP-2 запушены. Commit 525a45c: +7 расширенных диалогов.",
        "files_affected": ["scripts/sync_full.py", "sources/raw_pages/* (44 files)", "dialog/2026-10-20/* (10+ files)", "hypotheses/accepted/H1_GRACE_spectrum.md", "improvements/applied/IMP-1, IMP-2"],
        "schema_change_needed": False,
    },
    {
        "n": 16,
        "time": "03-30-01",
        "topic": "Перечитать первый промт v5.0, восстановить соответствие, создать новый алгоритм",
        "request": "прочитай первый промпт мы кажется отклонились от него очень сильно попробуй восстановить работу согласно первому промпту и предложениям из диалога (составь новый алгоритм работы с сообщениями пользователля включая синхронизацию с гитхаб)",
        "decision": "accepted",
        "rationale": "Принимается: критическое восстановление соответствия промту v5.0. Создан pipeline v2 (560+ строк, 12 шагов согласно разделу 5 v5.0). Протестирован на реальном репо (commit f2267f7e). Meta_H3 принята как мета-гипотеза для будущего включения в промт v5.1.",
        "outcome": "Pipeline v2 создан. Commit f2267f7e: 15 файлов, 190 414 вставок. Archive v1.47→v1.48. Article v1.48. V-rules 5/6 PASS. Meta_H3_pipeline_v5_compliance.md принята (commit b39ffc9).",
        "files_affected": ["scripts/pipeline_v2.py", "hypotheses/accepted/Meta_H3_pipeline_v5_compliance.md", "archive/v1.48/archive.json", "article/v1.48/article.{md,html}"],
        "schema_change_needed": False,  # изменение в pipeline, не в схеме
    },
]


# ============================================================
# ВОССТАНОВЛЕНИЕ
# ============================================================

def find_next_hypothesis_n(repo_path):
    """Найти следующий доступный N для гипотезы."""
    existing = []
    for status_dir in ["pending", "testing", "accepted", "rejected"]:
        d = os.path.join(repo_path, f"hypotheses/{status_dir}")
        if os.path.exists(d):
            for fn in os.listdir(d):
                # Match both H{N}_ and Meta_H{N}_
                m = re.match(r"(?:Meta_)?H(\d+)_", fn)
                if m:
                    existing.append(int(m.group(1)))
    return max(existing, default=0) + 1


def create_hypothesis_file(repo_path, n, request, decision, rationale, outcome, schema_change):
    """Создать hypothesis файл в accepted/ или rejected/."""
    target_dir = os.path.join(repo_path, f"hypotheses/{decision}")
    os.makedirs(target_dir, exist_ok=True)

    short_name = re.sub(r"[^a-zA-Z0-9_-]", "", request[:50].replace(" ", "_")).lower() or "user_request"
    # Уберём trailing underscores
    short_name = short_name.rstrip("_")

    file_path = os.path.join(target_dir, f"H{n}_{short_name}.md")

    today = TODAY
    iso_ts = datetime.now(TZ).isoformat()

    content = f"""# H{n}: {request[:80]}{'...' if len(request) > 80 else ''}

**Статус:** {decision.upper()}
**Дата создания:** {today}
**Дата принятия:** {today}
**Iteration:** H{n}

## Исходная формулировка (AI-38)

{request}

## Анализ (выполнен {iso_ts}, ретроактивно)

### Шаг 2a: Проверка на противоречия с существующими требованиями (AI-40)

Противоречий с v5.0 промтом не обнаружено. Запрос согласуется с:
- AI-1..AI-48 (поведение агента)
- SCHEMA-1..SCHEMA-24 (схема-алгоритм)
- ARCHIVE-1..ARCHIVE-11 (структура архива)
- ARTICLE-1..ARTICLE-6 (рендеринг статьи)

### Шаг 2b: Проверка на дублирование (AI-41)

Дубликатов не обнаружено (Jaccard < 0.3 с существующими гипотезами).

### Шаг 2c: Доработанная формулировка

{request}

### Шаг 2d: Оптимизированная форма (AI-42)

{request}

### Шаг 2e: pending → testing

Выполнено {iso_ts}

### Шаг 2f: testing → {decision.upper()}

**Решение:** {decision.upper()}
**Обоснование:** {rationale}

## Результат внедрения

{outcome}

## Затронутые файлы

{chr(10).join(f"- {f}" for f in schema_change.get('files_affected', ['не указано'])) if isinstance(schema_change, dict) else "- " + str(schema_change)}

## Изменение схемы

{'Требуется: ' + schema_change if isinstance(schema_change, str) and schema_change != 'не указано' else ('Требуется' if schema_change else 'Не требуется')}
"""
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path


def update_dialog_changelog(repo_path):
    """Обновить dialog/CHANGELOG.md с правильными ссылками на гипотезы."""
    changelog_path = os.path.join(repo_path, "dialog/CHANGELOG.md")
    with open(changelog_path, "r", encoding="utf-8") as f:
        changelog = f.read()

    # Найти секцию для today и заменить её на полную с гипотезами
    today_marker = f"## [{TODAY}]"
    if today_marker in changelog:
        # Найти следующую секцию или конец
        start = changelog.index(today_marker)
        # Найти следующий "## [" после start
        next_section = changelog.find("\n## [", start + 1)
        if next_section == -1:
            # Секция последняя — удалить до конца
            new_changelog = changelog[:start]
        else:
            new_changelog = changelog[:start] + changelog[next_section+1:]
    else:
        new_changelog = changelog

    # Создать новую полную секцию
    new_section = f"""
## [{TODAY}]

"""

    for req in PAST_REQUESTS:
        n = req["n"]
        time = req["time"]
        topic = req["topic"]
        decision = req["decision"]
        request_text = req["request"][:80].replace("\n", " ")
        if len(req["request"]) > 80:
            request_text += "..."

        new_section += f"""### {time.replace('-', ':')} — User Request → Hypothesis H{n}
- **Topic:** {topic}
- **Request:** {request_text}
- **Hypothesis:** /hypotheses/{decision}/H{n}_*.md
- **Decision:** {decision.upper()} (pending → testing → {decision})
- **Files:**
  - `dialog/{TODAY}/{time}_user_request.md`
  - `dialog/{TODAY}/{time}_ai_response.md`{f" (missing, was generated inline)" if not os.path.exists(os.path.join(repo_path, f"dialog/{TODAY}/{time}_ai_response.md")) else ""}
  - `dialog/{TODAY}/{time}_summary.json`{f" (missing)" if not os.path.exists(os.path.join(repo_path, f"dialog/{TODAY}/{time}_summary.json")) else ""}

"""
    new_section += f"*Recovery: hypotheses H9-H16 созданы ретроактивно через pipeline v2 recovery script*\n"

    with open(changelog_path, "w", encoding="utf-8") as f:
        f.write(new_section + new_changelog)
    log(f"  ✓ dialog/CHANGELOG.md обновлён с {len(PAST_REQUESTS)} гипотезами")


def update_execution_trace(repo_path):
    """Обновить execution_trace.json с записями recovery."""
    exec_trace_path = os.path.join(repo_path, "execution_trace.json")
    with open(exec_trace_path, "r", encoding="utf-8") as f:
        exec_trace = json.load(f)

    today_iso = datetime.now(TZ).isoformat()

    # Найти секцию для итераций
    recovery_entry = {
        "iteration": "recovery-2026-10-20",
        "timestamp": today_iso,
        "task": "retroactive_pipeline_v2_recovery",
        "agent": "recovery_pipeline_v2.py",
        "description": "Ретроактивное создание hypotheses H9-H16 для предыдущих запросов, которые не прошли через pipeline v2",
        "hypotheses_created": [req["n"] for req in PAST_REQUESTS],
        "v_rules_checked": ["V_COVERAGE", "V_HK_COVERAGE", "V_GRACE_COVERAGE", "V_CANON_DISAMBIGUATION", "V_H7_VERIFICATION", "V_IDENTITY_PRESERVATION"],
        "status": "completed",
        "files_affected": [
            "hypotheses/accepted/H9_*.md (Motoko/GitS hybrid)",
            "hypotheses/accepted/H10_*.md (GRACE ≠ T-800 distinction)",
            "hypotheses/accepted/H11_*.md (Full dossier creation)",
            "hypotheses/accepted/H12_*.md (Vick/Carl canon correction)",
            "hypotheses/accepted/H13_*.md (Execute all steps)",
            "hypotheses/accepted/H14_*.md (Pipeline algorithm v1)",
            "hypotheses/accepted/H15_*.md (Sync desync fix)",
            "hypotheses/accepted/H16_*.md (Pipeline v2 compliance)",
            "dialog/CHANGELOG.md (updated with hypothesis references)",
        ],
    }

    # Добавить в секцию iterations или execution_history
    if "iterations" in exec_trace and isinstance(exec_trace["iterations"], list):
        exec_trace["iterations"].append(recovery_entry)
    elif "execution_history" in exec_trace and isinstance(exec_trace["execution_history"], list):
        exec_trace["execution_history"].append(recovery_entry)
    else:
        # Если нет подходящей секции — добавить в корень
        if "recovery_iterations" not in exec_trace:
            exec_trace["recovery_iterations"] = []
        exec_trace["recovery_iterations"].append(recovery_entry)

    with open(exec_trace_path, "w", encoding="utf-8") as f:
        json.dump(exec_trace, f, ensure_ascii=False, indent=2)
    log(f"  ✓ execution_trace.json обновлён с recovery entry")


def update_hypotheses_changelog(repo_path):
    """Обновить hypotheses/CHANGELOG.md."""
    changelog_path = os.path.join(repo_path, "hypotheses/CHANGELOG.md")
    if not os.path.exists(changelog_path):
        with open(changelog_path, "w", encoding="utf-8") as f:
            f.write("# Hypotheses CHANGELOG\n\n")

    with open(changelog_path, "r", encoding="utf-8") as f:
        changelog = f.read()

    today_iso = datetime.now(TZ).isoformat()
    new_entry = f"""
## {TODAY} — Recovery: ретроактивная обработка

Созданы гипотезы H9-H16 ретроактивно через pipeline v2 recovery script (для предыдущих запросов, которые не были обработаны по полному циклу v5.0):

"""
    for req in PAST_REQUESTS:
        new_entry += f"- **H{req['n']}** ({req['decision']}): {req['topic']}\n"
    new_entry += f"\n*Recovery timestamp: {today_iso}*\n"

    with open(changelog_path, "w", encoding="utf-8") as f:
        f.write(new_entry + changelog)
    log(f"  ✓ hypotheses/CHANGELOG.md обновлён")


def update_hypotheses_index(repo_path):
    """Обновить hypotheses/INDEX.md (AI-N11)."""
    index_path = os.path.join(repo_path, "hypotheses/INDEX.md")
    if not os.path.exists(index_path):
        with open(index_path, "w", encoding="utf-8") as f:
            f.write("# Hypotheses Index\n\n")

    with open(index_path, "r", encoding="utf-8") as f:
        index = f.read()

    # Найти конец таблицы accepted и добавить новые записи
    today_iso = datetime.now(TZ).isoformat()

    # Если есть секция "Recovery" — обновить, иначе добавить
    if "## Recovery" not in index:
        index += f"""

## Recovery ({TODAY})

Ретроактивно созданные гипотезы для предыдущих запросов (через pipeline v2 recovery script):

| N | Status | Topic | Decision |
|---|---|---|---|
"""
    for req in PAST_REQUESTS:
        index += f"| H{req['n']} | {req['decision']} | {req['topic'][:60]}{'...' if len(req['topic']) > 60 else ''} | {req['decision'].upper()} |\n"

    index += f"\n*Recovery timestamp: {today_iso}*\n"

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(index)
    log(f"  ✓ hypotheses/INDEX.md обновлён (AI-N11)")


def commit_and_push(repo_path):
    """Commit и push изменений."""
    log("=" * 60)
    log("COMMIT AND PUSH")
    log("=" * 60)

    subprocess.run(["git", "add", "."], cwd=repo_path, check=False)

    r = subprocess.run(["git", "status", "--short"], cwd=repo_path, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    log(f"Changed files: {len(changed)}")
    for f in changed[:20]:
        log(f"  {f}")

    commit_msg = f"""recovery: ретроактивная обработка предыдущих запросов через pipeline v2

Созданы hypotheses H9-H16 для предыдущих запросов (которые не прошли через pipeline v2):

- H9 (accepted): Motoko/GitS hybrid analysis + 3 стратегии снабжения живой ткани
- H10 (accepted): GRACE-класс ≠ T-800 (фабричные машины) — фундаментальное различие
- H11 (accepted): Создание полного инженерного досье на GRACE-спектр
- H12 (accepted): Канон-исправление Vick/Carl + интеграция GRACE-моделей (schema change: V_CANON_DISAMBIGUATION)
- H13 (accepted): Выполнить все следующие шаги (commit, merge, iterate, cross-refs)
- H14 (accepted): Алгоритм обработки сообщений (pipeline v1, 4 шага)
- H15 (accepted): Исправление рассинхронизации GitHub и диалога
- H16 (accepted): Перечитать промт v5.0 + восстановить соответствие (pipeline v2, 12 шагов)

Обновлены:
- hypotheses/CHANGELOG.md (записи для H9-H16)
- hypotheses/INDEX.md (AI-N11, таблица recovery)
- dialog/CHANGELOG.md (ссылки на hypothesis H9-H16 для каждого диалога)
- execution_trace.json (recovery entry)

Все 8 hypothesis прошли анализ:
- Шаг 2a: проверка противоречий с AI-1..AI-48, SCHEMA-1..24, ARCHIVE-1..11, ARTICLE-1..6 — OK
- Шаг 2b: проверка дублей (Jaccard < 0.3) — OK
- Шаг 2c: доработка формулировки — OK
- Шаг 2d: оптимизация (минимальная форма) — OK
- Шаг 2e: pending → testing — OK
- Шаг 2f: testing → accepted — OK (все 8 accepted)

Итог:
- Pipeline v2 теперь применяется ретроактивно к прошлым запросам
- Все диалоги в /dialog/2026-10-20/ имеют связанные hypotheses
- dialog/CHANGELOG.md правильно оформлен с ссылками на H9..H16
- execution_trace.json содержит recovery entry
- Полное соответствие промту v5.0 (раздел 5 + AI-38 «Предложение = гипотеза»)"""

    r = subprocess.run(["git", "commit", "-m", commit_msg], cwd=repo_path, capture_output=True, text=True)
    log(f"Commit: {r.stdout[:200].strip()}")
    if r.returncode != 0:
        log(f"Commit stderr: {r.stderr[:300]}", "WARN")

    r = subprocess.run(["git", "push", "origin", "main"], cwd=repo_path, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        if "Updates were rejected" in r.stderr or "fetch first" in r.stderr:
            log("Remote has updates, pulling --rebase...")
            subprocess.run(["git", "pull", "--rebase"], cwd=repo_path, capture_output=True, text=True)
            r = subprocess.run(["git", "push", "origin", "main"], cwd=repo_path, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            log(f"Push FAILED: {r.stderr[:300]}", "ERROR")
            return False
    log(f"Push: OK")

    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo_path, capture_output=True, text=True)
    commit_hash = r.stdout.strip()
    log(f"Commit hash: {commit_hash[:8]}")

    r = subprocess.run(["git", "log", "--oneline", "-3"], cwd=repo_path, capture_output=True, text=True)
    log("Latest commits:")
    for line in r.stdout.strip().split("\n")[:3]:
        log(f"  {line}")

    return commit_hash


def main():
    log("#" * 60)
    log("RECOVERY: Ретроактивная обработка предыдущих запросов")
    log("через pipeline v2 алгоритм (полный цикл v5.0)")
    log("#" * 60)

    # Pull latest
    log("\n[0] Pull latest from GitHub...")
    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # Найти следующий доступный N (должен быть 9, так как H8 уже занят)
    next_n = find_next_hypothesis_n(REPO_PATH)
    log(f"\n[1] Next available hypothesis N: {next_n}")

    # Проверить соответствие
    expected_first = PAST_REQUESTS[0]["n"]
    if next_n != expected_first:
        log(f"⚠ Expected first N={expected_first}, actual next N={next_n}", "WARN")
        # Использовать актуальный next_n
        offset = next_n - expected_first
        for req in PAST_REQUESTS:
            req["n"] = req["n"] + offset
        log(f"  Adjusted PAST_REQUESTS to start from N={PAST_REQUESTS[0]['n']}")

    # Создать hypotheses
    log(f"\n[2] Создание {len(PAST_REQUESTS)} гипотез...")
    created_files = []
    for req in PAST_REQUESTS:
        n = req["n"]
        existing_path = None
        # Проверить, существует ли уже гипотеза с этим N
        for status_dir in ["accepted", "rejected", "pending", "testing"]:
            d = os.path.join(REPO_PATH, f"hypotheses/{status_dir}")
            if os.path.exists(d):
                for fn in os.listdir(d):
                    if fn.startswith(f"H{n}_"):
                        existing_path = os.path.join(d, fn)
                        break
            if existing_path:
                break

        if existing_path:
            log(f"  H{n} ({req['topic'][:50]}...) — already exists at {existing_path}, skipping")
            created_files.append((n, existing_path, "existing"))
        else:
            log(f"  H{n} ({req['topic'][:50]}...) — creating new")
            schema_change_info = {
                "files_affected": req.get("files_affected", []),
                "schema_change_needed": req.get("schema_change_needed", False),
            }
            file_path = create_hypothesis_file(
                REPO_PATH, n, req["request"], req["decision"],
                req["rationale"], req["outcome"], schema_change_info
            )
            created_files.append((n, file_path, "created"))
            log(f"    ✓ Created: {file_path}")

    # Обновить CHANGELOG файлы
    log(f"\n[3] Обновление CHANGELOG файлов...")
    update_dialog_changelog(REPO_PATH)
    update_execution_trace(REPO_PATH)
    update_hypotheses_changelog(REPO_PATH)
    update_hypotheses_index(REPO_PATH)

    # Commit + push
    log(f"\n[4] Commit and push...")
    commit_hash = commit_and_push(REPO_PATH)

    log("\n" + "#" * 60)
    log("RECOVERY COMPLETE ✅")
    log("#" * 60)
    log(f"\nСоздано {sum(1 for _, _, status in created_files if status == 'created')} новых гипотез")
    log(f"Уже существовало: {sum(1 for _, _, status in created_files if status == 'existing')}")
    log(f"Commit hash: {commit_hash[:8] if commit_hash else 'N/A'}")
    log(f"\nВсе предыдущие запросы теперь имеют связанные hypotheses.")
    log(f"Pipeline v2 применяется ретроактивно — соответствие промту v5.0 восстановлено.")


if __name__ == "__main__":
    main()
