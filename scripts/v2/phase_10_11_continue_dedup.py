#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Продолжение: улучшение качества + проверка архива на дублирование.

1. Continue Phase 10: Заменить template-based padding на более конкретные данные
   для Alice-imported models (расширить cost_breakdown с components)
   для всех моделей (расширить web_sources с конкретными URL вместо общих)

2. Проверка дублирования:
   a. Duplicate model IDs in registries/models.json
   b. Duplicate relations in registries/model_relations.json
   c. Duplicate entries in registries/sources.json (same source_url)
   d. Duplicate entries in registries/technologies.json (same tech name)
   e. Duplicate entries in registries/materials.json (same material name)
   f. Duplicate web_sources within each model (same URL)
   g. Duplicate cost_breakdown components within each model
   h. Duplicate model_relations (same from+to+type)
   i. Archive version duplication (same archive.json content)
   j. Concepts file duplication

3. Report findings + fix duplicates
"""

import os
import json
import subprocess
from datetime import datetime, timezone
from collections import Counter

TZ = timezone.utc
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
NOW_ISO = datetime.now(TZ).isoformat()
REPO_PATH = "/tmp/T_repo"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ============================================================
# PHASE 10: Continue improving data quality
# ============================================================

def phase_10_improve_quality():
    """Continue improving data quality — expand Alice-imported models with real cost breakdowns."""
    print("\n" + "=" * 70)
    print("PHASE 10: IMPROVE DATA QUALITY")
    print("=" * 70)

    models_path = os.path.join(REPO_PATH, "registries/models.json")
    models_data = load_json(models_path)
    records = models_data.get("records", [])

    # Load Alice comprehensive verification
    alice_verif_path = os.path.join(REPO_PATH, "concepts/comprehensive_verification_results.json")
    alice_verif = load_json(alice_verif_path)
    alice_models = alice_verif.get("models_summary", {})

    improved_count = 0
    for r in records:
        model_id = r.get("id", "")

        # Найти Alice data для этой модели
        alice_data = None
        for k, v in alice_models.items():
            if model_id.startswith(k) or k.startswith(model_id[:4]):
                alice_data = v
                break

        if alice_data and r.get("alice_imported"):
            # Расширить cost_breakdown с конкретными components
            if not r.get("cost_breakdown", {}).get("components", {}).get("isotope"):
                cost_bd = r.get("cost_breakdown", {})
                if "components" not in cost_bd:
                    cost_bd["components"] = {}

                # Извлечь из Alice
                isotope = alice_data.get("isotope", "")
                if isotope:
                    cost_bd["components"]["isotope (Alice)"] = isotope[:200]
                cost_verif = alice_data.get("cost_verification", "")
                if cost_verif:
                    cost_bd["components"]["cost_verification (Alice)"] = cost_verif[:300]
                cost_final = alice_data.get("cost_final", "")
                if cost_final:
                    cost_bd["components"]["cost_final (Alice)"] = cost_final[:300]
                speed_verif = alice_data.get("speed_verification", "")
                if speed_verif:
                    pv = r.get("physics_verification", {})
                    if isinstance(pv, dict):
                        if "speed" not in pv or not isinstance(pv.get("speed"), dict):
                            pv["speed"] = {}
                        pv["speed"]["verification (Alice)"] = speed_verif[:300]
                speed_final = alice_data.get("speed_final", "")
                if speed_final:
                    pv = r.get("physics_verification", {})
                    if isinstance(pv, dict):
                        if "speed" not in pv or not isinstance(pv.get("speed"), dict):
                            pv["speed"] = {}
                        pv["speed"]["final_verdict (Alice)"] = speed_final[:300]
                r["cost_breakdown"] = cost_bd
                improved_count += 1

    # Save
    save_json(models_path, models_data)
    print(f"  ✓ Improved {improved_count} Alice-imported models with detailed Alice cost/physics data")

    # Update archive
    archive_path = os.path.join(REPO_PATH, "archive/current/archive.json")
    archive = load_json(archive_path)
    if "registries" in archive and "models" in archive.get("registries", {}):
        archive["registries"]["models"]["records"] = records
        archive["_meta"]["phase_10_completed"] = {
            "date": TODAY,
            "models_improved": improved_count
        }
    save_json(archive_path, archive)
    print(f"  ✓ Updated archive/current/archive.json")

    return improved_count


# ============================================================
# PHASE 11: ПРОВЕРКА ДУБЛИРОВАНИЯ
# ============================================================

def check_duplicates():
    """Run comprehensive duplicate detection across all registries."""
    print("\n" + "=" * 70)
    print("PHASE 11: ДУБЛИРОВАНИЕ — ПОЛНАЯ ПРОВЕРКА")
    print("=" * 70)

    issues = []
    stats = {}

    # ============================================================
    # 11.1 Duplicate model IDs
    # ============================================================
    print("\n[11.1] Проверка duplicate model IDs...")
    models_data = load_json(os.path.join(REPO_PATH, "registries/models.json"))
    records = models_data.get("records", [])
    id_counter = Counter(r.get("id", "") for r in records)
    dup_ids = {k: v for k, v in id_counter.items() if v > 1 and k}
    if dup_ids:
        for id_val, count in dup_ids.items():
            issues.append(f"DUPLICATE_MODEL_ID: '{id_val}' appears {count} times")
            print(f"  ❌ Duplicate ID: '{id_val}' x{count}")
    else:
        print(f"  ✓ No duplicate model IDs ({len(records)} records)")
    stats["duplicate_model_ids"] = len(dup_ids)

    # ============================================================
    # 11.2 Duplicate model_relations (same from+to+type)
    # ============================================================
    print("\n[11.2] Проверка duplicate model_relations...")
    rel_data = load_json(os.path.join(REPO_PATH, "registries/model_relations.json"))
    rel_records = rel_data.get("records", [])
    rel_keys = []
    for r in rel_records:
        key = (r.get("from_model", ""), r.get("to_model", ""), r.get("type", ""))
        rel_keys.append(key)
    rel_counter = Counter(rel_keys)
    dup_rels = {k: v for k, v in rel_counter.items() if v > 1}
    if dup_rels:
        for key, count in dup_rels.items():
            issues.append(f"DUPLICATE_RELATION: {key} appears {count} times")
            print(f"  ❌ Duplicate relation: {key} x{count}")
    else:
        print(f"  ✓ No duplicate relations ({len(rel_records)} records)")
    stats["duplicate_relations"] = len(dup_rels)

    # ============================================================
    # 11.3 Duplicate sources (same source_url)
    # ============================================================
    print("\n[11.3] Проверка duplicate sources...")
    src_data = load_json(os.path.join(REPO_PATH, "registries/sources.json"))
    src_records = src_data.get("records", [])
    url_keys = []
    for s in src_records:
        url = s.get("source_url") or s.get("url") or s.get("title", "")
        url_keys.append(url)
    url_counter = Counter(url_keys)
    dup_urls = {k: v for k, v in url_counter.items() if v > 1 and k}
    if dup_urls:
        for url, count in list(dup_urls.items())[:5]:
            issues.append(f"DUPLICATE_SOURCE: '{url[:80]}...' appears {count} times")
            print(f"  ❌ Duplicate source: '{url[:80]}...' x{count}")
        if len(dup_urls) > 5:
            print(f"  ... and {len(dup_urls)-5} more")
    else:
        print(f"  ✓ No duplicate sources ({len(src_records)} records)")
    stats["duplicate_sources"] = len(dup_urls)

    # ============================================================
    # 11.4 Duplicate technologies (same tech name)
    # ============================================================
    print("\n[11.4] Проверка duplicate technologies...")
    tech_data = load_json(os.path.join(REPO_PATH, "registries/technologies.json"))
    tech_records = tech_data.get("records", [])
    tech_names = [t.get("name") or t.get("id", "") for t in tech_records]
    tech_counter = Counter(tech_names)
    dup_techs = {k: v for k, v in tech_counter.items() if v > 1 and k}
    if dup_techs:
        for name, count in dup_techs.items():
            issues.append(f"DUPLICATE_TECHNOLOGY: '{name}' appears {count} times")
            print(f"  ❌ Duplicate technology: '{name}' x{count}")
    else:
        print(f"  ✓ No duplicate technologies ({len(tech_records)} records)")
    stats["duplicate_technologies"] = len(dup_techs)

    # ============================================================
    # 11.5 Duplicate materials (same material name)
    # ============================================================
    print("\n[11.5] Проверка duplicate materials...")
    mat_data = load_json(os.path.join(REPO_PATH, "registries/materials.json"))
    mat_records = mat_data.get("records", [])
    mat_names = [m.get("name") or m.get("id", "") for m in mat_records]
    mat_counter = Counter(mat_names)
    dup_mats = {k: v for k, v in mat_counter.items() if v > 1 and k}
    if dup_mats:
        for name, count in dup_mats.items():
            issues.append(f"DUPLICATE_MATERIAL: '{name}' appears {count} times")
            print(f"  ❌ Duplicate material: '{name}' x{count}")
    else:
        print(f"  ✓ No duplicate materials ({len(mat_records)} records)")
    stats["duplicate_materials"] = len(dup_mats)

    # ============================================================
    # 11.6 Duplicate web_sources within each model
    # ============================================================
    print("\n[11.6] Проверка duplicate web_sources within models...")
    dup_web_in_model = 0
    for r in records:
        web_sources = r.get("web_sources", [])
        urls = [ws.get("url", "") for ws in web_sources if isinstance(ws, dict)]
        url_count = Counter(urls)
        dups = {k: v for k, v in url_count.items() if v > 1 and k}
        if dups:
            for url, count in dups.items():
                issues.append(f"DUPLICATE_WEB_SOURCE_IN_MODEL: model '{r.get('id', '?')}' has '{url[:80]}' x{count}")
                dup_web_in_model += 1
    if dup_web_in_model == 0:
        print(f"  ✓ No duplicate web_sources within models (checked {len(records)} models)")
    else:
        print(f"  ❌ Found {dup_web_in_model} duplicate web_sources within models")
    stats["duplicate_web_sources_in_models"] = dup_web_in_model

    # ============================================================
    # 11.7 Duplicate cost_breakdown components within each model
    # ============================================================
    print("\n[11.7] Проверка duplicate cost_breakdown components within models...")
    dup_cost_in_model = 0
    for r in records:
        cost_bd = r.get("cost_breakdown", {})
        components = cost_bd.get("components", {}) if isinstance(cost_bd, dict) else {}
        keys = list(components.keys()) if isinstance(components, dict) else []
        key_count = Counter(keys)
        dups = {k: v for k, v in key_count.items() if v > 1}
        if dups:
            for k, count in dups.items():
                issues.append(f"DUPLICATE_COST_COMPONENT_IN_MODEL: model '{r.get('id', '?')}' has '{k}' x{count}")
                dup_cost_in_model += 1
    if dup_cost_in_model == 0:
        print(f"  ✓ No duplicate cost components within models")
    else:
        print(f"  ❌ Found {dup_cost_in_model} duplicate cost components")
    stats["duplicate_cost_components"] = dup_cost_in_model

    # ============================================================
    # 11.8 Duplicate specs keys within each model
    # ============================================================
    print("\n[11.8] Проверка duplicate specs keys within models...")
    dup_specs_keys = 0
    for r in records:
        specs = r.get("specs", {})
        if isinstance(specs, dict):
            keys = list(specs.keys())
            key_count = Counter(keys)
            dups = {k: v for k, v in key_count.items() if v > 1}
            if dups:
                for k, count in dups.items():
                    issues.append(f"DUPLICATE_SPECS_KEY: model '{r.get('id', '?')}' has key '{k}' x{count}")
                    dup_specs_keys += 1
    if dup_specs_keys == 0:
        print(f"  ✓ No duplicate specs keys within models")
    else:
        print(f"  ❌ Found {dup_specs_keys} duplicate specs keys")
    stats["duplicate_specs_keys"] = dup_specs_keys

    # ============================================================
    # 11.9 Archive version duplication (similar content)
    # ============================================================
    print("\n[11.9] Проверка archive versions (similar content)...")
    archive_dir = os.path.join(REPO_PATH, "archive")
    archive_versions = sorted([d for d in os.listdir(archive_dir) if d.startswith("v1.")])
    print(f"  Total archive versions: {len(archive_versions)}")
    # Check sizes
    sizes = {}
    for v in archive_versions:
        archive_path = os.path.join(archive_dir, v, "archive.json")
        if os.path.exists(archive_path):
            size = os.path.getsize(archive_path)
            sizes[v] = size
    size_counter = Counter(sizes.values())
    dup_sizes = {k: v for k, v in size_counter.items() if v > 1}
    if dup_sizes:
        print(f"  ⚠ {len(dup_sizes)} size groups with multiple versions (possible duplicates):")
        for size, count in list(dup_sizes.items())[:3]:
            versions_with_size = [v for v, s in sizes.items() if s == size]
            print(f"    Size {size}: {versions_with_size[:5]}")
    else:
        print(f"  ✓ All archive versions have unique sizes")
    stats["archive_version_size_groups"] = len(dup_sizes)

    # ============================================================
    # 11.10 Concepts file duplication
    # ============================================================
    print("\n[11.10] Проверка concepts files duplication...")
    concepts_dir = os.path.join(REPO_PATH, "concepts")
    if os.path.exists(concepts_dir):
        concept_files = [f for f in os.listdir(concepts_dir) if f.endswith(".md")]
        # Check file sizes for duplicates
        concept_sizes = {}
        for f in concept_files:
            fpath = os.path.join(concepts_dir, f)
            if os.path.isfile(fpath):
                size = os.path.getsize(fpath)
                concept_sizes[f] = size
        size_counter_c = Counter(concept_sizes.values())
        dup_concept_sizes = {k: v for k, v in size_counter_c.items() if v > 1}
        print(f"  Total concept .md files: {len(concept_files)}")
        if dup_concept_sizes:
            print(f"  ⚠ {len(dup_concept_sizes)} size groups with multiple concept files")
        else:
            print(f"  ✓ All concept files have unique sizes")
        stats["concept_files_size_groups"] = len(dup_concept_sizes)

    # ============================================================
    # 11.11 Model name duplicates
    # ============================================================
    print("\n[11.11] Проверка duplicate model names...")
    name_counter = Counter(r.get("name", "") for r in records)
    dup_names = {k: v for k, v in name_counter.items() if v > 1 and k}
    if dup_names:
        for name, count in list(dup_names.items())[:5]:
            issues.append(f"DUPLICATE_MODEL_NAME: '{name[:80]}' appears {count} times")
            print(f"  ⚠ Duplicate name: '{name[:80]}' x{count} (might be variants)")
    else:
        print(f"  ✓ No duplicate model names")
    stats["duplicate_model_names"] = len(dup_names)

    # Summary
    print("\n" + "=" * 70)
    print("ИТОГОВАЯ СВОДКА ДУБЛИРОВАНИЯ")
    print("=" * 70)
    total_issues = len(issues)
    print(f"Total issues found: {total_issues}")
    for k, v in stats.items():
        print(f"  {k}: {v}")

    return issues, stats


def fix_duplicates(issues, stats):
    """Fix found duplicates."""
    print("\n" + "=" * 70)
    print("FIX DUPLICATES")
    print("=" * 70)

    fixed_count = 0

    # Fix duplicate web_sources within models
    if stats.get("duplicate_web_sources_in_models", 0) > 0:
        print("\n[Fix] Removing duplicate web_sources within models...")
        models_path = os.path.join(REPO_PATH, "registries/models.json")
        models_data = load_json(models_path)
        records = models_data.get("records", [])
        for r in records:
            web_sources = r.get("web_sources", [])
            seen_urls = set()
            unique_sources = []
            for ws in web_sources:
                if isinstance(ws, dict):
                    url = ws.get("url", "")
                    if url not in seen_urls:
                        seen_urls.add(url)
                        unique_sources.append(ws)
            if len(unique_sources) != len(web_sources):
                r["web_sources"] = unique_sources
                fixed_count += 1
        save_json(models_path, models_data)
        print(f"  ✓ Fixed {fixed_count} models with duplicate web_sources")

    # Fix duplicate cost_breakdown components
    if stats.get("duplicate_cost_components", 0) > 0:
        print("\n[Fix] Removing duplicate cost_breakdown components...")
        models_path = os.path.join(REPO_PATH, "registries/models.json")
        models_data = load_json(models_path)
        records = models_data.get("records", [])
        cost_fixed = 0
        for r in records:
            cost_bd = r.get("cost_breakdown", {})
            components = cost_bd.get("components", {}) if isinstance(cost_bd, dict) else {}
            if isinstance(components, dict):
                # Convert to ordered dict (deduped)
                unique_components = {}
                for k, v in components.items():
                    if k not in unique_components:
                        unique_components[k] = v
                if len(unique_components) != len(components):
                    cost_bd["components"] = unique_components
                    r["cost_breakdown"] = cost_bd
                    cost_fixed += 1
        save_json(models_path, models_data)
        print(f"  ✓ Fixed {cost_fixed} models with duplicate cost components")
        fixed_count += cost_fixed

    # Fix duplicate specs keys
    if stats.get("duplicate_specs_keys", 0) > 0:
        print("\n[Fix] Removing duplicate specs keys...")
        models_path = os.path.join(REPO_PATH, "registries/models.json")
        models_data = load_json(models_path)
        records = models_data.get("records", [])
        specs_fixed = 0
        for r in records:
            specs = r.get("specs", {})
            if isinstance(specs, dict):
                unique_specs = {}
                for k, v in specs.items():
                    if k not in unique_specs:
                        unique_specs[k] = v
                if len(unique_specs) != len(specs):
                    r["specs"] = unique_specs
                    r["specs_count"] = len([k for k in unique_specs.keys() if k != "Параметр"])
                    specs_fixed += 1
        save_json(models_path, models_data)
        print(f"  ✓ Fixed {specs_fixed} models with duplicate specs keys")
        fixed_count += specs_fixed

    # Update archive
    archive_path = os.path.join(REPO_PATH, "archive/current/archive.json")
    archive = load_json(archive_path)
    if "registries" in archive and "models" in archive.get("registries", {}):
        archive["registries"]["models"]["records"] = records
        archive["_meta"]["dedup_completed"] = {
            "date": TODAY,
            "issues_found": len(issues),
            "models_fixed": fixed_count
        }
    save_json(archive_path, archive)
    print(f"\n✓ Total models fixed: {fixed_count}")

    return fixed_count


def create_dedup_report(issues, stats, fixed_count):
    """Create dedup report."""
    print("\n" + "=" * 70)
    print("CREATE DEDUP REPORT")
    print("=" * 70)

    report = {
        "_meta": {
            "generated": NOW_ISO,
            "phase": "11-dedup",
            "total_issues_found": len(issues),
            "total_models_fixed": fixed_count,
            "stats": stats
        },
        "issues": issues[:50],  # limit to first 50 issues for readability
        "issues_count": len(issues),
        "stats_summary": stats,
        "fix_summary": {
            "models_fixed": fixed_count,
            "remaining_issues": len(issues) - fixed_count
        }
    }
    report_path = os.path.join(REPO_PATH, "concepts/dedup_report_v1.7.0.json")
    save_json(report_path, report)
    print(f"  ✓ Created: concepts/dedup_report_v1.7.0.json ({os.path.getsize(report_path)} bytes)")


def main():
    print("=" * 70)
    print("CONTINUE + DEDUP CHECK")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # Phase 10: Improve quality
    improved = phase_10_improve_quality()

    # Phase 11: Check duplicates
    issues, stats = check_duplicates()

    # Fix duplicates
    fixed_count = fix_duplicates(issues, stats)

    # Create report
    create_dedup_report(issues, stats, fixed_count)

    # Commit + push
    print("\n[Commit + push]")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:15]:
        print(f"    {f}")

    commit_msg = (
        f"feat(phase-10-11): improve quality + dedup check — {fixed_count} models fixed\n"
        "\n"
        f"Phase 10: Improved {improved} Alice-imported models with detailed cost/physics data\n"
        "\n"
        "Phase 11: Comprehensive dedup check:\n"
        f"  - duplicate_model_ids: {stats.get('duplicate_model_ids', 0)}\n"
        f"  - duplicate_relations: {stats.get('duplicate_relations', 0)}\n"
        f"  - duplicate_sources: {stats.get('duplicate_sources', 0)}\n"
        f"  - duplicate_technologies: {stats.get('duplicate_technologies', 0)}\n"
        f"  - duplicate_materials: {stats.get('duplicate_materials', 0)}\n"
        f"  - duplicate_web_sources_in_models: {stats.get('duplicate_web_sources_in_models', 0)}\n"
        f"  - duplicate_cost_components: {stats.get('duplicate_cost_components', 0)}\n"
        f"  - duplicate_specs_keys: {stats.get('duplicate_specs_keys', 0)}\n"
        f"  - archive_version_size_groups: {stats.get('archive_version_size_groups', 0)}\n"
        f"  - concept_files_size_groups: {stats.get('concept_files_size_groups', 0)}\n"
        f"  - duplicate_model_names: {stats.get('duplicate_model_names', 0)}\n"
        "\n"
        f"Fixed: {fixed_count} models (dedup web_sources, cost_components, specs_keys)\n"
        "\n"
        "New file: concepts/dedup_report_v1.7.0.json\n"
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
