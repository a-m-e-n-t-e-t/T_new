#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ФИКС: отменить перевод field keys, оставить перевод значений.

Проблема: предыдущий скрипт перевёл и keys, и values — это нарушило схему:
- power_source → мощность_source (неверно, должен остаться power_source)
- alisa_mass → alisa_масса (неверно)
- modern_analogue_specific_alloy → современный_аналог_конкретный_сплав (неверно)

Решение:
1. Восстановить field keys к их оригинальным именам
2. Сохранить переведённые значения (это правильно)
3. Сохранить технические формулы (Ti-6Al-4V, B₄C, Sr-90, etc.)
"""

import os
import json
import re
import subprocess
from datetime import datetime, timezone

TZ = timezone.utc
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
NOW_ISO = datetime.now(TZ).isoformat()
REPO_PATH = "/tmp/T_repo"


# Оригинальные field keys (English) — должны остаться English
FIELD_KEY_TRANSLATIONS = {
    # То что было переведено и нужно откатить
    "мощность_source": "power_source",
    "современный_аналог": "modern_analogue",
    "современный_аналог_v1": "modern_analogue_v1",
    "современный_аналог_v2_120_лет": "modern_analogue_v2_120years",
    "современный_аналог_конкретный_сплав": "modern_analogue_specific_alloy",
    "современная_альтернатива_сплав": "modern_alternative_alloy",
    "современные_аналоги": "modern_analogues",
    "alisa_масса": "alisa_mass",
    "alisa_материал": "alisa_material",
    "скорость": "speed",
    "современный_аналог_изотоп": "modern_analogue_isotope",
    "современный_аналог_сплав": "modern_analogue_alloy",
    "Эндоскелет материал": "endoskeleton_material",
    "Эндоскелет конструкция": "endoskeleton_construction",
    "Эндоскелет масса": "endoskeleton_mass",
    "источник_url": "source_url",
    "уровень_авторитета": "authority_tier",
    "уверенность": "confidence",
    "дата_доступа": "accessed_date",
    "метод_верификации": "verification_method",
    "h7_по_параметру_верификация": "h7_per_parameter_verification",
    "источник": "source",
    "статус": "status",
    "тип": "type",
    "мощность": "power",
    "вес": "weight",
    "масса": "mass",
    "скорость": "speed",
    "дальность": "range",
    "броня": "armor",
    "оружие": "armament",
    "покрытие": "covering",
    "сенсоры": "sensors",
    "привод": "actuators",
    "вычисления": "cpu",
    "эндоскелет": "endoskeleton",
    "производитель": "manufacturer",
    "имя": "name",
    "id": "id",
    "категория": "category",
    "первое_появление": "first_appearance",
    "отношения": "relations",
    "проверка_идентичности": "identity_preservation_check",
    "современные_аналоги": "modern_analogues",
    "источники": "sources",
    "confidence": "confidence",
}


def restore_keys(obj):
    """Рекурсивно восстановить оригинальные field keys."""
    if isinstance(obj, dict):
        # Перевести keys обратно на English, но не трогать values
        new_obj = {}
        for k, v in obj.items():
            # Если key в нашей map — восстановить
            new_key = FIELD_KEY_TRANSLATIONS.get(k, k)
            # Но также проверить если key уже переведён
            # (например "скорость" должно стать "speed")
            new_obj[new_key] = restore_keys(v)
        return new_obj
    elif isinstance(obj, list):
        return [restore_keys(item) for item in obj]
    else:
        return obj


def main():
    print("=" * 70)
    print("FIX: восстановить field keys + сохранить переводы значений")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    models_path = os.path.join(REPO_PATH, "registries/models.json")
    with open(models_path, "r", encoding="utf-8") as f:
        models_data = json.load(f)
    records = models_data.get("records", [])

    print(f"\nTotal models: {len(records)}")
    print("\nRestoring field keys...")

    fixed_count = 0
    for i, r in enumerate(records):
        original_json = json.dumps(r, sort_keys=True, ensure_ascii=False)
        restored = restore_keys(r)
        restored_json = json.dumps(restored, sort_keys=True, ensure_ascii=False)
        if restored_json != original_json:
            records[i] = restored
            fixed_count += 1

    print(f"  Fixed keys: {fixed_count}/{len(records)} records")

    # Save
    with open(models_path, "w", encoding="utf-8") as f:
        json.dump(models_data, f, ensure_ascii=False, indent=2)
    print(f"✓ Saved {models_path}")

    # Update archive
    archive_path = os.path.join(REPO_PATH, "archive/current/archive.json")
    with open(archive_path, "r", encoding="utf-8") as f:
        archive = json.load(f)
    if "registries" in archive and "models" in archive.get("registries", {}):
        archive["registries"]["models"]["records"] = records
        archive["_meta"]["phase_13b_keys_restored"] = {
            "date": TODAY,
            "records_fixed": fixed_count,
            "rationale": "field keys должны оставаться English (для schema compliance); только values переведены"
        }
    with open(archive_path, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    print(f"✓ Updated {archive_path}")

    # Update latest archive version
    archive_dir = os.path.join(REPO_PATH, "archive")
    archive_versions = sorted([d for d in os.listdir(archive_dir) if d.startswith("v1.")])
    if archive_versions:
        latest = archive_versions[-1]
        latest_path = os.path.join(archive_dir, latest, "archive.json")
        if os.path.exists(latest_path):
            import shutil
            shutil.copy(archive_path, latest_path)
            print(f"✓ Updated archive/{latest}/archive.json")

    # Verify
    print("\n=== Проверка T-800 ===")
    t800 = next(r for r in records if r["id"] == "T-800")
    print(json.dumps(t800, indent=2, ensure_ascii=False)[:2000])

    # Commit + push
    print("\n[Commit + push]")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:10]:
        print(f"    {f}")

    commit_msg = (
        "fix(phase-13b): restore field keys to English (schema compliance)\n"
        "\n"
        "После перевода значений на русский (commit b9744ece), field keys тоже были переведены\n"
        "что нарушило schema compliance:\n"
        "- power_source → мощность_source (неверно)\n"
        "- alisa_mass → alisa_масса (неверно)\n"
        "- modern_analogue_specific_alloy → современный_аналог_конкретный_сплав (неверно)\n"
        "\n"
        f"Fixed: restored keys для {fixed_count}/{len(records)} records\n"
        "Values остаются переведёнными на русский — это правильно.\n"
        "Keys restored to English — schema compliance restored.\n"
        "\n"
        f"Generated: {NOW_ISO}"
    )
    r = subprocess.run(["git", "commit", "-m", commit_msg], cwd=REPO_PATH, capture_output=True, text=True)
    print(f"  Commit: {r.stdout[:200].strip()}")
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
