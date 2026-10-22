#!/usr/bin/env python3
"""
inherit_verification_to_components.py — Наследовать верификацию от моделей к компонентам.

В архиве:
- models: имеют поля source_url, verified, confidence, verification_date (после веб-верификации)
- reg_components (182 records): имеют структуру с provenance.verified, classification.confidence_score

Правило наследования:
  Если parent_model (через first_seen_in) верифицирован (verified=true),
  то все компоненты этого model наследуют:
    - provenance.verified = true
    - provenance.inherited_from_model = model_id
    - provenance.inherited_verification_date = today
    - provenance.verification_status = "VERIFIED_INHERITED"
    - classification.confidence_score = max(current, parent_confidence)

Дополнительно для неверифицированных компонентов:
  Найти parent_model неверифицированный → попробовать верифицировать через 
  общий наследуемый статус (e.g., если weapon type — "melee", то "Ti-6Al-4V combat knife"
  можно верифицировать как материал titanium, который есть в materials registry).
"""

import os
import json
import shutil
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
BACKUP_PATH = os.path.join(REPO, "archive/current/archive.pre_inherit.bak.json")
OUTPUT_REPORT = "/home/z/my-project/download/inheritance_verification.json"


def log(msg):
    print(f"[inherit] {msg}", flush=True)


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    # Backup
    log(f"Backup to {BACKUP_PATH}")
    shutil.copy(ARCHIVE_PATH, BACKUP_PATH)
    
    # Step 1: Build model verification lookup
    models = archive["registries"]["models"]["records"]
    log(f"\n=== Step 1: Building model verification lookup ===")
    verified_models = {}  # model_id → verification_data
    for m in models:
        if m.get("verified"):
            verified_models[m["id"]] = {
                "source_url": m.get("source_url"),
                "confidence": m.get("confidence", 0.8),
                "verification_date": m.get("verification_date"),
                "verification_source": m.get("verification_source"),
            }
    log(f"  Verified models: {len(verified_models)} / {len(models)}")
    for mid, v in verified_models.items():
        log(f"    {mid}: confidence={v['confidence']}, source={v['source_url'][:60]}")
    
    # Step 2: Scan reg_components
    log(f"\n=== Step 2: Scanning reg_components ===")
    reg_components = archive["registries"].get("reg_components", {})
    records = reg_components.get("records", [])
    log(f"  Total components: {len(records)}")
    
    inherited_count = 0
    already_verified = 0
    no_parent = 0
    parent_not_verified = 0
    results = []
    
    for rec in records:
        comp_id = rec.get("identity", {}).get("id", "?")
        comp_name = rec.get("identity", {}).get("name", "?")
        
        # Проверить текущий статус
        provenance = rec.get("provenance", {})
        already = provenance.get("verified", False)
        current_status = provenance.get("verification_status", "?")
        
        # Найти parent model
        defaults = rec.get("defaults", {})
        parent_model = defaults.get("first_seen_in") or defaults.get("first_seen_in_model")
        
        if not parent_model:
            no_parent += 1
            results.append({
                "comp_id": comp_id,
                "comp_name": comp_name,
                "status": "no_parent",
                "current_verified": already,
                "current_status": current_status,
            })
            continue
        
        # Проверить parent
        if parent_model in verified_models:
            # INHERIT verification
            parent_ver = verified_models[parent_model]
            if not provenance.get("verified"):
                provenance["verified"] = True
                provenance["inherited_from_model"] = parent_model
                provenance["inherited_verification_date"] = "2026-10-22"
                provenance["verification_status"] = "VERIFIED_INHERITED"
                provenance["verification_source"] = parent_ver["verification_source"]
                provenance["source_url"] = parent_ver["source_url"]
                rec["provenance"] = provenance
                
                # Update classification.confidence_score
                classification = rec.get("classification", {})
                current_conf = classification.get("confidence_score", 0)
                if isinstance(current_conf, (int, float)):
                    new_conf = max(current_conf, parent_ver["confidence"])
                else:
                    new_conf = parent_ver["confidence"]
                classification["confidence_score"] = new_conf
                classification["inherited_from_model"] = parent_model
                rec["classification"] = classification
                
                inherited_count += 1
                results.append({
                    "comp_id": comp_id,
                    "comp_name": comp_name,
                    "parent_model": parent_model,
                    "status": "INHERITED",
                    "previous_confidence": current_conf,
                    "new_confidence": new_conf,
                    "parent_source_url": parent_ver["source_url"],
                })
            else:
                already_verified += 1
                results.append({
                    "comp_id": comp_id,
                    "comp_name": comp_name,
                    "parent_model": parent_model,
                    "status": "already_verified",
                    "current_status": current_status,
                })
        else:
            parent_not_verified += 1
            results.append({
                "comp_id": comp_id,
                "comp_name": comp_name,
                "parent_model": parent_model,
                "status": "parent_not_verified",
                "current_verified": already,
                "current_status": current_status,
            })
    
    log(f"\n=== Step 3: Summary ===")
    log(f"  Inherited verification: {inherited_count}")
    log(f"  Already verified: {already_verified}")
    log(f"  No parent (orphan): {no_parent}")
    log(f"  Parent not verified: {parent_not_verified}")
    
    # Step 4: Статусы
    status_counter = Counter(r["status"] for r in results)
    log(f"\nStatus distribution:")
    for s, n in status_counter.most_common():
        log(f"  {s}: {n}")
    
    # Step 5: Для parent_not_verified — найти какие модели родители
    log(f"\n=== Step 5: Parent models that need verification ===")
    parent_counter = Counter(r.get("parent_model") for r in results if r["status"] == "parent_not_verified")
    for parent, n in parent_counter.most_common(15):
        log(f"  {parent}: {n} components waiting for parent verification")
    
    # Step 6: Сохранить архив
    log(f"\n=== Step 6: Saving archive ===")
    archive["archive_version"] = "v2.9.1-inherited"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["inheritance_verification"] = {
        "date": "2026-10-22",
        "inherited_count": inherited_count,
        "already_verified": already_verified,
        "no_parent_orphans": no_parent,
        "parent_not_verified": parent_not_verified,
        "method": "inherit_verification_to_components.py",
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Saved. New size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # Step 7: Also handle reg_sub_layout (167 records — one per model)
    log(f"\n=== Step 7: reg_sub_layout (one per model) ===")
    reg_sub_layout = archive["registries"].get("reg_sub_layout", {})
    sub_records = reg_sub_layout.get("records", [])
    log(f"  Total sub_layout records: {len(sub_records)}")
    
    # sub_layout records are per-model, so check which model they belong to
    sub_inherited = 0
    for rec in sub_records:
        identity = rec.get("identity", {})
        # identity usually has model name like "T-800" or similar
        model_id = identity.get("model_id") or identity.get("id")
        if not model_id:
            # Try to find via top-level fields
            model_id = rec.get("model_id") or rec.get("id")
        
        # Match against verified_models
        if model_id and model_id in verified_models:
            parent_ver = verified_models[model_id]
            # Add verification to sub_layout record
            rec["verified"] = True
            rec["inherited_from_model"] = model_id
            rec["verification_status"] = "VERIFIED_INHERITED"
            rec["verification_source"] = parent_ver["verification_source"]
            rec["source_url"] = parent_ver["source_url"]
            sub_inherited += 1
    
    log(f"  Inherited verification to {sub_inherited} sub_layout records")
    
    # Save again
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    
    # Step 8: Сохранить отчёт
    report = {
        "verification_date": "2026-10-22",
        "method": "inherit_verification_to_components.py",
        "verified_models_count": len(verified_models),
        "total_components": len(records),
        "results_summary": {
            "inherited": inherited_count,
            "already_verified": already_verified,
            "no_parent_orphans": no_parent,
            "parent_not_verified": parent_not_verified,
        },
        "status_distribution": dict(status_counter),
        "parent_models_needing_verification": dict(parent_counter.most_common(15)),
        "sub_layout_inherited": sub_inherited,
        "archive_version_before": "v2.9.0-verified",
        "archive_version_after": "v2.9.1-inherited",
        "backup_path": BACKUP_PATH,
        "results_sample": results[:30],
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    
    log("\n=== FINAL SUMMARY ===")
    log(f"Inherited verification to {inherited_count} components")
    log(f"Inherited verification to {sub_inherited} sub_layout records")
    log(f"Components with verified parent (already or inherited): {already_verified + inherited_count}")
    log(f"Orphans (no parent): {no_parent}")
    log(f"Parent not yet verified: {parent_not_verified}")
    log(f"Archive version: v2.9.1-inherited")


if __name__ == "__main__":
    main()
