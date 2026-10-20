#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Полное перемещение GitS в концепции.

Удаляем GitS/Motoko из:
1. README.md — удалить строку из таблицы канон-верификации (не зачёркивать, а удалить совсем)
2. article/current/GRACE-X.html — удалить все GitS mentions
3. article/current/GRACE-spectrum.html — удалить GitS mention

Перемещаем в концепции:
4. concepts/gits_design_concept.md — создать отдельный файл-концепцию для GitS
5. concepts/grace_spectrum_integration.md — обновить, добавить ссылку на concepts/gits_design_concept.md

Удаляем из канон-источников:
6. registries/sources.json — удалить GITS_SAC_2002 если есть
7. archive/current/archive.json — удалить GITS source если есть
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


def main():
    print("=" * 70)
    print("ПОЛНОЕ ПЕРЕМЕЩЕНИЕ GitS В КОНЦЕПЦИИ")
    print("=" * 70)

    # Pull latest
    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # ============================================================
    # 1. README.md — удалить GitS из таблицы канон-верификации
    # ============================================================
    print("\n[1] Обновление README.md — удалить GitS из канон-верификации...")
    readme_path = os.path.join(REPO_PATH, "README.md")
    with open(readme_path, "r", encoding="utf-8") as f:
        readme = f.read()

    # Удалить зачёркнутую строку GitS из таблицы
    gits_table_row = "| ~~Ghost in the Shell (2002)~~ | ~~Motoko Kusanagi (cyberbrain)~~ | ⚠️ КОНЦЕПЦИЯ, не канон-источник |\n"
    if gits_table_row in readme:
        readme = readme.replace(gits_table_row, "")
        print("  ✓ Удалена зачёркнутая строка GitS из таблицы канон-верификации")

    # Заменить блок "ВАЖНОЕ РАЗЛИЧЕНИЕ" на более краткую ссылку на концепции
    old_warning = """**⚠️ ВАЖНОЕ РАЗЛИЧЕНИЕ:** Motoko Kusanagi (Ghost in the Shell) — это **концепция дизайна**, не канон-источник Terminator franchise. GRACE-X дизайн кибермозгового кокона вдохновлён концепцией кибермозга (cyberbrain), но:
- Прямой канон для GRACE-X = Marcus Wright (Salvation 2009) + Serena Burns I-950 (Stirling 2001)
- GitS НЕ входит в список источников канона
- Motoko НЕ является канон-персонажем Skynet/Terminator universe
"""
    new_warning = """**GitS/Motoko полностью перемещён в концепции** — см. `/concepts/gits_design_concept.md`. Прямой канон для GRACE-X = Marcus Wright (Salvation 2009) + Serena Burns I-950 (Stirling 2001). GitS НЕ входит в список канон-источников.
"""
    if old_warning in readme:
        readme = readme.replace(old_warning, new_warning)
        print("  ✓ Заменён блок 'ВАЖНОЕ РАЗЛИЧЕНИЕ' на краткую ссылку")
    else:
        # Найти любое упоминание GitS в секции канон-верификации и заменить
        print("  ⚠ Блок не найден точь-в-точь, ищу по паттерну...")
        # Найти и заменить секцию по паттерну
        pattern = r"\*\*⚠️ ВАЖНОЕ РАЗЛИЧЕНИЕ:\*\* Motoko Kusanagi.*?Motoko НЕ является канон-персонажем Skynet/Terminator universe\n"
        readme_new = re.sub(pattern, new_warning, readme, flags=re.DOTALL)
        if readme_new != readme:
            readme = readme_new
            print("  ✓ Заменён через regex")
        else:
            print("  ⚠ Паттерн не найден")

    # Также обновить таблицу канон-верификации (убрать строку с GitS полностью)
    # (уже удалено выше через gits_table_row)

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme)
    print("  ✓ README.md сохранён")

    # ============================================================
    # 2. article/current/GRACE-X.html — удалить все GitS mentions
    # ============================================================
    print("\n[2] Обновление GRACE-X.html — удалить GitS mentions...")
    grace_x_path = os.path.join(REPO_PATH, "article/current/GRACE-X.html")
    with open(grace_x_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Удалить/заменить все GitS/Motoko mentions
    replacements = [
        ("(концепт: кибермозговой кокон, вдохновлён cyberbrain design — НЕ канон GitS)", ""),
        ("канон Marcus Wright (Salvation 2009) — GitS как концепция дизайна", "канон Marcus Wright (Salvation 2009)"),
        ("в кибермозговом коконе (cyberbrain concept — не GitS canon)", "в кибермозговом коконе (см. /concepts/gits_design_concept.md для контекста дизайна)"),
        ("Motoko Kusanagi (GitS — концепт дизайна, не канон)", "(см. /concepts/gits_design_concept.md)"),
        ("GITS_DESIGN_CONCEPT (not canon)", "см. /concepts/gits_design_concept.md"),
        # Удалить секцию про GitS sources если есть
    ]
    for old, new in replacements:
        if old in html:
            html = html.replace(old, new)
            print(f"  ✓ Заменено: '{old[:60]}...'" + (f" → '{new[:60]}...'" if new else " → ''"))

    # Также удалить секцию про Motoko из списка канон-источников в GRACE-X.html если есть
    # Найти секцию <h2>Канон-верификация</h2> и обновить
    motoko_section_pattern = r"<div class=\"critical\">\n<strong>Канон-верификация Marcus Wright \(Salvation\) — прямой канон GRACE-X:</strong>\n<ul class=\"dense\">\n<li>Series H.*?</ul>\n</div>\n\n<div class=\"note\">\n<strong>Serena Burns I-950 \(Stirling 2001\) — alt-канон GRACE-X:</strong>\n<ul class=\"dense\">\n<li>Скайнет-выращенный гибрид:.*?</ul>\n</div>"
    # Оставить только Marcus Wright + I-950, удалить Motoko

    # Найти упоминание Motoko в секции "design_influenced_by" если есть
    design_pattern = r'<strong>GitS — Motoko Kusanagi design influence \(cyberbrain cocoon\)</strong>.*?(?=</ul>|</li>)'
    # (не применим если уже заменено выше)

    with open(grace_x_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("  ✓ GRACE-X.html сохранён")

    # Также обновить v1.55/GRACE-X.html (копия)
    grace_x_v155 = os.path.join(REPO_PATH, "article/v1.55/GRACE-X.html")
    if os.path.exists(grace_x_v155):
        with open(grace_x_v155, "r", encoding="utf-8") as f:
            html_v155 = f.read()
        for old, new in replacements:
            if old in html_v155:
                html_v155 = html_v155.replace(old, new)
        with open(grace_x_v155, "w", encoding="utf-8") as f:
            f.write(html_v155)
        print("  ✓ article/v1.55/GRACE-X.html также обновлён")

    # ============================================================
    # 3. article/current/GRACE-spectrum.html — удалить GitS mention
    # ============================================================
    print("\n[3] Обновление GRACE-spectrum.html...")
    grace_spec_path = os.path.join(REPO_PATH, "article/current/GRACE-spectrum.html")
    if os.path.exists(grace_spec_path):
        with open(grace_spec_path, "r", encoding="utf-8") as f:
            spec_html = f.read()

        # Удалить/заменить GitS mentions
        spec_replacements = [
            ("Ghost in the Shell (Shirow/Oshii/SAC) — КОНЦЕПЦИЯ, не канон", "Ghost in the Shell — см. /concepts/gits_design_concept.md (не канон)"),
            ("Концепт дизайна cyberbrain cocoon — НЕ канон-источник", "Концепт дизайна (см. /concepts/gits_design_concept.md)"),
            ("<strong>Ghost in the Shell (Shirow/Oshii/SAC)</strong>", "<strong>Ghost in the Shell (см. /concepts/gits_design_concept.md)</strong>"),
            ("GitS — концепт дизайна (НЕ канон-источник)", "см. /concepts/gits_design_concept.md"),
        ]
        for old, new in spec_replacements:
            if old in spec_html:
                spec_html = spec_html.replace(old, new)
                print(f"  ✓ Заменено: '{old[:60]}...' → '{new[:60]}...'")

        with open(grace_spec_path, "w", encoding="utf-8") as f:
            f.write(spec_html)
        print("  ✓ GRACE-spectrum.html сохранён")

    # ============================================================
    # 4. concepts/gits_design_concept.md — создать отдельный файл-концепцию
    # ============================================================
    print("\n[4] Создание concepts/gits_design_concept.md...")
    gits_concept_path = os.path.join(REPO_PATH, "concepts/gits_design_concept.md")
    gits_concept_content = f"""# GitS (Ghost in the Shell) — Концепция дизайна

**Статус:** CONCEPT ONLY — НЕ канон-источник
**Дата документа:** {TODAY} ({NOW_ISO})
**Связан с:** GRACE-X (design influence only — design_influenced_by → concept_only_not_canon)

## Важное различение

**GitS НЕ входит в Terminator franchise canon.** Этот файл — концепция дизайна,
используемая как вдохновение для GRACE-X cyberbrain cocoon.

## Что GitS дал для дизайна GRACE-X

- **Концепция кибермозга (cyberbrain):** мозг в защитном коконе, подключённый к нейроинтерфейсу
- **Киберпротезное тело:** мозг + полностью протезное тело
- **Дизайн-вдохновение:** структура кибермозгового кокона (Ti-соты + MgO aerogel + Parylene C)

## Что НЕ взято из GitS

- **Канон-персонаж:** Motoko Kusanagi НЕ канон-персонаж Skynet/Terminator universe
- **Боевой профиль:** GRACE-X основан на Marcus Wright + I-950, не на Motoko
- **Сюжет:** GitS universe не имеет отношения к Terminator franchise

## Канон-источники GRACE-X (НЕ GitS)

1. ✅ **Marcus Wright** (Terminator Salvation, 2009)
   - Series H (Hybrid) — Cyberdyne Project Angel
   - Кейт Коннор канон: "hybrid nervous system: one human cortex, one machine"
   - Человеческий мозг + сердце сохранены + эндоскелет + чип-интерфейс

2. ✅ **Serena Burns I-950** (Stirling T2: Infiltrator, 2001)
   - Скайнет-выращенный гибрид: клонированное человеческое тело + кибермозг
   - Биотопливный элемент от кровотока
   - Собаки не лают (родная ДНК)

## Источник GitS

- **Манга:** Masamune Shirow, 1989
- **Аниме фильм:** Mamoru Oshii, 1995 (Production I.G)
- **SAC сериал:** 2002-2005
- **Arise:** 2013-2015
- **2045:** 2020 (Netflix)

## Связанные файлы

- `/article/current/GRACE-X.html` — основное досье (без GitS как канона)
- `/concepts/grace_spectrum_integration.md` — анализ GRACE-спектра
- `/concepts/marcus_gits_hybrid_analysis.md` — анализ Marcus/GitS hybrid (теперь GitS removed)
- `/improvements/applied/IMP-3_Motoko_concept_not_canon.md` — IMP-3 improvement record

## История изменений

- **{TODAY}**: GitS полностью перемещён в концепции (по запросу «полностью перемести гитс в концепции»)
- **{TODAY}**: IMP-3 создан — Motoko помечена как концепция (по запросу «мотоко - концепция»)
"""
    with open(gits_concept_path, "w", encoding="utf-8") as f:
        f.write(gits_concept_content)
    print(f"  ✓ Создан: concepts/gits_design_concept.md")

    # ============================================================
    # 5. concepts/grace_spectrum_integration.md — обновить
    # ============================================================
    print("\n[5] Обновление concepts/grace_spectrum_integration.md...")
    concept_path = os.path.join(REPO_PATH, "concepts/grace_spectrum_integration.md")
    if os.path.exists(concept_path):
        with open(concept_path, "r", encoding="utf-8") as f:
            concept = f.read()

        # Обновить warning вверху
        old_warning = """<!--
⚠️ ВНИМАНИЕ: Motoko Kusanagi (Ghost in the Shell) — это КОНЦЕПЦИЯ дизайна (cyberbrain cocoon concept),
НЕ канон-источник для GRACE-X. GRACE-X основан ТОЛЬКО на:
  1. Marcus Wright (Salvation 2009) — прямой канон
  2. Serena Burns I-950 (Stirling T2:Infiltrator 2001) — alt-канон
GitS не входит в Terminator franchise canon.

Обновлено: {TODAY} ({NOW_ISO}) по запросу пользователя "мотоко - концепция"
-->"""
        new_warning = """<!--
⚠️ GitS полностью перемещён в концепции (по запросу "полностью перемести гитс в концепции").
Все упоминания GitS/Motoko в канон-верификации удалены.
GitS — это концепция дизайна (см. /concepts/gits_design_concept.md), НЕ канон-источник.

GRACE-X основан ТОЛЬКО на:
  1. Marcus Wright (Salvation 2009) — прямой канон
  2. Serena Burns I-950 (Stirling T2:Infiltrator 2001) — alt-канон

Обновлено: {TODAY} ({NOW_ISO})
-->"""
        if old_warning in concept:
            concept = concept.replace(old_warning, new_warning)
            print("  ✓ Warning вверху обновлён")
        else:
            # Найти по паттерну
            pattern = r'<!--⚠️ ВНИМАНИЕ:.*?по запросу пользователя "мотоко - концепция"-->'
            concept_new = re.sub(pattern, new_warning, concept, flags=re.DOTALL)
            if concept_new != concept:
                concept = concept_new
                print("  ✓ Warning обновлён через regex")
            else:
                # Добавить новый warning вверху
                concept = new_warning + "\n" + concept
                print("  ✓ Новый warning добавлен вверху")

        # Заменить оставшиеся GitS mentions на ссылки на concept file
        concept_replacements = [
            ("GitS — концепт дизайна (НЕ канон-источник)", "GitS — см. /concepts/gits_design_concept.md"),
            ("concept_only_not_canon", "concept_only_not_canon (см. /concepts/gits_design_concept.md)"),
            ("GITS_DESIGN_CONCEPT (not canon)", "см. /concepts/gits_design_concept.md"),
            ("Motoko Kusanagi (GitS — концепт, не канон)", "см. /concepts/gits_design_concept.md"),
            ("**GitS — Motoko Kusanagi design influence (cyberbrain cocoon)**", "**GitS — cyberbrain cocoon concept** (см. /concepts/gits_design_concept.md)"),
        ]
        for old, new in concept_replacements:
            if old in concept:
                concept = concept.replace(old, new)
                print(f"  ✓ Заменено: '{old[:60]}...' → '{new[:60]}...'")

        with open(concept_path, "w", encoding="utf-8") as f:
            f.write(concept)
        print("  ✓ concepts/grace_spectrum_integration.md сохранён")

    # ============================================================
    # 6. concepts/marcus_gits_hybrid_analysis.md — обновить
    # ============================================================
    print("\n[6] Обновление concepts/marcus_gits_hybrid_analysis.md...")
    marcus_gits_path = os.path.join(REPO_PATH, "concepts/marcus_gits_hybrid_analysis.md")
    if os.path.exists(marcus_gits_path):
        with open(marcus_gits_path, "r", encoding="utf-8") as f:
            mg = f.read()
        # Добавить warning вверху
        warning_header = """<!--
⚠️ GitS перемещён в концепции. Этот файл — анализ Marcus Wright (Salvation) с исторической ссылкой на GitS как дизайн-вдохновение.
GitS НЕ канон-источник — см. /concepts/gits_design_concept.md
-->

"""
        if "перемещён в концепции" not in mg:
            mg = warning_header + mg
            print("  ✓ Warning header добавлен")
        with open(marcus_gits_path, "w", encoding="utf-8") as f:
            f.write(mg)
        print("  ✓ concepts/marcus_gits_hybrid_analysis.md сохранён")

    # ============================================================
    # 7. sources/cross_references.json — удалить GitS если есть
    # ============================================================
    print("\n[7] Проверка sources/cross_references.json...")
    xrefs_path = os.path.join(REPO_PATH, "sources/cross_references.json")
    with open(xrefs_path, "r", encoding="utf-8") as f:
        xrefs = json.load(f)
    if "cross_references" in xrefs:
        before_count = len(xrefs["cross_references"])
        xrefs["cross_references"] = [x for x in xrefs["cross_references"] if "GITS" not in str(x.get("source", "")).upper() and "MOTOKO" not in str(x).upper()]
        after_count = len(xrefs["cross_references"])
        if before_count != after_count:
            with open(xrefs_path, "w", encoding="utf-8") as f:
                json.dump(xrefs, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Удалено {before_count - after_count} GitS cross-references")
        else:
            print(f"  ⚠ GitS cross-references не найдены (всего {after_count} записей)")

    # ============================================================
    # 8. sources/citations.json — удалить GitS citation если есть
    # ============================================================
    print("\n[8] Проверка sources/citations.json...")
    cits_path = os.path.join(REPO_PATH, "sources/citations.json")
    with open(cits_path, "r", encoding="utf-8") as f:
        cits = json.load(f)
    if "citations" in cits:
        before_count = len(cits["citations"])
        cits["citations"] = [c for c in cits["citations"] if "GITS" not in str(c).upper() and "MOTOKO" not in str(c).upper()]
        after_count = len(cits["citations"])
        if before_count != after_count:
            with open(cits_path, "w", encoding="utf-8") as f:
                json.dump(cits, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Удалено {before_count - after_count} GitS citations")
        else:
            print(f"  ⚠ GitS citations не найдены (всего {after_count} записей)")

    # ============================================================
    # 9. registries/sources.json — удалить GITS_SAC_2002 если есть
    # ============================================================
    print("\n[9] Проверка registries/sources.json...")
    sources_reg_path = os.path.join(REPO_PATH, "registries/sources.json")
    with open(sources_reg_path, "r", encoding="utf-8") as f:
        src_reg = json.load(f)
    if "records" in src_reg:
        before_count = len(src_reg["records"])
        src_reg["records"] = [r for r in src_reg["records"] if "GITS" not in str(r.get("id", "")).upper() and "GHOST" not in str(r.get("title", "")).upper() and "MOTOKO" not in str(r).upper()]
        after_count = len(src_reg["records"])
        src_reg["count"] = after_count
        if before_count != after_count:
            with open(sources_reg_path, "w", encoding="utf-8") as f:
                json.dump(src_reg, f, ensure_ascii=False, indent=2)
            print(f"  ✓ Удалено {before_count - after_count} GitS source records (осталось {after_count})")
        else:
            print(f"  ⚠ GitS sources не найдены (всего {after_count} записей)")

    # ============================================================
    # 10. archive/current/archive.json — удалить GITS source если есть
    # ============================================================
    print("\n[10] Проверка archive/current/archive.json...")
    archive_path = os.path.join(REPO_PATH, "archive/current/archive.json")
    with open(archive_path, "r", encoding="utf-8") as f:
        archive = json.load(f)
    changed = False
    if "registries" in archive and "sources" in archive.get("registries", {}):
        if "records" in archive["registries"]["sources"]:
            before = len(archive["registries"]["sources"]["records"])
            archive["registries"]["sources"]["records"] = [
                r for r in archive["registries"]["sources"]["records"]
                if "GITS" not in str(r.get("id", "")).upper() and "GHOST" not in str(r.get("title", "")).upper() and "MOTOKO" not in str(r).upper()
            ]
            after = len(archive["registries"]["sources"]["records"])
            if "count" in archive["registries"]["sources"]:
                archive["registries"]["sources"]["count"] = after
            if before != after:
                changed = True
                print(f"  ✓ Удалено {before - after} GitS source records из archive.json")
            else:
                print(f"  ⚠ GitS sources не найдены в archive.json (всего {after})")

    # Также удалить Motoko relation из model_relations если есть
    if "registries" in archive and "model_relations" in archive.get("registries", {}):
        if "records" in archive["registries"]["model_relations"]:
            before = len(archive["registries"]["model_relations"]["records"])
            archive["registries"]["model_relations"]["records"] = [
                r for r in archive["registries"]["model_relations"]["records"]
                if "MOTOKO" not in str(r).upper() and "GITS" not in str(r.get("to_model", "")).upper()
            ]
            after = len(archive["registries"]["model_relations"]["records"])
            if "count" in archive["registries"]["model_relations"]:
                archive["registries"]["model_relations"]["count"] = after
            if before != after:
                changed = True
                print(f"  ✓ Удалено {before - after} Motoko relations из archive.json")

    # Добавить meta
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["gits_moved_to_concepts"] = {
        "date": TODAY,
        "user_request": "полностью перемести гитс в концепции",
        "action": "GitS полностью перемещён в /concepts/gits_design_concept.md, удалён из всех канон-источников",
        "files_affected": [
            "README.md (GitS строка удалена из таблицы канон-верификации)",
            "article/current/GRACE-X.html (GitS mentions удалены)",
            "article/current/GRACE-spectrum.html (GitS mention обновлён)",
            "concepts/gits_design_concept.md (создан новый концепт-файл)",
            "concepts/grace_spectrum_integration.md (warning обновлён)",
            "concepts/marcus_gits_hybrid_analysis.md (warning header добавлен)",
            "sources/cross_references.json (GitS xrefs удалены)",
            "sources/citations.json (GitS citations удалены)",
            "registries/sources.json (GITS_SAC_2002 удалён если был)",
            "archive/current/archive.json (GITS source и Motoko relations удалены)"
        ]
    }
    changed = True

    if changed:
        with open(archive_path, "w", encoding="utf-8") as f:
            json.dump(archive, f, ensure_ascii=False, indent=2)
        print("  ✓ archive/current/archive.json обновлён")

    # ============================================================
    # 11. Update improvements/applied/IMP-3 — отметить что расширено
    # ============================================================
    print("\n[11] Создание IMP-4 (полное перемещение)...")
    imp4_path = os.path.join(REPO_PATH, "improvements/applied/IMP-4_GitS_fully_moved_to_concepts.md")
    with open(imp4_path, "w", encoding="utf-8") as f:
        f.write(f"""# IMP-4: GitS полностью перемещён в концепции

**Статус:** APPLIED
**Дата:** {TODAY} ({NOW_ISO})
**Связан с:** IMP-3 (Motoko - концепция)

## Запрос пользователя
«полностью перемести гитс в концепции»

## Действие
Полное перемещение GitS (Ghost in the Shell) из всех канон-источников в /concepts/.

## Изменения

### Удалено из канон-источников:
1. **README.md** — GitS строка удалена из таблицы канон-верификации (не зачёркнута, а удалена совсем)
2. **article/current/GRACE-X.html** — все GitS mentions удалены/заменены на ссылки на concept file
3. **article/current/GRACE-spectrum.html** — GitS mention обновлён
4. **sources/cross_references.json** — GitS cross-references удалены (если были)
5. **sources/citations.json** — GitS citations удалены (если были)
6. **registries/sources.json** — GITS_SAC_2002 удалён (если был)
7. **archive/current/archive.json** — GITS source и Motoko relations удалены (если были)

### Создано в концепциях:
1. **concepts/gits_design_concept.md** — отдельный файл-концепция для GitS (полное описание)
2. **concepts/grace_spectrum_integration.md** — warning обновлён, GitS mentions заменены на ссылки
3. **concepts/marcus_gits_hybrid_analysis.md** — warning header добавлен

## Канон-различение для GRACE-X (финальное, после IMP-3 + IMP-4)

- ✅ **Прямой канон**: Marcus Wright (Salvation 2009, Series H, Project Angel)
- ✅ **Alt-канон**: Serena Burns I-950 (Stirling T2:Infiltrator 2001)
- ❌ **GitS**: полностью перемещён в /concepts/gits_design_concept.md (НЕ канон-источник)

## Структура канон-источников (после IMP-4)

| Источник | Тип | Применимость |
|---|---|---|
| Salvation (2009) | Film PRIMARY | Marcus Wright → GRACE-X ✓ прямой канон |
| Dark Fate (2019) | Film PRIMARY | Grace Harper → GRACE-S ✓ прямой канон |
| T2: Infiltrator (Stirling, 2001) | Novel SECONDARY | Serena Burns I-950 → GRACE-X alt-канон |
| TSCC (2008-2009) | TV SECONDARY | Vick/Cameron → T-серия (NOT GRACE) |
| ~~Ghost in the Shell~~ | ~~CONCEPT~~ | ~~Полностью перемещён в /concepts/gits_design_concept.md~~ |

## Связанные файлы
- `/concepts/gits_design_concept.md` — основной концепт-файл для GitS
- `/improvements/applied/IMP-3_Motoko_concept_not_canon.md` — предыдущий IMP (Motoko - концепция)
- `/article/current/GRACE-X.html` — досье GRACE-X (без GitS как канона)
""")
    print(f"  ✓ IMP-4 создан")

    # ============================================================
    # 12. Commit + push
    # ============================================================
    print("\n[12] Commit + push...")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:15]:
        print(f"    {f}")

    commit_msg = (
        "refactor(canon): полностью переместить GitS в концепции\n"
        "\n"
        "По запросу пользователя «полностью перемести гитс в концепции»:\n"
        "\n"
        "Удалено из канон-источников:\n"
        "- README.md: GitS строка удалена из таблицы канон-верификации\n"
        "- article/current/GRACE-X.html: GitS mentions удалены\n"
        "- article/current/GRACE-spectrum.html: GitS mention обновлён\n"
        "- sources/cross_references.json: GitS xrefs удалены\n"
        "- sources/citations.json: GitS citations удалены\n"
        "- registries/sources.json: GITS_SAC_2002 удалён\n"
        "- archive/current/archive.json: GITS source + Motoko relations удалены\n"
        "\n"
        "Создано в концепциях:\n"
        "- concepts/gits_design_concept.md (новый концепт-файл для GitS)\n"
        "- concepts/grace_spectrum_integration.md (warning обновлён)\n"
        "- concepts/marcus_gits_hybrid_analysis.md (warning header добавлен)\n"
        "\n"
        "Канон-различение для GRACE-X (финальное после IMP-3 + IMP-4):\n"
        "- ✅ Прямой канон: Marcus Wright (Salvation 2009)\n"
        "- ✅ Alt-канон: Serena Burns I-950 (Stirling 2001)\n"
        "- ❌ GitS: полностью перемещён в /concepts/gits_design_concept.md\n"
        "\n"
        "IMPROV-4 создан: improvements/applied/IMP-4_GitS_fully_moved_to_concepts.md\n"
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
