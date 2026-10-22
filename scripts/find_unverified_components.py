#!/usr/bin/env python3
"""
find_unverified_components.py — Найти все неверифицированные компоненты в архиве.

Проверяет все registries (models, materials, technologies, subsystems, etc.)
и находит записи с признаками отсутствия верификации:
- Нет source_url
- Нет verified=true
- confidence < 0.8
- Поле _unverified_reason заполнено
- Поле needs_verification=true
- Пустые/placeholder значения в ключевых полях
"""

import os
import json
import re
from collections import defaultdict, Counter
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
SOURCES_PATH = os.path.join(REPO, "sources/verified_facts.json")
OUTPUT = "/home/z/my-project/download/unverified_components.json"


def log(msg):
    print(f"[find-unv] {msg}", flush=True)


def is_unverified(record, reg_name):
    """Проверить запись на неверифицированность по разным критериям."""
    reasons = []
    
    # 1. Нет source_url или пустой
    src = record.get("source_url") or record.get("sources") or record.get("source")
    if not src:
        reasons.append("no_source_url")
    
    # 2. Поле verified
    if "verified" in record and not record["verified"]:
        reasons.append("verified=false")
    
    # 3. confidence < 0.8
    conf = record.get("confidence")
    if conf is not None:
        try:
            conf_float = float(conf)
            if conf_float < 0.8:
                reasons.append(f"confidence_low ({conf_float})")
        except (ValueError, TypeError):
            reasons.append(f"confidence_invalid ({conf!r})")
    
    # 4. needs_verification=true
    if record.get("needs_verification"):
        reasons.append("needs_verification=true")
    
    # 5. _unverified_reason заполнено
    if record.get("_unverified_reason"):
        reasons.append(f"_unverified_reason: {record['_unverified_reason']}")
    
    # 6. Placeholder значения в ключевых полях
    placeholder_patterns = ["TBD", "TBA", "TODO", "?", "???", "unknown", "неизвестно", "placeholder", "N/A"]
    for field in ["name", "manufacturer", "category", "first_appearance", "description"]:
        val = record.get(field, "")
        if isinstance(val, str):
            for ph in placeholder_patterns:
                if val.strip().lower() == ph.lower():
                    reasons.append(f"placeholder_value in {field}")
    
    # 7. Пустые критические поля
    critical_fields = {
        "models": ["id", "name", "category"],
        "materials": ["id", "name"],
        "technologies": ["id", "name"],
        "subsystems": ["id", "name"],
    }.get(reg_name, ["id", "name"])
    
    for f in critical_fields:
        if not record.get(f):
            reasons.append(f"empty critical field: {f}")
    
    return reasons


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"archive_version: {archive.get('archive_version')}")
    
    registries = archive.get("registries", {})
    log(f"Registries: {list(registries.keys())}")
    
    report = {
        "archive_version": archive.get("archive_version"),
        "total_registries": len(registries),
        "unverified_by_registry": {},
        "all_unverified": [],
        "summary": {}
    }
    
    for reg_name, reg_data in registries.items():
        if not isinstance(reg_data, dict):
            continue
        records = reg_data.get("records", []) if isinstance(reg_data, dict) else []
        if not records:
            continue
        
        log(f"\n=== Registry: {reg_name} ({len(records)} records) ===")
        
        unverified = []
        for rec in records:
            reasons = is_unverified(rec, reg_name)
            if reasons:
                unverified.append({
                    "id": rec.get("id") or rec.get("name") or "?",
                    "name": rec.get("name", "?"),
                    "reasons": reasons,
                    "fields_present": list(rec.keys())[:10],
                })
        
        log(f"  Unverified: {len(unverified)}/{len(records)}")
        
        # Сохранить
        report["unverified_by_registry"][reg_name] = {
            "total_records": len(records),
            "unverified_count": len(unverified),
            "verification_rate": round((len(records) - len(unverified)) / len(records) * 100, 2) if records else 0,
            "unverified_items": unverified[:50],  # первые 50 для отчёта
        }
        
        # Добавить в общий список
        for u in unverified:
            u["registry"] = reg_name
            report["all_unverified"].append(u)
        
        # Распределение по причинам
        reasons_counter = Counter()
        for u in unverified:
            for r in u["reasons"]:
                reasons_counter[r.split(" (")[0]] += 1
        if reasons_counter:
            log(f"  Reasons distribution:")
            for r, n in reasons_counter.most_common():
                log(f"    {r}: {n}")
        
        # Вывести первые 5 неверифицированных
        if unverified:
            log(f"  First 5 unverified:")
            for u in unverified[:5]:
                log(f"    {u['id']:20s}  reasons={u['reasons'][:3]}")
    
    # Summary
    total_records = sum(r["total_records"] for r in report["unverified_by_registry"].values())
    total_unverified = sum(r["unverified_count"] for r in report["unverified_by_registry"].values())
    verification_rate = round((total_records - total_unverified) / total_records * 100, 2) if total_records else 0
    
    report["summary"] = {
        "total_records": total_records,
        "total_unverified": total_unverified,
        "verification_rate": verification_rate,
        "by_registry": {
            name: {
                "total": data["total_records"],
                "unverified": data["unverified_count"],
                "rate": data["verification_rate"],
            }
            for name, data in report["unverified_by_registry"].items()
        }
    }
    
    log(f"\n=== TOTAL SUMMARY ===")
    log(f"Total records across all registries: {total_records}")
    log(f"Total unverified: {total_unverified}")
    log(f"Verification rate: {verification_rate}%")
    
    Path(OUTPUT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT}")
    log(f"Report size: {os.path.getsize(OUTPUT):,} bytes")


if __name__ == "__main__":
    main()
