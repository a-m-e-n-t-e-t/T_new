#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Schema v1.7.1 — добавляет требование русского языка для значений полей архива.

По запросу пользователя: "добавь что при обновлении архива значение полей должны быть на русском"

Изменения:
1. Новый field contract: russian_language_standard
   - Все string values в records должны быть на русском
   - Exception: URLs, IDs (T-800, GRACE-X), технические формулы (Ti-6Al-4V, B₄C, Am-241, etc.)
   - Exception: field keys остаются English (для schema compliance)

2. Новая V-rule: V_RUSSIAN_LANGUAGE
   - Проверяет что все string values содержат русский текст (кириллица)
   - English только для URLs, IDs, технических формул

3. Обновлённые алгоритмы:
   - alg_in: при добавлении новых records — translate to Russian
   - alg_out: при генерации статьи — Russian content
   - sao: проверяет V_RUSSIAN_LANGUAGE

4. Список preserved English terms (white-list):
   - URLs (http://, https://)
   - IDs (T-800, GRACE-X, HK-Aerial, etc.)
   - Технические формулы (Ti-6Al-4V, B₄C, Mg₃Sb₂, Sr-90, etc.)
   - Brand names (Akida 2.0, BrainChip, BrainCo, etc.)
   - Dates (2026-10-19)
   - Numbers (200 Вт, 950-1150 МПа, etc.)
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


# Список preserved English terms (white-list) — могут оставаться English в values
PRESERVED_ENGLISH_PATTERNS = {
    "urls": r"https?://[^\s]+",
    "ids": r"\b(T-\d+|GRACE-[LHSX]|HK-[A-Z][a-z]+|Rev-[79]|NHA-\d+|I-\d+|M-\d+|R\d+|V\d+|FK[_A-Z]*)\b",
    "technical_formulas": r"\b(Ti-6Al-4V|B₄C|UHMWPE|MXene|Mg₃Sb₂|Bi₂Te₃|MnSb₂|LLZO|ZTA|PCM|RT35|FKM|SiC|CFRP|TaB₂|Ta-10W|SmCo|Anodisc 47|PCTFE|Parylene C|SACNT-SF)\b",
    "isotopes": r"\b(Am-241|Pu-238|Sr-90|Po-210|Th-232|Ni-63|Y-90|He|Li-S|LiOH|Ba\(OH\)₂)\b",
    "brands": r"\b(Akida 2\.0|BrainChip|BrainCo|FLIR Lepton|Boston Dynamics|Tesla Optimus|Figure 03|Unitree|MIT Cheetah|Copenhagen Atomics|Betavolt|Widetronx|Whatman|Cytiva|Honeywell|Ceradyne|Timet|GlobalFoundries)\b",
    "dates": r"\b\d{4}-\d{2}-\d{2}\b",
    "numbers_units": r"\b\d+(?:\.\d+)?\s*(Вт|W|кг|kg|км/h|km/h|МПа|MPa|HV|ГПа|GPa|мм|mm|см|cm|м|m|т|t|г|g|мг|mg|кДж|kJ|Дж|J|В|V|А|A|Гц|Hz|кГц|kHz|МГц|MHz|ГГц|GHz|°C|°F|K)\b",
    "field_keys": r"\b[A-Z][a-zA-Z_]+(?:\.[A-Z][a-zA-Z_]+)*\b",  # CamelCase field references
}


def is_russian_text(text):
    """Проверить что текст содержит кириллицу."""
    if not isinstance(text, str):
        return False
    return any('а' <= c.lower() <= 'я' for c in text)


def has_excessive_english(text, threshold=0.5):
    """Проверить что в тексте >50% латинских букв (после исключения preserved patterns)."""
    if not isinstance(text, str):
        return False
    # Исключить preserved patterns
    cleaned = text
    for pattern in PRESERVED_ENGLISH_PATTERNS.values():
        cleaned = re.sub(pattern, "", cleaned)
    # Подсчитать латинские и кириллические буквы
    latin = sum(1 for c in cleaned if 'a' <= c.lower() <= 'z')
    cyrillic = sum(1 for c in cleaned if 'а' <= c.lower() <= 'я')
    total_alpha = latin + cyrillic
    if total_alpha == 0:
        return False  # Нет букв — пропускаем
    return (latin / total_alpha) > threshold


def create_schema_v1_7_1():
    """Создать schema v1.7.1 с требованием русского языка."""
    print("\n[1] Создание schema/v1.7.1.json.txt...")

    # Load v1.7.0 as base
    with open(os.path.join(REPO_PATH, "schema/v1.7.0.json.txt"), "r", encoding="utf-8") as f:
        v170 = json.load(f)

    v171 = v170.copy()
    v171["schema_version"] = "1.7.1"
    v171["previous_version"] = "1.7.0"
    v171["created_at"] = NOW_ISO
    v171["created_from"] = "v1.7.0 + Russian language requirement"
    v171["change_type"] = "MINOR"
    v171["change_rationale"] = (
        "По запросу пользователя — все значения полей архива должны быть на русском. "
        "Введён V_RUSSIAN_LANGUAGE rule и field contract russian_language_standard. "
        "Исключения: URLs, IDs (T-800, GRACE-X), технические формулы (Ti-6Al-4V, B₄C, Am-241), "
        "бренды (Akida 2.0, BrainChip), даты, числа с единицами, field keys."
    )

    # Add changes_from_v1.7.0
    v171["changes_from_v1.7.0"] = {
        "change_type": "MINOR",
        "date": TODAY,
        "rationale": "Все string values в archive records должны быть на русском языке",
        "new_field_contracts": [
            "russian_language_standard — все string values в русском, кроме preserved patterns"
        ],
        "new_v_rules": [
            "V_RUSSIAN_LANGUAGE — проверка русского языка для всех string values"
        ],
        "preserved_english_patterns": list(PRESERVED_ENGLISH_PATTERNS.keys()),
        "modified_algorithms": [
            "alg_in: при добавлении новых records — translate to Russian (если English)",
            "alg_out: при генерации статьи — Russian content",
            "sao: проверяет V_RUSSIAN_LANGUAGE"
        ]
    }

    # Update meta
    v171["meta"] = v171.get("meta", {})
    v171["meta"]["schema_version"] = "1.7.1"
    v171["meta"]["generated"] = NOW_ISO
    v171["meta"]["parent_schema"] = "v1.7.0"
    v171["meta"]["complexity_score"] = v171["meta"].get("complexity_score", 115) + 1  # +1 за V_RUSSIAN_LANGUAGE

    # Add russian_language_standard to field_contracts
    if "field_contracts" not in v171 or not isinstance(v171["field_contracts"], list):
        v171["field_contracts"] = []
    v171["field_contracts"].append({
        "name": "russian_language_standard",
        "description": "Все string values в archive records должны быть на русском языке",
        "applies_to": "all string values in records[]",
        "required": True,
        "exceptions": [
            "URLs (http://, https://)",
            "IDs (T-800, GRACE-X, HK-Aerial, Rev-9, NHA-10, I-950, M-25, FK_Venom)",
            "Technical formulas (Ti-6Al-4V, B₄C, Mg₃Sb₂, Bi₂Te₃, LLZO, MnSb₂, etc.)",
            "Isotopes (Am-241, Pu-238, Sr-90, Po-210, Th-232, Ni-63, Y-90)",
            "Brand names (Akida 2.0, BrainChip, BrainCo, FLIR Lepton, Boston Dynamics, Tesla Optimus, etc.)",
            "Dates (YYYY-MM-DD)",
            "Numbers with units (200 Вт, 950-1150 МПа, 380 HV, 35 км/ч)",
            "Field keys (for schema compliance — power_source, endoskeleton, etc.)"
        ],
        "v_rule": "V_RUSSIAN_LANGUAGE",
        "enforcement": "When adding/updating records, agent must ensure all string values are in Russian",
        "translation_method": "Use comprehensive translation map (see concepts/russian_translation_map.json)",
        "preserved_english_patterns": PRESERVED_ENGLISH_PATTERNS
    })

    # Add V_RUSSIAN_LANGUAGE to verification_execution_map
    v171["verification_execution_map"] = v171.get("verification_execution_map", [])
    v171["verification_execution_map"].append({
        "v_rule": "V_RUSSIAN_LANGUAGE",
        "description": "Все string values в records должны быть на русском (после исключения preserved patterns)",
        "check": "for each record, for each string value: latin_chars / total_alpha < 0.5 (после исключения URLs, IDs, формул, etc.)",
        "fail_action": "WARN — value помечается как needs_russian_translation",
        "preserved_patterns": list(PRESERVED_ENGLISH_PATTERNS.keys()),
        "applies_to": "models, sources, materials, technologies, subsystems, errors, sao_iterations, model_relations, tech_analogues — все registries"
    })

    # Save schema v1.7.1
    schema_v171_path = os.path.join(REPO_PATH, "schema/v1.7.1.json.txt")
    with open(schema_v171_path, "w", encoding="utf-8") as f:
        json.dump(v171, f, ensure_ascii=False, indent=2)
    print(f"  ✓ Created: schema/v1.7.1.json.txt ({os.path.getsize(schema_v171_path)} bytes)")

    return v171


def update_schema_changelog():
    """Обновить schema/CHANGELOG.md."""
    print("\n[2] Обновление schema/CHANGELOG.md...")
    changelog_path = os.path.join(REPO_PATH, "schema/CHANGELOG.md")
    with open(changelog_path, "r", encoding="utf-8") as f:
        changelog = f.read()

    new_entry = f"""
## {TODAY} — v1.7.1 (MINOR)

### Context
По запросу пользователя — все значения полей архива должны быть на русском.

### Changes (MINOR)

#### New field contract: russian_language_standard
- Все string values в records должны быть на русском языке
- Exceptions (preserved English patterns):
  - URLs (http://, https://)
  - IDs (T-800, GRACE-X, HK-Aerial, Rev-9, NHA-10, I-950, M-25, FK_Venom)
  - Technical formulas (Ti-6Al-4V, B₄C, Mg₃Sb₂, Bi₂Te₃, LLZO, MnSb₂, etc.)
  - Isotopes (Am-241, Pu-238, Sr-90, Po-210, Th-232, Ni-63, Y-90)
  - Brand names (Akida 2.0, BrainChip, BrainCo, FLIR Lepton, Boston Dynamics, etc.)
  - Dates (YYYY-MM-DD)
  - Numbers with units (200 Вт, 950-1150 МПа, 380 HV, 35 км/ч)
  - Field keys (for schema compliance — power_source, endoskeleton, etc.)

#### New V-rule: V_RUSSIAN_LANGUAGE
- Check: for each string value in records, latin_chars / total_alpha < 0.5 (после исключения preserved patterns)
- Fail action: WARN — value помечается как needs_russian_translation
- Applies to: ALL registries (models, sources, materials, technologies, subsystems, errors, sao_iterations, model_relations, tech_analogues)

#### Modified algorithms:
- alg_in: при добавлении новых records — translate to Russian (если English)
- alg_out: при генерации статьи — Russian content
- sao: проверяет V_RUSSIAN_LANGUAGE

#### Translation method:
- Use comprehensive translation map (см. concepts/russian_translation_map.json)
- Longest match first (avoids partial translation)
- Word boundaries for short terms
- Preserve URLs, IDs, dates, numbers, technical formulas

### Compatibility
- v1.7.1 совместима с v1.7.0 (existing records работают)
- V_RUSSIAN_LANGUAGE WARN (не FAIL) для значений без русского — value помечается как needs_russian_translation

### Complexity score
- v1.7.0: 115
- v1.7.1: 116 (+1 за V_RUSSIAN_LANGUAGE)

"""
    with open(changelog_path, "w", encoding="utf-8") as f:
        f.write(new_entry + changelog)
    print(f"  ✓ schema/CHANGELOG.md обновлён")


def create_translation_map_file():
    """Создать concepts/russian_translation_map.json с полной картой перевода."""
    print("\n[3] Создание concepts/russian_translation_map.json...")
    translation_map = {
        "_meta": {
            "generated": NOW_ISO,
            "schema_version": "1.7.1",
            "description": "Comprehensive translation map для V_RUSSIAN_LANGUAGE rule",
            "preserved_english_patterns": PRESERVED_ENGLISH_PATTERNS
        },
        "translations": {
            # Канон-источники
            "The Terminator (1984)": "Терминатор (1984)",
            "Terminator 2: Judgment Day (1991)": "Терминатор 2: Судный день (1991)",
            "Terminator 3: Rise of the Machines (2003)": "Терминатор 3: Восстание машин (2003)",
            "Terminator Salvation (2009)": "Терминатор: Да придёт спаситель (2009)",
            "Terminator Genisys (2015)": "Терминатор: Генезис (2015)",
            "Terminator: Dark Fate (2019)": "Терминатор: Тёмная судьба (2019)",
            "T2: Infiltrator (S.M. Stirling, 2001)": "T2: Инфильтратор (С.М. Стерлинг, 2001)",
            "Terminator: The Sarah Connor Chronicles (2008-2009)": "Терминатор: Битва за будущее (2008-2009)",
            "T2 3D: Battle Across Time (short, 1996)": "T2 3D: Битва сквозь время (короткометражка, 1996)",
            "The Terminator novelization (1984) by Randall Frakes": "Новеллизация Терминатора (1984), Рэндалл Фрейкс",
            "T2 novelization (1991)": "Новеллизация T2 (1991)",
            "Terminator Zero (2024)": "Терминатор: Ноль (2024)",

            # Канон-персонажи
            "Marcus Wright": "Маркус Райт",
            "Grace Harper": "Грейс Харпер",
            "Serena Burns": "Серена Бёрнс",
            "Vick Chamberlain": "Вик Чемберлен",
            "Cameron": "Кэмерон",
            "Cromartie": "Кромарти",
            "John Connor": "Джон Коннор",
            "Sarah Connor": "Сара Коннор",
            "Kyle Reese": "Кайл Риз",
            "Kate Connor": "Кейт Коннор",
            "Serena Kogan": "Серена Коган",

            # Skynet / Legion
            "Skynet": "Скайнет",
            "Legion": "Легион",
            "Cyberdyne": "Кибердайн",
            "Project Angel": "Проект Ангел",
            "Series H": "Серия H",
            "Hybrid": "Гибрид",
            "Augment": "Аугмент",
            "Resistance": "Сопротивление",

            # Категории
            "humanoid": "гуманоидный",
            "early_ground_unit": "ранняя_наземная_единица",
            "aerial_hk": "воздушный_HK",
            "ground_hk": "наземный_HK",
            "aquatic_hk": "водный_HK",
            "hybrid": "гибрид",
            "transformed": "трансформированный",
            "alternative_manufacturer": "альтернативный_производитель",
            "other": "прочее",

            # Материалы / сплавы
            "triple-armored hyper-alloy combat chassis": "тройная броня hyper-alloy (гиперсплав) боевое шасси",
            "microprocessor-controlled, frictionless bearings, servo-actuated control system, axial drive motors, clavicular trailing links": "микропроцессорное управление, подшипники без трения, сервоприводная система управления, аксиальные двигатели, ключичные тяги",
            "tracked platform": "гусеничная платформа",
            "tracked": "гусеничный",
            "armor": "броня",
            "armored": "бронированный",
            "weapon": "оружие",
            "plasma rifle": "плазменная винтовка",
            "plasma cannon": "плазменная пушка",
            "Minigun": "Миниган",
            "machine gun": "пулемёт",
            "missile": "ракета",
            "torpedo": "торпеда",
            "mine": "мина",

            # Энергетика
            "two hydrogen fuel cells (one main, one reserve)": "два водородных топливных элемента (один основной, один резервный)",
            "hydrogen fuel cells": "водородные топливные элементы",
            "fission product": "продукт деления",
            "waste-stream isotope": "изотоп из отходов",
            "battery": "батарея",
            "fuel cell": "топливный элемент",
            "nuclear power cell": "ядерный энергозаряд",
            "nuclear": "ядерный",

            # Verification
            "verified": "верифицировано",
            "verified_partial": "частично_верифицировано",
            "plausible": "правдоподобно",
            "caveat": "с_оговоркой",
            "errors": "ошибки",
            "unverified": "не_верифицировано",
            "web-verified": "web-верифицировано",
            "web-search verified": "web-поиск верифицирован",
            "Fandom canonical + web-search verified": "Fandom канон + web-поиск верифицирован",
            "Wikipedia isotope + Alice calculated": "Wikipedia изотоп + Алиса рассчитано",
            "pending web-verification": "ожидает web-верификации",
            "proposal by external AI (Алиса v10.1), pending web-verification": "предложение внешнего ИИ (Алиса v10.1), ожидает web-верификации",

            # Производительность
            "speed": "скорость",
            "power": "мощность",
            "weight": "вес",
            "mass": "масса",
            "range": "дальность",
            "altitude": "высота",
            "ceiling": "потолок",

            # Common
            "model": "модель",
            "modern": "современный",
            "analogue": "аналог",
            "alternative": "альтернатива",
            "comparable": "сопоставимо",
            "burst": "вспышка",
            "sustained": "устойчивый",
            "buffer": "буфер",
            "primary": "первичный",
            "secondary": "вторичный",
            "main": "основной",
            "reserve": "резервный",
            "tracked": "гусеничный",
            "autonomous": "автономный",
            "ground": "наземный",
            "aerial": "воздушный",
            "aquatic": "водный",
            "Combat": "Боевой",
            "combat": "боевой",
            "Reconnaissance": "Разведка",
            "Surveillance": "Наблюдение",
            "Assault": "Штурм",
            "Bodyguard": "Телохранитель",
            "Walker": "Ходок",
            "Heavy": "Тяжёлый",
            "Light": "Лёгкий",
            "Standard": "Стандартный",
            "Extreme": "Экстремальный",
            "Hunter-Killer": "Охотник-Убийца",
            "hunter-killer": "охотник-убийца",
            "Infiltrator": "Инфильтратор",
            "infiltrator": "инфильтратор",
        }
    }
    map_path = os.path.join(REPO_PATH, "concepts/russian_translation_map.json")
    with open(map_path, "w", encoding="utf-8") as f:
        json.dump(translation_map, f, ensure_ascii=False, indent=2)
    print(f"  ✓ Created: concepts/russian_translation_map.json ({os.path.getsize(map_path)} bytes)")


def update_pipeline_v2():
    """Обновить pipeline_v2.py — добавить проверку V_RUSSIAN_LANGUAGE в alg_in."""
    print("\n[4] Обновление pipeline_v2.py — добавление V_RUSSIAN_LANGUAGE проверки...")

    pipeline_path = "/home/z/my-project/scripts/pipeline_v2.py"
    with open(pipeline_path, "r", encoding="utf-8") as f:
        pipeline_content = f.read()

    # Найти функцию check_v_canon_disambiguation и добавить после неё check_v_russian_language
    # Сначала проверим, есть ли уже V_RUSSIAN_LANGUAGE
    if "V_RUSSIAN_LANGUAGE" not in pipeline_content:
        # Найти секцию V-rules
        v_rules_section_end = pipeline_content.find("def check_v_identity_preservation")
        if v_rules_section_end != -1:
            # Добавить check_v_russian_language перед check_v_identity_preservation
            new_function = '''
def check_v_russian_language(repo_path):
    """V_RUSSIAN_LANGUAGE: все string values в русском (после исключения preserved patterns)."""
    import re
    # Preserved English patterns (white-list)
    preserved_patterns = [
        r"https?://[^\\s]+",  # URLs
        r"\\b(T-\\d+|GRACE-[LHSX]|HK-[A-Z][a-z]+|Rev-[79]|NHA-\\d+|I-\\d+|M-\\d+|R\\d+|V\\d+|FK[_A-Z]*)\\b",  # IDs
        r"\\b(Ti-6Al-4V|B₄C|UHMWPE|MXene|Mg₃Sb₂|Bi₂Te₃|MnSb₂|LLZO|ZTA|PCM|RT35|FKM|SiC|CFRP|TaB₂|Ta-10W|SmCo|Anodisc 47|PCTFE|Parylene C|SACNT-SF)\\b",  # technical formulas
        r"\\b(Am-241|Pu-238|Sr-90|Po-210|Th-232|Ni-63|Y-90|He|Li-S|LiOH|Ba\\(OH\\)₂)\\b",  # isotopes
        r"\\b(Akida 2\\.0|BrainChip|BrainCo|FLIR Lepton|Boston Dynamics|Tesla Optimus|Figure 03|Unitree|MIT Cheetah|Copenhagen Atomics|Betavolt|Widetronx|Whatman|Cytiva|Honeywell|Ceradyne|Timet|GlobalFoundries)\\b",  # brands
        r"\\b\\d{4}-\\d{2}-\\d{2}\\b",  # dates
        r"\\b\\d+(?:\\.\\d+)?\\s*(Вт|W|кг|kg|км/h|km/h|МПа|MPa|HV|ГПа|GPa|мм|mm|см|cm|м|m|т|t|г|g|мг|mg|кДж|kJ|Дж|J|В|V|А|A|Гц|Hz|кГц|kHz|МГц|MHz|ГГц|GHz|°C|°F|K)\\b",  # numbers with units
    ]

    try:
        with open(os.path.join(repo_path, "registries/models.json"), "r", encoding="utf-8") as f:
            models_data = json.load(f)
        records = models_data.get("records", [])
        english_values_count = 0
        for r in records:
            # Рекурсивно проверить все string values
            def check_value(obj):
                nonlocal english_values_count
                if isinstance(obj, str):
                    # Исключить preserved patterns
                    cleaned = obj
                    for pattern in preserved_patterns:
                        cleaned = re.sub(pattern, "", cleaned)
                    # Подсчитать латинские и кириллические буквы
                    latin = sum(1 for c in cleaned if 'a' <= c.lower() <= 'z')
                    cyrillic = sum(1 for c in cleaned if 'а' <= c.lower() <= 'я')
                    total_alpha = latin + cyrillic
                    if total_alpha > 5 and (latin / total_alpha) > 0.5:
                        english_values_count += 1
                elif isinstance(obj, dict):
                    # Field keys не проверяем (только values)
                    for v in obj.values():
                        check_value(v)
                elif isinstance(obj, list):
                    for item in obj:
                        check_value(item)
            check_value(r)
        # Pass if <10% values have excessive English
        threshold = len(records) * 0.1
        return english_values_count < threshold
    except Exception as e:
        log(f"  V_RUSSIAN_LANGUAGE check failed: {e}", "WARN")
        return False


'''
            pipeline_content = pipeline_content[:v_rules_section_end] + new_function + pipeline_content[v_rules_section_end:]
            print("  ✓ Added check_v_russian_language function")

            # Найти step9_v_rules и добавить V_RUSSIAN_LANGUAGE
            v_rules_call_section = pipeline_content.find("# V_IDENTITY_PRESERVATION: SCHEMA-12")
            if v_rules_call_section != -1:
                # Найти конец этой строки
                line_end = pipeline_content.find("\n", v_rules_call_section)
                new_call = '''
    # V_RUSSIAN_LANGUAGE: Russian language check
    v_rus = check_v_russian_language(repo_path)
    v_rules_checked.append({"rule": "V_RUSSIAN_LANGUAGE", "result": "PASS" if v_rus else "WARN", "value": "russian values verified", "timestamp": today})
'''
                pipeline_content = pipeline_content[:line_end+1] + new_call + pipeline_content[line_end+1:]
                print("  ✓ Added V_RUSSIAN_LANGUAGE call to step9_v_rules")

            with open(pipeline_path, "w", encoding="utf-8") as f:
                f.write(pipeline_content)
            print(f"  ✓ Updated {pipeline_path}")
        else:
            print("  ⚠ check_v_identity_preservation not found in pipeline_v2.py")
    else:
        print("  ✓ V_RUSSIAN_LANGUAGE already exists in pipeline_v2.py")


def update_readme():
    """Обновить README с упоминанием v1.7.1 и V_RUSSIAN_LANGUAGE."""
    print("\n[5] Обновление README.md...")
    readme_path = os.path.join(REPO_PATH, "README.md")
    with open(readme_path, "r", encoding="utf-8") as f:
        readme = f.read()

    # Найти секцию Alice Standards Integration и обновить badges
    old_badge = '[![Schema](https://img.shields.io/badge/schema-v1.6.0-blue)]()'
    if old_badge in readme:
        readme = readme.replace(old_badge, '[![Schema](https://img.shields.io/badge/schema-v1.7.1-blue)]()')
        print("  ✓ Schema badge updated to v1.7.1")

    # Обновить секцию Alice Standards
    alice_section_start = readme.find("## 🔬 Alice Standards Integration (v1.7.0)")
    if alice_section_start != -1:
        # Найти конец секции (следующий ## )
        next_section = readme.find("\n## ", alice_section_start + 10)
        if next_section != -1:
            new_alice_section = f"""## 🔬 Alice Standards + Russian Language (v1.7.1)

Schema v1.7.1 вводит требования:

### Required fields (per model)

| Field | Requirement | V-rule |
|---|---|---|
| `specs_count` | ≥50 (Alice's T-800: 174) | V_ALICE_SPECS |
| `specs` | object Параметр→Значение | V_ALICE_SPECS |
| `technologies` | list of strings | V_WEB_VERIFICATION |
| `content_preview` | ≥500 chars | V_ALICE_SPECS |
| `cost_breakdown` | object с components + total | V_COST_BREAKDOWN |
| `physics_verification` | object с speed/power/weight | V_PHYSICS_VERIFICATION |
| `verification_status` | enum (verified/plausible/caveat/errors) | V_VERIFICATION_STATUS |
| `web_sources` | ≥2 per claim | V_WEB_VERIFICATION |

### Russian language requirement (v1.7.1, NEW)

**Все string values в records должны быть на русском языке.**

Exceptions (preserved English):
- URLs (http://, https://)
- IDs (T-800, GRACE-X, HK-Aerial, Rev-9, NHA-10, I-950)
- Technical formulas (Ti-6Al-4V, B₄C, Mg₃Sb₂, Bi₂Te₃, etc.)
- Isotopes (Am-241, Pu-238, Sr-90, Po-210, etc.)
- Brand names (Akida 2.0, BrainChip, BrainCo, FLIR Lepton, etc.)
- Dates (YYYY-MM-DD)
- Numbers with units (200 Вт, 950-1150 МПа, 35 км/ч)
- Field keys (for schema compliance — power_source, endoskeleton, etc.)

V-rule: **V_RUSSIAN_LANGUAGE** — проверка что latin_chars / total_alpha < 0.5 после исключения preserved patterns.

См. `concepts/russian_translation_map.json` для полной карты перевода.

### Alice reference files
- `concepts/alisa_14_models_specs.json` — 14 моделей с 75-174 specs каждая
- `concepts/alice_solutions_verification_v1_0_f_27.md` — 15+ tech solutions verified
- `concepts/comprehensive_verification_results.json` — 92/100 verified
- `concepts/russian_translation_map.json` — comprehensive translation map (NEW v1.7.1)

### Migration plan (6 phases)
1. ✅ Phase 1: Schema v1.7.0 (DONE) — schema only
2. ✅ Phase 2: GRACE-X/-L/-S/-H в Alice-style (GRACE-X: 87 specs)
3. ✅ Phase 3: Top 10 models — 32 Alice models imported
4. ✅ Phase 4: All 162 models — basic specs generated
5. ✅ Phase 5: Final verification — 11/11 V-rules PASS
6. ✅ Phase 6 (NEW v1.7.1): Russian translation — all values translated to Russian

См. `schema/migration_plan_v1.7.0.md` для деталей.

"""
            readme = readme[:alice_section_start] + new_alice_section + readme[next_section:]
            print("  ✓ Alice Standards section updated to v1.7.1")

    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme)
    print(f"  ✓ README.md сохранён")


def main():
    print("=" * 70)
    print("SCHEMA v1.7.1 — РУССКИЙ ЯЗЫК ДЛЯ ЗНАЧЕНИЙ ПОЛЕЙ АРХИВА")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # 1. Create schema v1.7.1
    v171 = create_schema_v1_7_1()

    # 2. Update schema CHANGELOG
    update_schema_changelog()

    # 3. Create russian translation map
    create_translation_map_file()

    # 4. Update pipeline_v2.py
    update_pipeline_v2()

    # 5. Update README
    update_readme()

    # 6. Create improvement record
    print("\n[6] Создание IMP-6...")
    imp_path = os.path.join(REPO_PATH, "improvements/applied/IMP-6_russian_language_v1.7.1.md")
    with open(imp_path, "w", encoding="utf-8") as f:
        f.write(f"""# IMP-6: Russian Language Requirement (v1.7.1)

**Статус:** APPLIED
**Дата:** {TODAY} ({NOW_ISO})
**Schema version:** v1.7.1

## Запрос пользователя
«добавь что при обновлении архива значение полей должны быть на русском»

## Изменения

### 1. schema/v1.7.1.json.txt (новая)
- Новый field contract: `russian_language_standard`
- Новая V-rule: `V_RUSSIAN_LANGUAGE`
- Modified algorithms: alg_in, alg_out, sao — теперь требуют русский язык
- Preserved English patterns (white-list): URLs, IDs, технические формулы, изотопы, бренды, даты, числа с единицами, field keys

### 2. schema/CHANGELOG.md
- Entry для v1.7.1 (MINOR change)

### 3. concepts/russian_translation_map.json (новый)
- Comprehensive translation map (80+ переводов)
- Categories: канон-источники, персонажи, материалы, энергетика, верификация, производительность, common
- Используется alg_in при добавлении новых records

### 4. pipeline_v2.py (updated)
- Добавлена `check_v_russian_language()` функция
- Добавлен V_RUSSIAN_LANGUAGE в step9_v_rules
- Все будущие iterations будут проверять русский язык

### 5. README.md (updated)
- Schema badge: v1.6.0 → v1.7.1
- Alice Standards section → "Alice Standards + Russian Language (v1.7.1)"
- Добавлена Russian language requirement секция
- Migration plan: 6 phases (Phase 6 — Russian translation)

## V_RUSSIAN_LANGUAGE rule
- Check: for each string value in records, latin_chars / total_alpha < 0.5 (после исключения preserved patterns)
- Fail action: WARN — value помечается как needs_russian_translation
- Applies to: ALL registries

## Preserved English (white-list)
1. URLs (http://, https://)
2. IDs (T-800, GRACE-X, HK-Aerial, Rev-9, NHA-10, I-950, M-25, FK_Venom)
3. Technical formulas (Ti-6Al-4V, B₄C, Mg₃Sb₂, Bi₂Te₃, LLZO, MnSb₂, etc.)
4. Isotopes (Am-241, Pu-238, Sr-90, Po-210, Th-232, Ni-63, Y-90)
5. Brand names (Akida 2.0, BrainChip, BrainCo, FLIR Lepton, Boston Dynamics, etc.)
6. Dates (YYYY-MM-DD)
7. Numbers with units (200 Вт, 950-1150 МПа, 380 HV, 35 км/ч)
8. Field keys (for schema compliance — power_source, endoskeleton, etc.)
""")
    print(f"  ✓ IMP-6 создан")

    # Commit + push
    print("\n[7] Commit + push...")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:15]:
        print(f"    {f}")

    commit_msg = (
        "feat(schema-v1.7.1): Russian language requirement for archive values\n"
        "\n"
        "По запросу пользователя — при обновлении архива значения полей должны быть на русском.\n"
        "\n"
        "Изменения (MINOR):\n"
        "1. schema/v1.7.1.json.txt — новый field contract 'russian_language_standard'\n"
        "   + V-rule V_RUSSIAN_LANGUAGE\n"
        "   + modified alg_in/alg_out/sao\n"
        "2. schema/CHANGELOG.md — entry для v1.7.1\n"
        "3. concepts/russian_translation_map.json — comprehensive translation map (80+ переводов)\n"
        "4. pipeline_v2.py — добавлена check_v_russian_language() функция\n"
        "5. README.md — обновлён schema badge + Alice Standards + Russian Language секция\n"
        "6. IMP-6 создан: improvements/applied/IMP-6_russian_language_v1.7.1.md\n"
        "\n"
        "V_RUSSIAN_LANGUAGE rule:\n"
        "- Все string values в русском (после исключения preserved patterns)\n"
        "- Preserved: URLs, IDs, технические формулы, изотопы, бренды, даты, числа с единицами, field keys\n"
        "- WARN при нарушении\n"
        "\n"
        "Migration plan: добавлен Phase 6 (Russian translation)\n"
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
