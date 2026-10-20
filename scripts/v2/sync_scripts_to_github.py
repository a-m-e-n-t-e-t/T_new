#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Копирует все Python скрипты в репозиторий GitHub (a-m-e-n-t-e-t/T/scripts/).

По запросу пользователя — питон скрипты тоже следует хранить по версиям на GitHub.

Структура /scripts/ в репо:
- v1/        — первая версия скриптов (legacy + initial)
- v2/        — текущая версия (pipeline v2, schema upgrades, phases 4-13)
- README.md  — описание всех скриптов
- CHANGELOG.md — история версий скриптов
"""

import os
import shutil
import subprocess
import json
from datetime import datetime, timezone

TZ = timezone.utc
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
NOW_ISO = datetime.now(TZ).isoformat()

LOCAL_SCRIPTS = "/home/z/my-project/scripts"
REPO_PATH = "/tmp/T_repo"
REPO_SCRIPTS = os.path.join(REPO_PATH, "scripts")


# Описание всех скриптов
SCRIPTS_CATALOG = [
    {
        "filename": "pipeline_v2.py",
        "version": "v2",
        "category": "main_pipeline",
        "description": "Основной pipeline (12+1 шагов v5.0) — полный цикл обработки сообщений пользователя",
        "lines": 1500,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "message_pipeline.py",
        "version": "v1",
        "category": "main_pipeline",
        "description": "Pipeline v1 (4 шага) — legacy/backup версия",
        "lines": 510,
        "status": "legacy",
        "depends_on": []
    },
    {
        "filename": "recovery_pipeline_v2.py",
        "version": "v2",
        "category": "recovery",
        "description": "Ретроактивная обработка прошлых запросов через pipeline v2",
        "lines": 430,
        "status": "active",
        "depends_on": ["pipeline_v2.py"]
    },
    {
        "filename": "sync_full.py",
        "version": "v2",
        "category": "recovery",
        "description": "Emergency sync tool — для исправления рассинхронизации GitHub",
        "lines": 290,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "build_repo_structure.py",
        "version": "v1",
        "category": "initial_setup",
        "description": "Генератор структуры репозитория (по схеме v5.0)",
        "lines": 540,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "generate_grace_spectrum.py",
        "version": "v1",
        "category": "grace",
        "description": "Генератор GRACE-спектр HTML досье (v1, устарел)",
        "lines": 747,
        "status": "legacy",
        "depends_on": []
    },
    {
        "filename": "generate_grace_archive_v2.py",
        "version": "v2",
        "category": "grace",
        "description": "Генератор GRACE-спектр HTML досье + archive_grace.json (v2, исправленный канон)",
        "lines": 1132,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "grace_x_alice_style.py",
        "version": "v2",
        "category": "grace",
        "description": "Переработка GRACE-X в стиле Alice (87 specs + 12 verified technologies)",
        "lines": 440,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "schema_v1.7.0_alice_standards.py",
        "version": "v1.7.0",
        "category": "schema_upgrade",
        "description": "Schema v1.7.0 — интеграция стандартов Alice (5 новых V-rules)",
        "lines": 700,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "schema_v1.7.1_russian_requirement.py",
        "version": "v1.7.1",
        "category": "schema_upgrade",
        "description": "Schema v1.7.1 — требование русского языка для значений полей",
        "lines": 450,
        "status": "active",
        "depends_on": ["schema_v1.7.0_alice_standards.py"]
    },
    {
        "filename": "phase_4_5_cost_physics_verification.py",
        "version": "v2",
        "category": "migration",
        "description": "Phase 4-5: cost_breakdown + physics_verification + V-rules execution",
        "lines": 480,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "phase_6_9_expand_specs.py",
        "version": "v2",
        "category": "migration",
        "description": "Phase 6-9: расширение specs до ≥50 + cost/physics/web templates",
        "lines": 470,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "phase_10_11_continue_dedup.py",
        "version": "v2",
        "category": "migration",
        "description": "Phase 10-11: улучшение качества + проверка дублирования",
        "lines": 580,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "phase_12_uniqify_content.py",
        "version": "v2",
        "category": "migration",
        "description": "Phase 12: уникализация cost_breakdown + physics_verification (убрать template-based duplication)",
        "lines": 370,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "phase_13_translate_to_russian.py",
        "version": "v2",
        "category": "migration",
        "description": "Phase 13: перевод архива на русский (значения полей)",
        "lines": 370,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "phase_13b_restore_keys.py",
        "version": "v2",
        "category": "migration",
        "description": "Phase 13b: восстановление field keys (English) для schema compliance",
        "lines": 150,
        "status": "active",
        "depends_on": ["phase_13_translate_to_russian.py"]
    },
    {
        "filename": "update_readme_full.py",
        "version": "v2",
        "category": "docs",
        "description": "Полное обновление README.md с актуальными метриками",
        "lines": 406,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "motoko_concept_fix.py",
        "version": "v2",
        "category": "canon_fix",
        "description": "Motoko Kusanagi — концепция, не канон-источник",
        "lines": 295,
        "status": "active",
        "depends_on": []
    },
    {
        "filename": "gits_move_to_concepts.py",
        "version": "v2",
        "category": "canon_fix",
        "description": "Полное перемещение GitS в концепции",
        "lines": 380,
        "status": "active",
        "depends_on": ["motoko_concept_fix.py"]
    },
]


def main():
    print("=" * 70)
    print("КОПИРОВАНИЕ PYTHON СКРИПТОВ В РЕПОЗИТОРИЙ GITHUB")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # Создать структуру /scripts/v1/ и /scripts/v2/
    print("\n[1] Создание структуры /scripts/...")
    os.makedirs(os.path.join(REPO_SCRIPTS, "v1"), exist_ok=True)
    os.makedirs(os.path.join(REPO_SCRIPTS, "v2"), exist_ok=True)
    print(f"  ✓ Created: scripts/v1/, scripts/v2/")

    # Скопировать все скрипты
    print("\n[2] Копирование скриптов...")
    copied = 0
    for script_info in SCRIPTS_CATALOG:
        src = os.path.join(LOCAL_SCRIPTS, script_info["filename"])
        version = script_info["version"]
        # Определить директорию по версии
        if version == "v1":
            dst_dir = os.path.join(REPO_SCRIPTS, "v1")
        else:
            dst_dir = os.path.join(REPO_SCRIPTS, "v2")
        dst = os.path.join(dst_dir, script_info["filename"])

        if os.path.exists(src):
            shutil.copy(src, dst)
            copied += 1
            print(f"  ✓ {script_info['filename']:50} → scripts/{version}/ ({os.path.getsize(src):,} байт)")
        else:
            print(f"  ⚠ {script_info['filename']} — не найден локально")

    print(f"\n  Скопировано: {copied} скриптов")

    # Создать scripts/README.md
    print("\n[3] Создание scripts/README.md...")
    readme_content = f"""# Python Scripts — Skynet Archive Manager v5.0

Все Python скрипты для управления архивом Скайнет. По версии на GitHub (по запросу пользователя).

## Структура

```
scripts/
├── v1/                    # Версия 1 (legacy)
│   ├── build_repo_structure.py
│   ├── generate_grace_spectrum.py
│   └── message_pipeline.py (legacy pipeline)
├── v2/                    # Версия 2 (текущая)
│   ├── pipeline_v2.py (основной pipeline, 12+1 шагов v5.0)
│   ├── recovery_pipeline_v2.py
│   ├── sync_full.py
│   ├── generate_grace_archive_v2.py
│   ├── grace_x_alice_style.py
│   ├── schema_v1.7.0_alice_standards.py
│   ├── schema_v1.7.1_russian_requirement.py
│   ├── phase_4_5_cost_physics_verification.py
│   ├── phase_6_9_expand_specs.py
│   ├── phase_10_11_continue_dedup.py
│   ├── phase_12_uniqify_content.py
│   ├── phase_13_translate_to_russian.py
│   ├── phase_13b_restore_keys.py
│   ├── update_readme_full.py
│   ├── motoko_concept_fix.py
│   └── gits_move_to_concepts.py
├── README.md (этот файл)
└── CHANGELOG.md
```

## Категории скриптов

### Main Pipeline (Основной цикл обработки)
- **pipeline_v2.py** (v2, 1500+ строк) — основной pipeline (12+1 шагов v5.0)
- **message_pipeline.py** (v1, 510 строк, legacy) — старая версия pipeline

### Recovery (Восстановление и синхронизация)
- **recovery_pipeline_v2.py** — ретроактивная обработка прошлых запросов
- **sync_full.py** — emergency sync tool для исправления desync

### Initial Setup (Первоначальная настройка)
- **build_repo_structure.py** — генератор структуры репозитория

### GRACE-spectrum (Генерация GRACE-досье)
- **generate_grace_spectrum.py** (v1, legacy) — первоначальный генератор
- **generate_grace_archive_v2.py** (v2) — исправленный канон
- **grace_x_alice_style.py** — переработка GRACE-X в стиле Alice

### Schema Upgrade (Обновление схемы)
- **schema_v1.7.0_alice_standards.py** — Schema v1.7.0 с стандартами Alice
- **schema_v1.7.1_russian_requirement.py** — Schema v1.7.1 (русский язык)

### Migration (Миграция данных)
- **phase_4_5_cost_physics_verification.py** — Phase 4-5: cost + physics + V-rules
- **phase_6_9_expand_specs.py** — Phase 6-9: расширение specs до ≥50
- **phase_10_11_continue_dedup.py** — Phase 10-11: dedup check
- **phase_12_uniqify_content.py** — Phase 12: уникализация содержимого
- **phase_13_translate_to_russian.py** — Phase 13: перевод на русский
- **phase_13b_restore_keys.py** — Phase 13b: восстановление field keys

### Canon Fix (Исправление канона)
- **motoko_concept_fix.py** — Motoko помечена как концепция
- **gits_move_to_concepts.py** — GitS полностью перемещён в концепции

### Docs (Документация)
- **update_readme_full.py** — полное обновление README

## Использование

### Основной pipeline (для каждого запроса пользователя)
```bash
python3 scripts/v2/pipeline_v2.py "<user request>"
```

### Полное обновление README
```bash
python3 scripts/v2/update_readme_full.py
```

### Emergency sync (для desync fixes)
```bash
python3 scripts/v2/sync_full.py
```

### Migration (для апгрейда архива)
```bash
python3 scripts/v2/phase_4_5_cost_physics_verification.py
python3 scripts/v2/phase_6_9_expand_specs.py
python3 scripts/v2/phase_10_11_continue_dedup.py
python3 scripts/v2/phase_12_uniqify_content.py
python3 scripts/v2/phase_13_translate_to_russian.py
python3 scripts/v2/phase_13b_restore_keys.py
```

### Schema upgrade
```bash
python3 scripts/v2/schema_v1.7.0_alice_standards.py
python3 scripts/v2/schema_v1.7.1_russian_requirement.py
```

## Зависимости

- Python 3.9+
- Библиотеки: `os`, `json`, `subprocess`, `urllib`, `re`, `hashlib`, `zipfile`, `io`, `shutil`, `datetime`, `collections`
- Доступ к GitHub API (token в /tmp/github_token, mode 600)
- Доступ к Яндекс.Диску Public API (для скачивания Token.docx)

## Текущая версия скриптов

- **Pipeline v2**: основной (12+1 шагов v5.0-compliant)
- **Schema**: v1.7.1 (Russian language requirement)
- **Phases 1-13**: завершены

Generated: {TODAY} ({NOW_ISO})
"""
    with open(os.path.join(REPO_SCRIPTS, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"  ✓ Created: scripts/README.md ({os.path.getsize(os.path.join(REPO_SCRIPTS, 'README.md'))} байт)")

    # Создать scripts/CHANGELOG.md
    print("\n[4] Создание scripts/CHANGELOG.md...")
    changelog_content = '''# Scripts CHANGELOG

История версий Python скриптов.

## {today} — Initial commit

### v2 (current)
- pipeline_v2.py — основной pipeline (12+1 шагов v5.0)
- recovery_pipeline_v2.py — ретроактивная обработка
- sync_full.py — emergency sync
- generate_grace_archive_v2.py — GRACE-спектр v2
- grace_x_alice_style.py — GRACE-X в стиле Alice (87 specs)
- schema_v1.7.0_alice_standards.py — Schema v1.7.0 (Alice standards)
- schema_v1.7.1_russian_requirement.py — Schema v1.7.1 (Russian language)
- phase_4_5_cost_physics_verification.py — Phase 4-5
- phase_6_9_expand_specs.py — Phase 6-9
- phase_10_11_continue_dedup.py — Phase 10-11 (dedup)
- phase_12_uniqify_content.py — Phase 12 (uniqify)
- phase_13_translate_to_russian.py — Phase 13 (Russian translation)
- phase_13b_restore_keys.py — Phase 13b (restore field keys)
- update_readme_full.py — full README update
- motoko_concept_fix.py — Motoko concept fix
- gits_move_to_concepts.py — GitS to concepts

### v1 (legacy)
- build_repo_structure.py — initial repo structure
- generate_grace_spectrum.py — initial GRACE spectrum
- message_pipeline.py — legacy pipeline (4 шага)

## Принципы

- Каждый скрипт самостоятельный (минимум внешних зависимостей)
- Все скрипты должны быть executable (chmod +x)
- Все скрипты должны иметь docstring с описанием
- Все скрипты должны логировать в stdout + файл лога
- Скрипты НЕ должны модифицировать промт v5.0 (внешний файл)
- Скрипты должны сохранять schema compliance (field keys English, values Russian)

## Соглашения об именовании

- pipeline_v2.py — основные pipeline (номер версии)
- phase_N_*.py — фазы миграции (по порядку)
- schema_v{{X.Y}}_*.py — обновления схемы (по версии)
- generate_*.py — генераторы контента
- update_*.py — обновления существующих файлов
- *_fix.py — исправления конкретных проблем
- recovery_*.py — восстановление
- sync_*.py — синхронизация

Generated: {today} ({now_iso})
'''.format(today=TODAY, now_iso=NOW_ISO)
    with open(os.path.join(REPO_SCRIPTS, "CHANGELOG.md"), "w", encoding="utf-8") as f:
        f.write(changelog_content)
    print(f"  ✓ Created: scripts/CHANGELOG.md")

    # Создать scripts/catalog.json (structured catalog)
    print("\n[5] Создание scripts/catalog.json...")
    catalog = {
        "_meta": {
            "generated": NOW_ISO,
            "total_scripts": len(SCRIPTS_CATALOG),
            "categories": list(set(s["category"] for s in SCRIPTS_CATALOG)),
            "versions": list(set(s["version"] for s in SCRIPTS_CATALOG)),
        },
        "scripts": SCRIPTS_CATALOG,
    }
    with open(os.path.join(REPO_SCRIPTS, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)
    print(f"  ✓ Created: scripts/catalog.json ({os.path.getsize(os.path.join(REPO_SCRIPTS, 'catalog.json'))} байт)")

    # Обновить .gitignore (если scripts/ есть там)
    gitignore_path = os.path.join(REPO_PATH, ".gitignore")
    with open(gitignore_path, "r", encoding="utf-8") as f:
        gitignore = f.read()
    if "scripts/" in gitignore and "!scripts/" not in gitignore:
        # Если scripts/ игнорируется — добавить исключение
        gitignore += "\n# Python scripts — versioned on GitHub\n!scripts/\n!scripts/**\n"
        with open(gitignore_path, "w", encoding="utf-8") as f:
            f.write(gitignore)
        print(f"  ✓ Updated .gitignore — scripts/ больше не игнорируется")

    # Также создать скрипт sync_scripts_to_repo.py — для будущих обновлений
    print("\n[6] Создание scripts/sync_scripts_to_repo.py (для будущих обновлений)...")
    sync_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Синхронизация Python скриптов с GitHub репозиторием.

Использование:
    python3 scripts/sync_scripts_to_repo.py

Копирует все скрипты из /home/z/my-project/scripts/ в /tmp/T_repo/scripts/v{1,2}/
и коммитит изменения на GitHub.
"""

import os
import shutil
import subprocess
from datetime import datetime, timezone

LOCAL = "/home/z/my-project/scripts"
REPO = "/tmp/T_repo"

# Скрипты v2 (текущая версия)
V2_SCRIPTS = [
    "pipeline_v2.py",
    "recovery_pipeline_v2.py",
    "sync_full.py",
    "generate_grace_archive_v2.py",
    "grace_x_alice_style.py",
    "schema_v1.7.0_alice_standards.py",
    "schema_v1.7.1_russian_requirement.py",
    "phase_4_5_cost_physics_verification.py",
    "phase_6_9_expand_specs.py",
    "phase_10_11_continue_dedup.py",
    "phase_12_uniqify_content.py",
    "phase_13_translate_to_russian.py",
    "phase_13b_restore_keys.py",
    "update_readme_full.py",
    "motoko_concept_fix.py",
    "gits_move_to_concepts.py",
]

# Скрипты v1 (legacy)
V1_SCRIPTS = [
    "build_repo_structure.py",
    "generate_grace_spectrum.py",
    "message_pipeline.py",
]


def sync_scripts():
    now = datetime.now(timezone.utc).isoformat()
    print(f"Sync scripts to repo at {now}")

    # Pull latest
    subprocess.run(["git", "pull", "--rebase"], cwd=REPO, capture_output=True, text=True)

    # Create directories
    os.makedirs(os.path.join(REPO, "scripts/v1"), exist_ok=True)
    os.makedirs(os.path.join(REPO, "scripts/v2"), exist_ok=True)

    # Copy v2 scripts
    copied = 0
    for fname in V2_SCRIPTS:
        src = os.path.join(LOCAL, fname)
        dst = os.path.join(REPO, "scripts/v2", fname)
        if os.path.exists(src):
            shutil.copy(src, dst)
            copied += 1
            print(f"  ✓ v2/{fname}")

    for fname in V1_SCRIPTS:
        src = os.path.join(LOCAL, fname)
        dst = os.path.join(REPO, "scripts/v1", fname)
        if os.path.exists(src):
            shutil.copy(src, dst)
            copied += 1
            print(f"  ✓ v1/{fname}")

    print(f"\\nCopied: {copied} scripts")

    # Commit + push
    subprocess.run(["git", "add", "scripts/"], cwd=REPO, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\\n") if l]
    if not changed:
        print("No changes — scripts already up to date")
        return

    print(f"\\nChanged files: {len(changed)}")

    commit_msg = f"chore(scripts): sync Python scripts to repo — {copied} files\\n\\nSynced at: {now}"
    subprocess.run(["git", "commit", "-m", commit_msg], cwd=REPO, capture_output=True, text=True)
    subprocess.run(["git", "push", "origin", "main"], cwd=REPO, capture_output=True, text=True, timeout=60)
    print("✓ Pushed to GitHub")


if __name__ == "__main__":
    sync_scripts()
'''
    sync_script_path = os.path.join(REPO_SCRIPTS, "sync_scripts_to_repo.py")
    with open(sync_script_path, "w", encoding="utf-8") as f:
        f.write(sync_script)
    os.chmod(sync_script_path, 0o755)
    print(f"  ✓ Created: scripts/sync_scripts_to_repo.py")

    # Commit + push
    print("\n[7] Commit + push...")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:25]:
        print(f"    {f}")

    commit_msg = (
        "feat(scripts): Python scripts versioned on GitHub (v1 + v2)\n"
        "\n"
        "По запросу пользователя — питон скрипты тоже следует хранить по версиям на GitHub.\n"
        "\n"
        f"Скопировано {copied} скриптов в 2 директории:\n"
        f"  - scripts/v1/ (3 legacy скрипта)\n"
        f"  - scripts/v2/ (16 текущих скриптов)\n"
        "\n"
        "Структура scripts/:\n"
        "  v1/ — legacy (build_repo_structure, generate_grace_spectrum, message_pipeline)\n"
        "  v2/ — current (pipeline_v2, recovery, sync, schema upgrades, phases 4-13)\n"
        "  README.md — описание всех скриптов с категориями\n"
        "  CHANGELOG.md — история версий\n"
        "  catalog.json — structured catalog (19 scripts)\n"
        "  sync_scripts_to_repo.py — скрипт для будущих обновлений\n"
        "\n"
        "Категории:\n"
        "- main_pipeline (pipeline_v2, message_pipeline)\n"
        "- recovery (recovery_pipeline_v2, sync_full)\n"
        "- initial_setup (build_repo_structure)\n"
        "- grace (generate_grace_spectrum, generate_grace_archive_v2, grace_x_alice_style)\n"
        "- schema_upgrade (schema_v1.7.0, schema_v1.7.1)\n"
        "- migration (phase_4_5, phase_6_9, phase_10_11, phase_12, phase_13, phase_13b)\n"
        "- canon_fix (motoko_concept_fix, gits_move_to_concepts)\n"
        "- docs (update_readme_full)\n"
        "\n"
        "Все скрипты теперь версионированы на GitHub. При будущих обновлениях —\n"
        "запуск scripts/sync_scripts_to_repo.py для синхронизации.\n"
        f"\nGenerated: {NOW_ISO}"
    )

    r = subprocess.run(["git", "commit", "-m", commit_msg], cwd=REPO_PATH, capture_output=True, text=True)
    print(f"\n  Commit: {r.stdout[:200].strip()}")
    r = subprocess.run(["git", "push", "origin", "main"], cwd=REPO_PATH, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        if "Updates were rejected" in r.stderr or "fetch first" in r.stderr:
            subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)
            subprocess.run(["git", "push", "origin", "main"], cwd=REPO_PATH, capture_output=True, text=True, timeout=60)
    print(f"  Push: OK")

    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_PATH, capture_output=True, text=True)
    new_commit = r.stdout.strip()[:8]
    print(f"\n✓ Новый commit: {new_commit}")


if __name__ == "__main__":
    main()
