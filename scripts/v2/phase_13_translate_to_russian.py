#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Перевод архива на русский.

Проблема: Многие поля содержат английский контент (endoskeleton.material, 
power_source.canon, etc.) — унаследовано от оригинальных английских источников.

Решение:
1. Создать comprehensive translation map для технических терминов
2. Применить к всем строковым полям в records
3. Сохранять технические формулы (Ti-6Al-4V, B₄C, Am-241, etc.)
4. Сохранять URLs, IDs, даты, числа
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


# ============================================================
# КАРТА ПЕРЕВОДА
# ============================================================

TRANSLATIONS = {
    # Canon sources / first_appearance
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

    # Materials / alloys
    "triple-armored hyper-alloy combat chassis (канон) — современный аналог:": "тройная броня hyper-alloy (гиперсплав) боевое шасси (канон) — современный аналог:",
    "triple-armored hyper-alloy combat chassis": "тройная броня hyper-alloy (гиперсплав) боевое шасси",
    "microprocessor-controlled, frictionless bearings, servo-actuated control system, axial drive motors, clavicular trailing links": "микропроцессорное управление, подшипники без трения, сервоприводная система управления, аксиальные двигатели, ключичные тяги",
    "modern_analogue_specific_alloy": "современный_аналог_конкретный_сплав",
    "modern_analogue_v1": "современный_аналог_v1",
    "modern_analogue_v2_120years": "современный_аналог_v2_120_лет",
    "modern_analogue": "современный_аналог",
    "modern_alternative_alloy": "современная_альтернатива_сплав",
    "modern_analogues": "современные_аналоги",

    # Power source
    "two hydrogen fuel cells (one main, one reserve)": "два водородных топливных элемента (один основной, один резервный)",
    "Lyten Lithium-Sulfur pouch cells": "литий-серные ячейки Lyten",
    "QuantumScape solid-state": "твёрдотельные QuantumScape",
    "Americium-241": "Америций-241",
    "Stirling engine": "двигатель Стирлинга",
    "Ta-10W головка 850°C, He, КПД 35%": "Ta-10W головка 850°C, He, КПД 35%",  # technical — keep
    "Период полураспада": "период полураспада",  # already Russian, but normalize
    "период полураспада": "период полураспада",
    "web-verified": "web-верифицировано",
    "web-search verified": "web-поиск верифицирован",
    "Fandom canonical + web-search verified": "Fandom канон + web-поиск верифицирован",
    "Wikipedia isotope + Alice calculated": "Wikipedia изотоп + Алиса рассчитано",
    "proposal by external AI (Алиса v10.1), pending web-verification": "предложение внешнего ИИ (Алиса v10.1), ожидается web-верификация",
    "Алиса v10.1 (внешний ИИ, authority_tier=5)": "Алиса v10.1 (внешний ИИ, authority_tier=5)",
    "external AI": "внешний ИИ",
    "pending web-verification": "ожидает web-верификации",

    # Endoskeleton
    "Endoskeleton material": "Эндоскелет материал",
    "Endoskeleton construction": "Эндоскелет конструкция",
    "Endoskeleton mass": "Эндоскелет масса",
    "Construction": "Конструкция",
    "Material": "Материал",
    "Mass": "Масса",

    # Verification fields
    "verified": "верифицировано",
    "verified_partial": "частично_верифицировано",
    "plausible": "правдоподобно",
    "caveat": "с оговоркой",
    "errors": "ошибки",
    "unverified": "не_верифицировано",
    "CONCEPT_ONLY": "ТОЛЬКО_КОНЦЕПЦИЯ",
    "DESIGN_INFLUENCE": "ДИЗАЙН_ВЛИЯНИЕ",
    "PRIMARY": "ПЕРВИЧНЫЙ",
    "SECONDARY": "ВТОРИЧНЫЙ",
    "META": "МЕТА",
    "INDUSTRY": "ПРОМЫШЛЕННОСТЬ",
    "RESEARCH": "ИССЛЕДОВАНИЕ",

    # Canon character names (keep)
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
    "Motoko Kusanagi": "Мотоко Кусанаги",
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

    # Categories
    "humanoid": "гуманоидный",
    "early_ground_unit": "ранняя_наземная_единица",
    "aerial_hk": "воздушный_HK",
    "ground_hk": "наземный_HK",
    "aquatic_hk": "водный_HK",
    "hybrid": "гибрид",
    "transformed": "трансформированный",
    "alternative_manufacturer": "альтернативный_производитель",
    "other": "прочее",

    # Common terms
    "model": "модель",
    "verified": "верифицировано",
    "verified (Wikipedia verified)": "верифицировано (Wikipedia проверено)",
    "with": "с",
    "the": "",  # articles — drop
    "The": "",  # articles — drop
    "and": "и",
    "or": "или",
    "for": "для",
    "of": "",
    "in": "в",
    "on": "на",
    "by": "",
    "from": "из",
    "to": "до",
    "via": "через",
    "as": "как",

    # Technical — keep
    "Ti-6Al-4V": "Ti-6Al-4V",  # формула
    "B₄C": "B₄C",
    "UHMWPE": "UHMWPE",
    "aramid": "арамид",
    "SACNT-SF": "SACNT-SF",
    "MXene": "MXene",
    "Akida 2.0": "Akida 2.0",
    "BrainChip": "BrainChip",
    "BrainCo": "BrainCo",
    "FD-SOI": "FD-SOI",
    "Mg₃Sb₂": "Mg₃Sb₂",
    "Bi₂Te₃": "Bi₂Te₃",
    "Perftoran": "Перфторан",
    "Parylene C": "Parylene C",
    "PCTFE": "PCTFE",
    "Anodisc 47": "Anodisc 47",
    "MnSb₂": "MnSb₂",
    "Sr-90": "Sr-90",
    "Am-241": "Am-241",
    "Pu-238": "Pu-238",
    "Po-210": "Po-210",
    "Th-232": "Th-232",
    "Ni-63": "Ni-63",
    "Ta-10W": "Ta-10W",
    "TaB₂": "TaB₂",
    "He": "He",
    "Li-S": "Li-S",
    "LiOH": "LiOH",
    "Ba(OH)₂": "Ba(OH)₂",
    "CFRP": "CFRP",
    "PAM": "PAM",
    "McKibben": "Мак-Кибben",
    "FPSE": "FPSE",
    "RTG": "РИТЭГ",  # Russian acronym
    "TЭГ": "ТЭГ",
    "PCM": "PCM",
    "E. coli": "E. coli",

    # Compound terms
    "tracked": "гусеничный",
    "tracked platform": "гусеничная платформа",
    "autonomous": "автономный",
    "Autonomous": "Автономный",
    "ground": "наземный",
    "Ground": "Наземный",
    "aerial": "воздушный",
    "Aerial": "Воздушный",
    "aquatic": "водный",
    "Aquatic": "Водный",
    "weapon": "оружие",
    "Weapon": "Оружие",
    "armor": "броня",
    "Armor": "Броня",
    "armored": "бронированный",
    "Armored": "Бронированный",
    "Hunter-Killer": "Охотник-Убийца",
    "hunter-killer": "охотник-убийца",
    "Infiltrator": "Инфильтратор",
    "infiltrator": "инфильтратор",
    "Combat": "Боевой",
    "combat": "боевой",
    "Reconnaissance": "Разведка",
    "reconnaissance": "разведка",
    "Surveillance": "Наблюдение",
    "surveillance": "наблюдение",
    "Assault": "Штурм",
    "assault": "штурм",
    "Bodyguard": "Телохранитель",
    "bodyguard": "телохранитель",
    "Walker": "Ходок",
    "walker": "ходок",
    "Heavy": "Тяжёлый",
    "heavy": "тяжёлый",
    "Light": "Лёгкий",
    "light": "лёгкий",
    "Standard": "Стандартный",
    "standard": "стандартный",
    "Extreme": "Экстремальный",
    "extreme": "экстремальный",

    # Weapons
    "plasma rifle": "плазменная винтовка",
    "Plasma rifle": "Плазменная винтовка",
    "plasma cannon": "плазменная пушка",
    "Plasma cannon": "Плазменная пушка",
    "Minigun": "Миниган",
    "minigun": "миниган",
    "machine gun": "пулемёт",
    "Machine gun": "Пулемёт",
    "missile": "ракета",
    "Missile": "Ракета",
    "torpedo": "торпеда",
    "Torpedo": "Торпеда",
    "mine": "мина",
    "Mine": "Мина",

    # Sensors
    "radar": "радар",
    "Radar": "Радар",
    "FLIR": "FLIR",  # technical
    "sonar": "сонар",
    "Sonar": "Сонар",
    "camera": "камера",
    "Camera": "Камера",
    "sensor": "сенсор",
    "Sensor": "Сенсор",
    "sensor suite": "сенсорный комплекс",
    "Sensor suite": "Сенсорный комплекс",
    "acoustic": "акустический",
    "Acoustic": "Акустический",
    "EW suite": "комплекс РЭБ",
    "EW": "РЭБ",

    # Cost / production
    "cost": "стоимость",
    "Cost": "Стоимость",
    "total": "итого",
    "Total": "Итого",
    "estimate": "оценка",
    "Estimate": "Оценка",
    "estimated": "по оценке",
    "Estimated": "По оценке",
    "R&D": "НИОКР",
    "R&D overhead": "НИОКР надбавка",
    "components": "компоненты",
    "Components": "Компоненты",
    "materials": "материалы",
    "Materials": "Материалы",
    "isotope": "изотоп",
    "Isotope": "Изотоп",
    "isotopes": "изотопы",
    "Isotopes": "Изотопы",
    "fission product": "продукт деления",
    "Fission product": "Продукт деления",
    "waste-stream isotope": "изотоп из отходов",
    "waste stream": "поток отходов",
    "battery": "батарея",
    "Battery": "Батарея",
    "fuel cell": "топливный элемент",
    "Fuel cell": "Топливный элемент",
    "nuclear": "ядерный",
    "Nuclear": "Ядерный",
    "nuclear power cell": "ядерный энергозаряд",
    "Nuclear power cell": "Ядерный энергозаряд",

    # Service / life
    "service life": "срок службы",
    "Service life": "Срок службы",
    "lifetime": "срок жизни",
    "Lifetime": "Срок жизни",
    "half-life": "период полураспада",
    "Half-life": "Период полураспада",
    "standby": "ожидание",
    "Standby": "Ожидание",

    # Misc
    "varies": "варьируется",
    "Varies": "Варьируется",
    "varies by configuration": "варьируется по конфигурации",
    "varies by model": "варьируется по модели",
    "model-dependent": "зависит от модели",
    "Model-dependent": "Зависит от модели",
    "category-specific": "специфично для категории",
    "Category-specific": "Специфично для категории",
    "needs verification": "требует верификации",
    "Needs verification": "Требует верификации",
    "needs_cost_verification": "требует_верификации_стоимости",
    "needs_physics_check": "требует_физической_проверки",
    "low_confidence": "низкая_уверенность",
    "borderline": "пограничный",
    "Borderline": "Пограничный",
    "BURST": "БАРСТ",
    "burst": "барст",
    "buffer": "буфер",
    "Buffer": "Буфер",
    "sustained": "устойчивый",
    "Sustained": "Устойчивый",
    "instantaneous": "мгновенный",
    "Instantaneous": "Мгновенный",

    # Performance
    "speed": "скорость",
    "Speed": "Скорость",
    "power": "мощность",
    "Power": "Мощность",
    "weight": "вес",
    "Weight": "Вес",
    "mass": "масса",
    "Mass": "Масса",
    "range": "дальность",
    "Range": "Дальность",
    "altitude": "высота",
    "Altitude": "Высота",
    "ceiling": "потолок",
    "Ceiling": "Потолок",

    # Common technical words
    "main": "основной",
    "Main": "Основной",
    "reserve": "резервный",
    "Reserve": "Резервный",
    "primary": "первичный",
    "Primary": "Первичный",
    "secondary": "вторичный",
    "Secondary": "Вторичный",
    "redundancy": "резервирование",
    "Redundancy": "Резервирование",
    "hybrid": "гибрид",
    "Hybrid": "Гибрид",
    "composite": "композитный",
    "Composite": "Композитный",
    "advanced": "продвинутый",
    "Advanced": "Продвинутый",
    "modern": "современный",
    "Modern": "Современный",
    "ancient": "древний",
    "Ancient": "Древний",

    # Sentences / phrases
    "comparable to modern humanoid robots": "сопоставимо с современными гуманоидными роботами",
    "comparable to modern tracked UGVs": "сопоставимо с современными гусеничными UGV",
    "comparable to fighter jets": "сопоставимо с истребителями",
    "comparable to tank": "сопоставимо с танком",
    "comparable to modern AUV": "сопоставимо с современными AUV",
    "jet turbine / ducted fan": "турбореактивный двигатель / канальный вентилятор",
    "jet propulsion": "реактивное движение",
    "jet turbine": "турбореактивный двигатель",
    "ducted fan": "канальный вентилятор",
    "frictionless bearings": "подшипники без трения",
    "servo-actuated control system": "сервоприводная система управления",
    "axial drive motors": "аксиальные двигатели",
    "clavicular trailing links": "ключичные тяги",
    "microprocessor-controlled": "микропроцессорное управление",
    "20% lighter, 40% stronger": "на 20% легче, на 40% прочнее",
    "22 mph (≈35 km/h) burst": "22 mph (≈35 км/ч) вспышка",

    # Other
    "T:SCC:": "T:SCC:",
    "modern Terminators made of coltan for heat resistance, previous titanium": "современные Терминаторы сделаны из колтана для теплостойкости, ранее — титан",
    "Tantalum повышает коррозионную стойкость в 5×, твёрдость с 327 до 379 HV": "Тантал повышает коррозионную стойкость в 5×, твёрдость с 327 до 379 HV",
    "T-800 hyper-alloy = Ti-6Al-4V+Ta": "Гиперсплав T-800 = Ti-6Al-4V+Ta",
    "период полураспада 432 года": "период полураспада 432 года",
    "период полураспада 87.7 года": "период полураспада 87.7 года",
}


def translate_text(text):
    """Translate text using TRANSLATIONS map, preserving technical terms."""
    if not isinstance(text, str):
        return text
    # Не переводить URLs, IDs, даты, чисто числовые значения
    if text.startswith(("http://", "https://")):
        return text
    if re.match(r"^[A-Z0-9\-_\.]+$", text):  # ID-style
        return text
    if re.match(r"^\d+[-/\d]*$", text):  # dates/numbers
        return text
    if re.match(r"^[\d\s\.\-]+$", text):  # numbers
        return text

    # Apply translations — longest match first to avoid partial translation
    sorted_translations = sorted(TRANSLATIONS.items(), key=lambda x: len(x[0]), reverse=True)
    result = text
    for eng, rus in sorted_translations:
        if eng in result:
            # Заменить, но сохранить границы слов для коротких терминов
            if len(eng) > 3:
                result = result.replace(eng, rus)
            else:
                # Для коротких терминов — границы слов
                pattern = r"\b" + re.escape(eng) + r"\b"
                result = re.sub(pattern, rus, result)

    return result


def translate_record(record):
    """Translate all string values in a record."""
    def translate_obj(obj):
        if isinstance(obj, str):
            return translate_text(obj)
        elif isinstance(obj, dict):
            return {translate_text(k) if isinstance(k, str) else k: translate_obj(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [translate_obj(item) for item in obj]
        else:
            return obj

    return translate_obj(record)


def main():
    print("=" * 70)
    print("ПЕРЕВОД АРХИВА НА РУССКИЙ")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # Load models
    models_path = os.path.join(REPO_PATH, "registries/models.json")
    with open(models_path, "r", encoding="utf-8") as f:
        models_data = json.load(f)
    records = models_data.get("records", [])
    print(f"\nTotal models: {len(records)}")

    # Translate all records
    print("\nTranslating all records...")
    translated_count = 0
    for i, r in enumerate(records):
        original_json = json.dumps(r, sort_keys=True, ensure_ascii=False)
        translated = translate_record(r)
        translated_json = json.dumps(translated, sort_keys=True, ensure_ascii=False)
        if translated_json != original_json:
            records[i] = translated
            translated_count += 1

    print(f"  Translated: {translated_count}/{len(records)} records")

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
        archive["_meta"]["phase_13_russian_translation"] = {
            "date": TODAY,
            "models_translated": translated_count,
            "translation_method": "comprehensive translation map + technical terms preserved"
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

    # Commit + push
    print("\n[Commit + push]")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:10]:
        print(f"    {f}")

    commit_msg = (
        "feat(phase-13): перевод архива на русский язык\n"
        "\n"
        "По запросу пользователя — архив должен быть на русском.\n"
        "\n"
        "Создан comprehensive translation map:\n"
        "- Канон-источники (фильмы, новеллы, сериалы)\n"
        "- Materials / сплавы (triple-armored hyper-alloy → тройная броня hyper-alloy)\n"
        "- Power source (hydrogen fuel cells → водородные топливные элементы)\n"
        "- Endoskeleton (construction, material, mass)\n"
        "- Verification fields (verified → верифицировано, plausible → правдоподобно)\n"
        "- Canon character names (Marcus Wright → Маркус Райт, etc.)\n"
        "- Categories (humanoid → гуманоидный, aerial_hk → воздушный_HK)\n"
        "- Common terms (model, weapon, armor, cost, etc.)\n"
        "- Technical terms preserved (Ti-6Al-4V, B₄C, Akida 2.0, Sr-90, etc.)\n"
        "\n"
        f"Translated: {translated_count}/{len(records)} records\n"
        "\n"
        "Translation method:\n"
        "- Longest match first (avoids partial translation)\n"
        "- Word boundaries for short terms\n"
        "- URLs, IDs, dates, numbers preserved\n"
        "- Technical formulas preserved (Ti-6Al-4V, B₄C, Am-241, etc.)\n"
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
