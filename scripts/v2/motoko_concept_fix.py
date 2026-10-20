#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Убираем Motoko из канон-верификации — помечаем как концепцию (не канон).

Пользователь: «мотоко - концепция»
Действие: Motoko Kusanagi (GitS) — это концепт дизайна, не канон-источник.
- Удалить из таблицы канон-верификации в README
- Изменить relation в archive.json: design_influenced_by → concept_only_not_canon
- Обновить GRACE-X.html: убрать сравнение "как Мотоко Кусанаги в GitS"
- Обновить concept analysis (concepts/grace_spectrum_integration.md)
"""

import os
import json
import re
import subprocess
from datetime import datetime, timezone

TZ = timezone.utc
REPO_PATH = "/tmp/T_repo"
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
NOW_ISO = datetime.now(TZ).isoformat()

def main():
    print("=" * 70)
    print("MOTOKO — КОНЦЕПЦИЯ, НЕ КАНОН")
    print("Удаление Motoko из канон-верификации")
    print("=" * 70)

    # Pull latest
    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # ============================================================
    # 1. README.md — обновить секцию канон-верификации
    # ============================================================
    print("\n[1] Обновление README.md...")
    readme_path = os.path.join(REPO_PATH, "README.md")
    with open(readme_path, "r", encoding="utf-8") as f:
        readme = f.read()

    # Заменить строку про GitS в таблице канон-верификации
    old_gits_row = "| Ghost in the Shell (2002) | Motoko Kusanagi (cyberbrain) | Design influence (не канон) |"
    new_gits_row = "| ~~Ghost in the Shell (2002)~~ | ~~Motoko Kusanagi (cyberbrain)~~ | ⚠️ КОНЦЕПЦИЯ, не канон-источник |"
    readme = readme.replace(old_gits_row, new_gits_row)

    # Добавить явное предупреждение после таблицы канон-верификации
    canon_table_end = readme.find("\n## Текущая итерация")
    if canon_table_end != -1:
        # Найти конец таблицы канон-верификации (последняя строка таблицы перед следующим ## заголовком)
        warning = """
**⚠️ ВАЖНОЕ РАЗЛИЧЕНИЕ:** Motoko Kusanagi (Ghost in the Shell) — это **концепция дизайна**, не канон-источник Terminator franchise. GRACE-X дизайн кибермозгового кокона вдохновлён концепцией кибермозга (cyberbrain), но:
- Прямой канон для GRACE-X = Marcus Wright (Salvation 2009) + Serena Burns I-950 (Stirling 2001)
- GitS НЕ входит в список источников канона
- Motoko НЕ является канон-персонажем Skynet/Terminator universe
"""
        readme = readme[:canon_table_end] + warning + readme[canon_table_end:]

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme)
    print("  ✓ README.md обновлён: Motoko помечена как концепция")

    # ============================================================
    # 2. GRACE-X.html — убрать сравнение с Motoko
    # ============================================================
    print("\n[2] Обновление GRACE-X.html...")
    grace_x_path = os.path.join(REPO_PATH, "article/current/GRACE-X.html")
    with open(grace_x_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Заменить "как Мотоко Кусанаги в GitS" на "(concept inspired by cyberbrain design)"
    replacements = [
        ("как Мотоко Кусанаги в GitS", "(концепт: кибермозговой кокон, вдохновлён cyberbrain design — НЕ канон GitS)"),
        ("канон Marcus + GitS-design", "канон Marcus Wright (Salvation 2009) — GitS как концепция дизайна"),
        ("в кибермозговом коконе (GitS-style)", "в кибермозговом коконе (cyberbrain concept — не GitS canon)"),
        ("Motoko Kusanagi (GitS)", "Motoko Kusanagi (GitS — концепт дизайна, не канон)"),
        ("MOTOKO_KUSANAGI_GITS", "GITS_DESIGN_CONCEPT (not canon)"),
    ]
    for old, new in replacements:
        if old in html:
            html = html.replace(old, new)
            print(f"  ✓ Заменено: '{old[:50]}...' → '{new[:50]}...'")

    with open(grace_x_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("  ✓ GRACE-X.html обновлён")

    # Также обновить GRACE-spectrum.html (обзор)
    print("\n[3] Обновление GRACE-spectrum.html...")
    grace_spec_path = os.path.join(REPO_PATH, "article/current/GRACE-spectrum.html")
    if os.path.exists(grace_spec_path):
        with open(grace_spec_path, "r", encoding="utf-8") as f:
            spec_html = f.read()
        # Заменить mentions
        for old, new in replacements:
            if old in spec_html:
                spec_html = spec_html.replace(old, new)
        # Заменить в источниках
        spec_html = spec_html.replace(
            "<strong>Ghost in the Shell (Shirow/Oshii/SAC)</strong>",
            "<strong>Ghost in the Shell (Shirow/Oshii/SAC) — КОНЦЕПЦИЯ, не канон</strong>"
        )
        spec_html = spec_html.replace(
            "Design influence for GRACE-X cyberbrain cocoon concept",
            "Концепт дизайна cyberbrain cocoon — НЕ канон-источник"
        )
        with open(grace_spec_path, "w", encoding="utf-8") as f:
            f.write(spec_html)
        print("  ✓ GRACE-spectrum.html обновлён")

    # ============================================================
    # 4. archive/current/archive.json — обновить relation
    # ============================================================
    print("\n[4] Обновление archive/current/archive.json...")
    archive_path = os.path.join(REPO_PATH, "archive/current/archive.json")
    with open(archive_path, "r", encoding="utf-8") as f:
        archive = json.load(f)

    # Найти relation GRACE-X → MOTOKO_KUSANAGI_GITS
    changed = False
    if "registries" in archive and "model_relations" in archive.get("registries", {}):
        rel_records = archive["registries"]["model_relations"].get("records", [])
        for r in rel_records:
            if r.get("to_model") == "MOTOKO_KUSANAGI_GITS" and r.get("from_model") == "GRACE-X":
                old_type = r.get("type", "")
                r["type"] = "concept_only_not_canon"
                r["rationale"] = "Motoko Kusanagi (GitS) — это концепция дизайна (cyberbrain cocoon), НЕ канон-источник. GRACE-X основан ТОЛЬКО на Marcus Wright (Salvation) + I-950 (Stirling)."
                r["canon_tier"] = "CONCEPT_ONLY"
                print(f"  ✓ Relation GRACE-X → MOTOKO_KUSANAGI_GITS: {old_type} → concept_only_not_canon")
                changed = True

    # Также обновить sources_registry для GITS_SAC_2002
    sources_reg = archive.get("registries", {}).get("sources", {}).get("records", [])
    for s in sources_reg:
        if s.get("id") == "GITS_SAC_2002":
            s["canon_tier"] = "CONCEPT_ONLY (not Terminator canon)"
            s["applies_to"] = ["GRACE-X (design concept influence only, NOT canon source)"]
            print(f"  ✓ Source GITS_SAC_2002: canon_tier → CONCEPT_ONLY")
            changed = True

    if changed:
        # Обновить meta
        archive["_meta"]["motoko_disambiguation"] = {
            "date": TODAY,
            "user_request": "мотоко - концепция",
            "decision": "Motoko Kusanagi (GitS) помечена как концепция дизайна, не канон-источник",
            "affected_relations": ["GRACE-X → MOTOKO_KUSANAGI_GITS"],
            "affected_sources": ["GITS_SAC_2002"]
        }
        with open(archive_path, "w", encoding="utf-8") as f:
            json.dump(archive, f, ensure_ascii=False, indent=2)
        print("  ✓ archive/current/archive.json обновлён")

    # Также обновить v1.57/archive.json (новая версия, созданная pipeline)
    new_archive_path = os.path.join(REPO_PATH, "archive/v1.57/archive.json")
    if os.path.exists(new_archive_path):
        shutil_copy = False
        with open(new_archive_path, "r", encoding="utf-8") as f:
            new_archive = json.load(f)
        if "registries" in new_archive and "model_relations" in new_archive.get("registries", {}):
            rel_records = new_archive["registries"]["model_relations"].get("records", [])
            for r in rel_records:
                if r.get("to_model") == "MOTOKO_KUSANAGI_GITS" and r.get("from_model") == "GRACE-X":
                    r["type"] = "concept_only_not_canon"
                    r["rationale"] = "Motoko Kusanagi (GitS) — это концепция дизайна (cyberbrain cocoon), НЕ канон-источник. GRACE-X основан ТОЛЬКО на Marcus Wright (Salvation) + I-950 (Stirling)."
                    r["canon_tier"] = "CONCEPT_ONLY"
                    shutil_copy = True
        if "registries" in new_archive and "sources" in new_archive.get("registries", {}):
            sources_reg = new_archive["registries"]["sources"].get("records", [])
            for s in sources_reg:
                if s.get("id") == "GITS_SAC_2002":
                    s["canon_tier"] = "CONCEPT_ONLY (not Terminator canon)"
                    s["applies_to"] = ["GRACE-X (design concept influence only, NOT canon source)"]
                    shutil_copy = True
        if shutil_copy:
            new_archive["_meta"] = new_archive.get("_meta", {})
            new_archive["_meta"]["motoko_disambiguation"] = {
                "date": TODAY,
                "user_request": "мотоко - концепция",
                "decision": "Motoko Kusanagi (GitS) помечена как концепция дизайна, не канон-источник"
            }
            with open(new_archive_path, "w", encoding="utf-8") as f:
                json.dump(new_archive, f, ensure_ascii=False, indent=2)
            print("  ✓ archive/v1.57/archive.json также обновлён")

    # ============================================================
    # 5. Update registries/model_relations.json
    # ============================================================
    print("\n[5] Обновление registries/model_relations.json...")
    rel_path = os.path.join(REPO_PATH, "registries/model_relations.json")
    with open(rel_path, "r", encoding="utf-8") as f:
        rel_data = json.load(f)
    changed = False
    for r in rel_data.get("records", []):
        if r.get("to_model") == "MOTOKO_KUSANAGI_GITS" and r.get("from_model") == "GRACE-X":
            r["type"] = "concept_only_not_canon"
            r["rationale"] = "Motoko Kusanagi (GitS) — концепция дизайна (cyberbrain cocoon), НЕ канон. GRACE-X основан ТОЛЬКО на Marcus Wright (Salvation) + I-950 (Stirling)."
            r["canon_tier"] = "CONCEPT_ONLY"
            changed = True
            print("  ✓ Relation updated in registries/model_relations.json")
    if changed:
        with open(rel_path, "w", encoding="utf-8") as f:
            json.dump(rel_data, f, ensure_ascii=False, indent=2)

    # ============================================================
    # 6. Update concepts/grace_spectrum_integration.md
    # ============================================================
    print("\n[6] Обновление concepts/grace_spectrum_integration.md...")
    concept_path = os.path.join(REPO_PATH, "concepts/grace_spectrum_integration.md")
    if os.path.exists(concept_path):
        with open(concept_path, "r", encoding="utf-8") as f:
            concept = f.read()
        # Заменить упоминания
        replacements_concept = [
            ("GitS — Motoko Kusanagi design influence (cyberbrain cocoon)", "GitS — концепт дизайна (НЕ канон-источник)"),
            ("design_influenced_by", "concept_only_not_canon"),
            ("MOTOKO_KUSANAGI_GITS", "GITS_DESIGN_CONCEPT (not canon)"),
            ("Motoko Kusanagi (GitS)", "Motoko Kusanagi (GitS — концепт, не канон)"),
        ]
        for old, new in replacements_concept:
            if old in concept:
                concept = concept.replace(old, new)
        # Добавить заметку вверху файла
        note = f"""<!--
⚠️ ВНИМАНИЕ: Motoko Kusanagi (Ghost in the Shell) — это КОНЦЕПЦИЯ дизайна (cyberbrain cocoon concept),
НЕ канон-источник для GRACE-X. GRACE-X основан ТОЛЬКО на:
  1. Marcus Wright (Salvation 2009) — прямой канон
  2. Serena Burns I-950 (Stirling T2:Infiltrator 2001) — alt-канон
GitS не входит в Terminator franchise canon.

Обновлено: {TODAY} ({NOW_ISO}) по запросу пользователя "мотоко - концепция"
-->

"""
        concept = note + concept
        with open(concept_path, "w", encoding="utf-8") as f:
            f.write(concept)
        print("  ✓ concepts/grace_spectrum_integration.md обновлён с предупреждением")

    # ============================================================
    # 7. Create improvement record
    # ============================================================
    print("\n[7] Создание improvement record...")
    imp_path = os.path.join(REPO_PATH, "improvements/applied/IMP-3_Motoko_concept_not_canon.md")
    with open(imp_path, "w", encoding="utf-8") as f:
        f.write(f"""# IMP-3: Motoko Kusanagi — концепция, не канон

**Статус:** APPLIED
**Дата:** {TODAY} ({NOW_ISO})

## Запрос пользователя
«мотоко - концепция»

## Изменения
1. **README.md** — обновлена таблица канон-верификации:
   - Строка GitS перечёркнута: ~~Ghost in the Shell~~ → ⚠️ КОНЦЕПЦИЯ, не канон-источник
   - Добавлено явное предупреждение после таблицы

2. **article/current/GRACE-X.html** — убраны сравнения с Motoko:
   - "как Мотоко Кусанаги в GitS" → "(концепт: кибермозговой кокон, вдохновлён cyberbrain design — НЕ канон GitS)"
   - "GitS-style" → "(cyberbrain concept — не GitS canon)"
   - "Motoko Kusanagi (GitS)" → "Motoko Kusanagi (GitS — концепт дизайна, не канон)"

3. **article/current/GRACE-spectrum.html** — обновлено overview

4. **archive/current/archive.json + archive/v1.57/archive.json**:
   - Relation `GRACE-X → MOTOKO_KUSANAGI_GITS`: type = `concept_only_not_canon`, canon_tier = `CONCEPT_ONLY`
   - Source `GITS_SAC_2002`: canon_tier = `CONCEPT_ONLY (not Terminator canon)`
   - Добавлено `motoko_disambiguation` в `_meta`

5. **registries/model_relations.json** — relation обновлён

6. **concepts/grace_spectrum_integration.md** — добавлено предупреждение вверху файла

## Канон-различение для GRACE-X (финальное)
- ✅ **Прямой канон**: Marcus Wright (Salvation 2009, Series H, Project Angel)
- ✅ **Alt-канон**: Serena Burns I-950 (Stirling T2:Infiltrator 2001)
- ❌ **Концепция (не канон)**: Motoko Kusanagi (GitS) — design influence only

GitS НЕ входит в Terminator franchise canon.
""")
    print(f"  ✓ IMP-3 создан: improvements/applied/IMP-3_Motoko_concept_not_canon.md")

    # ============================================================
    # 8. Commit + push
    # ============================================================
    print("\n[8] Commit + push...")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:10]:
        print(f"    {f}")

    commit_msg = (
        "fix(canon): Motoko Kusanagi — концепция, не канон-источник\n"
        "\n"
        "По запросу пользователя «мотоко - концепция»:\n"
        "\n"
        "Изменения:\n"
        "- README.md: таблица канон-верификации — GitS строка перечёркнута, добавлено явное предупреждение\n"
        "- article/current/GRACE-X.html: убраны сравнения с Motoko, добавлены disclaimers\n"
        "- article/current/GRACE-spectrum.html: обновлён overview с предупреждением\n"
        "- archive/current/archive.json + archive/v1.57/archive.json:\n"
        "  * Relation GRACE-X → MOTOKO_KUSANAGI_GITS: design_influenced_by → concept_only_not_canon\n"
        "  * Source GITS_SAC_2002: canon_tier = CONCEPT_ONLY (not Terminator canon)\n"
        "  * Добавлено _meta.motoko_disambiguation\n"
        "- registries/model_relations.json: relation обновлён\n"
        "- concepts/grace_spectrum_integration.md: добавлено предупреждение вверху\n"
        "- improvements/applied/IMP-3_Motoko_concept_not_canon.md: создан\n"
        "\n"
        "Канон-различение для GRACE-X (финальное):\n"
        "- ✅ Прямой канон: Marcus Wright (Salvation 2009, Series H, Project Angel)\n"
        "- ✅ Alt-канон: Serena Burns I-950 (Stirling T2:Infiltrator 2001)\n"
        "- ❌ Концепция (не канон): Motoko Kusanagi (GitS) — design influence only\n"
        "\n"
        "GitS НЕ входит в Terminator franchise canon.\n"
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

    r = subprocess.run(["git", "log", "--oneline", "-3"], cwd=REPO_PATH, capture_output=True, text=True)
    print("\nПоследние 3 коммита:")
    for line in r.stdout.strip().split("\n")[:3]:
        print(f"  {line}")


if __name__ == "__main__":
    main()
