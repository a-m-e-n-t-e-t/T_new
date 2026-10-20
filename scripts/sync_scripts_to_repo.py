#!/usr/bin/env python3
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

    print(f"\nCopied: {copied} scripts")

    # Commit + push
    subprocess.run(["git", "add", "scripts/"], cwd=REPO, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    if not changed:
        print("No changes — scripts already up to date")
        return

    print(f"\nChanged files: {len(changed)}")

    commit_msg = f"chore(scripts): sync Python scripts to repo — {copied} files\n\nSynced at: {now}"
    subprocess.run(["git", "commit", "-m", commit_msg], cwd=REPO, capture_output=True, text=True)
    subprocess.run(["git", "push", "origin", "main"], cwd=REPO, capture_output=True, text=True, timeout=60)
    print("✓ Pushed to GitHub")


if __name__ == "__main__":
    sync_scripts()
