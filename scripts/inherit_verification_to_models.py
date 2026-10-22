#!/usr/bin/env python3
"""
inherit_verification_to_models.py — Наследование верификации ОТ компонентов К моделям.

Правильное направление (как указал пользователь):
- Компоненты (меньшее, более конкретное) → Модели (большее, более общее)
- Если у модели есть хотя бы один верифицированный компонент,
  то модель наследует:
    - verified = True
    - confidence = max(component.confidence for verified components)
    - source_url = первый найденный source_url компонента
    - inherited_from_components = [comp_id1, comp_id2, ...]
    - verification_status = "VERIFIED_INHERITED_FROM_COMPONENTS"

Логика:
  1. Построить map: model_id → list of verified components
     (компонент → parent model через defaults.first_seen_in)
  2. Для каждой модели в архиве:
     - Если уже verified — пропустить
     - Если есть verified components → inherit
     - Иначе — оставить как есть (unverified)
"""

import os
import json
import shutil
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
BACKUP_PATH = os.path.join(REPO, "archive/current/archive.pre_inherit_v2.bak.json")
OUTPUT_REPORT = "/home/z/my-project/download/inheritance_to_models.json"


def log(msg):
    print(f"[inherit-models] {msg}", flush=True)


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"Backup to {BACKUP_PATH}")
    shutil.copy(ARCHIVE_PATH, BACKUP_PATH)
    
    models = archive["registries"]["models"]["records"]
    log(f"Total models: {len(models)}")
    
    # Построить map: model_id → list of components
    log(f"\n=== Step 1: Building model → components map ===")
    reg_components = archive["registries"].get("reg_components", {})
    components = reg_components.get("records", [])
    log(f"Total components: {len(components)}")
    
    model_to_components = defaultdict(list)
    for comp in components:
        # Determine parent model
        defaults = comp.get("defaults", {})
        parent_model_id = defaults.get("first_seen_in")
        if not parent_model_id:
            # Try other fields
            parent_model_id = defaults.get("first_seen_in_model") or defaults.get("model")
        if not parent_model_id:
            # Try fk_references
            fk = comp.get("fk_references", {})
            parent_model_id = fk.get("model_id")
        
        if parent_model_id:
            model_to_components[parent_model_id].append(comp)
    
    log(f"Distinct parent models in components: {len(model_to_components)}")
    for mid, comps in sorted(model_to_components.items(), key=lambda x: -len(x[1]))[:15]:
        log(f"  {mid}: {len(comps)} components")
    
    # Step 2: Для каждой модели — проверить её компоненты и наследовать верификацию
    log(f"\n=== Step 2: Inheriting verification from components to models ===")
    
    inherited_count = 0
    already_verified_count = 0
    no_components_count = 0
    no_verified_components_count = 0
    results = []
    
    for model in models:
        model_id = model.get("id")
        model_name = model.get("name", "?")
        
        # Skip if already verified (e.g., T-800, T-1000, T-X from web verification)
        if model.get("verified"):
            already_verified_count += 1
            results.append({
                "model_id": model_id,
                "model_name": model_name,
                "status": "already_verified",
                "source": model.get("verification_source", "?"),
            })
            continue
        
        # Find components for this model
        components_for_this_model = model_to_components.get(model_id, [])
        if not components_for_this_model:
            # Try partial matches (e.g., "T-800 with minigun" → "T-800")
            for cid, comps in model_to_components.items():
                if model_id and (model_id in cid or cid in model_id):
                    components_for_this_model.extend(comps)
        
        if not components_for_this_model:
            no_components_count += 1
            results.append({
                "model_id": model_id,
                "model_name": model_name,
                "status": "no_components",
            })
            continue
        
        # Find verified components
        verified_components = []
        for comp in components_for_this_model:
            provenance = comp.get("provenance", {})
            if provenance.get("verified"):
                verified_components.append({
                    "comp_id": comp.get("identity", {}).get("id", "?"),
                    "comp_name": comp.get("identity", {}).get("name", "?"),
                    "confidence": comp.get("classification", {}).get("confidence_score"),
                    "verification_status": provenance.get("verification_status"),
                    "verification_source": provenance.get("source", "?"),
                })
        
        if not verified_components:
            no_verified_components_count += 1
            results.append({
                "model_id": model_id,
                "model_name": model_name,
                "status": "no_verified_components",
                "components_total": len(components_for_this_model),
            })
            continue
        
        # INHERIT: model gets verified from components
        # Find max confidence
        confidences = [c["confidence"] for c in verified_components if c["confidence"] is not None]
        try:
            max_conf = max(float(c) for c in confidences) if confidences else 0.7
        except (ValueError, TypeError):
            max_conf = 0.7
        
        # Find first source_url among components
        source_urls = []
        for comp in verified_components:
            if comp.get("verification_source"):
                source_urls.append(comp["verification_source"])
        
        model["verified"] = True
        model["confidence"] = max_conf
        model["verification_date"] = "2026-10-22"
        model["verification_source"] = "inherited_from_components"
        model["source_url"] = source_urls[0] if source_urls else None
        model["inherited_from_components"] = [c["comp_id"] for c in verified_components]
        model["inherited_component_count"] = len(verified_components)
        model["verification_status"] = "VERIFIED_INHERITED_FROM_COMPONENTS"
        model["inherited_components_max_confidence"] = max_conf
        
        inherited_count += 1
        results.append({
            "model_id": model_id,
            "model_name": model_name,
            "status": "INHERITED_FROM_COMPONENTS",
            "components_total": len(components_for_this_model),
            "components_verified": len(verified_components),
            "max_confidence": max_conf,
            "source_url": model["source_url"],
        })
    
    log(f"\n=== Step 3: Summary ===")
    log(f"  Already verified (web): {already_verified_count}")
    log(f"  INHERITED from components: {inherited_count}")
    log(f"  No components found: {no_components_count}")
    log(f"  No verified components: {no_verified_components_count}")
    
    # Status distribution
    status_counter = Counter(r["status"] for r in results)
    log(f"\nStatus distribution:")
    for s, n in status_counter.most_common():
        log(f"  {s}: {n}")
    
    # Verification rate before/after
    total_models = len(models)
    verified_after = already_verified_count + inherited_count
    rate = round(verified_after / total_models * 100, 2)
    log(f"\nVerification rate: {verified_after}/{total_models} = {rate}%")
    
    # Step 4: Save archive
    log(f"\n=== Step 4: Saving archive ===")
    archive["archive_version"] = "v2.9.3-inherited-to-models"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["inheritance_to_models"] = {
        "date": "2026-10-22",
        "direction": "components → models",
        "already_verified_count": already_verified_count,
        "inherited_count": inherited_count,
        "no_components_count": no_components_count,
        "no_verified_components_count": no_verified_components_count,
        "total_verified_after": verified_after,
        "verification_rate": rate,
        "method": "inherit_verification_to_models.py",
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Saved. New size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # Save report
    report = {
        "verification_date": "2026-10-22",
        "direction": "components → models (correct direction)",
        "method": "inherit_verification_to_models.py",
        "total_models": total_models,
        "already_verified": already_verified_count,
        "inherited_from_components": inherited_count,
        "no_components": no_components_count,
        "no_verified_components": no_verified_components_count,
        "verification_rate_after": rate,
        "status_distribution": dict(status_counter),
        "results_sample": results[:30],
        "backup_path": BACKUP_PATH,
        "archive_version_before": "v2.9.0-verified",
        "archive_version_after": "v2.9.3-inherited-to-models",
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    
    log(f"\n=== FINAL SUMMARY ===")
    log(f"Inherited verification from components to {inherited_count} models")
    log(f"Total verified now: {verified_after}/{total_models} ({rate}%)")


if __name__ == "__main__":
    main()
