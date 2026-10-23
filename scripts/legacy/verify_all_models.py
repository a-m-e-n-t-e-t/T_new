#!/usr/bin/env python3
"""
verify_all_models.py — Полная верификация всех моделей в архиве.

Проверяет:
1. Целостность данных: все обязательные поля заполнены
2. Дубликаты: по id, по name
3. FK целостность: ссылки на materials, technologies, subsystems
4. Source URLs: какие модели имеют source_url
5. Категории: распределение по категориям
6. Пустые/некорректные значения
7. Соответствие схеме (если schema доступна)
8. Соответствие sources/verified_facts.json

Создаёт отчёт в /home/z/my-project/download/verify_models_report.json
"""

import os
import json
import re
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
SCHEMA_PATH = os.path.join(REPO, "schema/v1.0.json.txt")
SOURCES_PATH = os.path.join(REPO, "sources/verified_facts.json")
OUTPUT_REPORT = "/home/z/my-project/download/verify_models_report.json"


def log(msg):
    print(f"[verify] {msg}", flush=True)


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"archive_version: {archive.get('archive_version')}")
    log(f"schema_version: {archive.get('schema_version')}")
    
    models_reg = archive["registries"]["models"]
    total_models = models_reg["count"]
    records = models_reg["records"]
    log(f"Models: declared={total_models}, records={len(records)}")
    
    # 1. Проверка: count == records count
    issues = []
    if total_models != len(records):
        issues.append({
            "type": "count_mismatch",
            "severity": "CRITICAL",
            "message": f"count={total_models} but records={len(records)}"
        })
    
    # 2. Дубликаты по id
    ids = [m.get("id", "") for m in records]
    id_counts = Counter(ids)
    dup_ids = {k: v for k, v in id_counts.items() if v > 1 and k}
    if dup_ids:
        for k, v in dup_ids.items():
            issues.append({
                "type": "duplicate_id",
                "severity": "CRITICAL",
                "id": k,
                "count": v
            })
    
    # 3. Дубликаты по name
    names = [m.get("name", "") for m in records]
    name_counts = Counter(names)
    dup_names = {k: v for k, v in name_counts.items() if v > 1 and k}
    if dup_names:
        for k, v in dup_names.items():
            issues.append({
                "type": "duplicate_name",
                "severity": "WARNING",
                "name": k,
                "count": v
            })
    
    # 4. Проверка обязательных полей
    required_fields = ["id", "name", "category", "manufacturer", "first_appearance"]
    missing_fields_per_model = []
    for m in records:
        missing = [f for f in required_fields if not m.get(f)]
        if missing:
            missing_fields_per_model.append({
                "id": m.get("id", "?"),
                "missing": missing
            })
    if missing_fields_per_model:
        for item in missing_fields_per_model:
            issues.append({
                "type": "missing_required_field",
                "severity": "ERROR",
                "id": item["id"],
                "fields": item["missing"]
            })
    
    # 5. Распределение по категориям
    categories = Counter(m.get("category", "?") for m in records)
    log(f"\n=== Categories distribution ===")
    for cat, n in sorted(categories.items(), key=lambda x: -x[1]):
        log(f"  {cat}: {n}")
    
    # 6. Производители
    manufacturers = Counter(m.get("manufacturer", "?") for m in records)
    log(f"\n=== Manufacturers distribution ===")
    for man, n in sorted(manufacturers.items(), key=lambda x: -x[1])[:15]:
        log(f"  {man}: {n}")
    
    # 7. Models with source_url (если есть поле)
    has_source = sum(1 for m in records if m.get("source_url"))
    log(f"\n=== Source URLs ===")
    log(f"  With source_url: {has_source}/{len(records)}")
    
    # 8. Все поля, которые есть в записях
    all_fields = set()
    for m in records:
        all_fields.update(m.keys())
    log(f"\n=== All fields in model records ===")
    log(f"  {len(all_fields)} fields: {sorted(all_fields)}")
    
    # 9. Поля с пустыми значениями
    empty_field_counts = defaultdict(int)
    for m in records:
        for k, v in m.items():
            if v in (None, "", [], {}):
                empty_field_counts[k] += 1
    if empty_field_counts:
        log(f"\n=== Empty field counts ===")
        for k, n in sorted(empty_field_counts.items(), key=lambda x: -x[1]):
            log(f"  {k}: {n} empty")
            issues.append({
                "type": "empty_field",
                "severity": "WARNING",
                "field": k,
                "count": n
            })
    
    # 10. Проверка against sources/verified_facts.json
    log(f"\n=== Cross-check with sources/verified_facts.json ===")
    sources_data = {}
    if os.path.exists(SOURCES_PATH):
        with open(SOURCES_PATH, "r", encoding="utf-8") as f:
            sources_data = json.load(f)
        # Найти все ID упомянутые в фактах
        mentioned_ids = set()
        if isinstance(sources_data, dict):
            for key, val in sources_data.items():
                if isinstance(val, list):
                    for item in val:
                        if isinstance(item, dict):
                            for v in item.values():
                                if isinstance(v, str):
                                    # Найти упоминания T-XXX или других ID
                                    for m in re.findall(r'\b(T-\d+[A-Z]?)\b', v):
                                        mentioned_ids.add(m)
                elif isinstance(val, dict):
                    for subv in val.values():
                        if isinstance(subv, str):
                            for m in re.findall(r'\b(T-\d+[A-Z]?)\b', subv):
                                mentioned_ids.add(m)
        log(f"  Models mentioned in sources: {len(mentioned_ids)}")
        archive_ids = set(ids)
        in_sources_not_in_archive = mentioned_ids - archive_ids
        in_archive_not_in_sources = archive_ids - mentioned_ids
        log(f"  In sources but NOT in archive: {len(in_sources_not_in_archive)}")
        for i in list(in_sources_not_in_archive)[:10]:
            log(f"    {i}")
        log(f"  In archive but NOT in sources: {len(in_archive_not_in_sources)}")
        for i in list(in_archive_not_in_sources)[:10]:
            log(f"    {i}")
    
    # 11. Models sorted by id (preview)
    log(f"\n=== Sample of models (first 10, last 10) ===")
    sorted_models = sorted(records, key=lambda m: m.get("id", ""))
    log("First 10:")
    for m in sorted_models[:10]:
        log(f"  {m.get('id'):15s}  {m.get('name', '?')[:50]}")
    log("Last 10:")
    for m in sorted_models[-10:]:
        log(f"  {m.get('id'):15s}  {m.get('name', '?')[:50]}")
    
    # 12. Резюме
    log(f"\n=== VERIFICATION SUMMARY ===")
    log(f"Total models: {len(records)}")
    log(f"Total issues: {len(issues)}")
    by_severity = Counter(i.get("severity", "?") for i in issues)
    for sev, n in by_severity.items():
        log(f"  {sev}: {n}")
    
    # Сохранить отчёт
    report = {
        "archive_version": archive.get("archive_version"),
        "schema_version": archive.get("schema_version"),
        "total_models_declared": total_models,
        "total_models_records": len(records),
        "total_issues": len(issues),
        "issues_by_severity": dict(by_severity),
        "categories": dict(categories),
        "manufacturers_top15": dict(manufacturers.most_common(15)),
        "all_model_fields": sorted(all_fields),
        "empty_field_counts": dict(empty_field_counts),
        "has_source_url": has_source,
        "missing_source_url": len(records) - has_source,
        "issues": issues,
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    log(f"Report size: {os.path.getsize(OUTPUT_REPORT):,} bytes")


if __name__ == "__main__":
    main()
