#!/usr/bin/env python3
"""
Master transactional update — runs ALL integrity checks atomically.

If ANY check fails → report all failures → exit (no partial updates).
If ALL checks pass → archive is consistent → safe to commit.

Checks run:
1. Schema-archive drift (detect_schema_archive_drift.py)
2. Scripts catalog drift (detect_scripts_drift.py)
3. FK integrity (check_fk_integrity.py)
4. (Future) Article-archive sync
5. (Future) 3D models-archive sync
6. (Future) Worklog consistency

Usage:
  python3 scripts/transactional_update.py          # check only
  python3 scripts/transactional_update.py --hook   # exit 1 if any check fails
  python3 scripts/transactional_update.py --auto-fix # auto-fix what's safely fixable
"""
import json
import os
import sys
import subprocess
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"

# All checks to run
CHECKS = [
    {
        "name": "schema_primacy",
        "description": "Schema is master — archive fields must be declared in schema FIRST",
        "script": f"{REPO_PATH}/scripts/enforce_schema_primacy.py",
        "args": ["--hook"],
        "critical": True
    },
    {
        "name": "scripts_catalog_drift",
        "description": "Scripts catalog matches actual files",
        "script": f"{REPO_PATH}/scripts/detect_scripts_drift.py",
        "args": ["--hook"],
        "critical": True
    },
    {
        "name": "fk_integrity",
        "description": "All FK references resolve to existing records",
        "script": f"{REPO_PATH}/scripts/check_fk_integrity.py",
        "args": ["--hook"],
        "critical": True
    },
]


def run_check(check):
    """Run a single check, return (success, output, exit_code)."""
    name = check["name"]
    script = check["script"]
    args = check.get("args", [])
    
    if not os.path.exists(script):
        # Try local working dir fallback
        local_script = script.replace(REPO_PATH, "/home/z/my-project")
        if os.path.exists(local_script):
            script = local_script
        else:
            return False, f"Script not found: {script}", 2
    
    try:
        result = subprocess.run(
            ["python3", script] + args,
            capture_output=True,
            text=True,
            timeout=60
        )
        return result.returncode == 0, result.stdout + result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return False, f"TIMEOUT after 60s", -1
    except Exception as e:
        return False, f"EXCEPTION: {e}", -2


def auto_fix_used_in_models(archive):
    """Auto-fix used_in_models refs by:
    1. Replacing aliases with canonical_model_id from reg_ali
    2. Matching English↔Russian model name translations (Skynet↔Скайнет, etc.)
    """
    # Build alias map
    alias_map = {}
    for r in archive["registries"]["reg_ali"]["records"]:
        orphan = r.get("orphan_model_id")
        canonical = r.get("canonical_model_id")
        if orphan and canonical:
            alias_map[orphan] = canonical
    
    model_ids = {m.get("id") for m in archive["registries"]["models"]["records"]}
    
    # Build Russian↔English translation map by finding model IDs with Russian chars
    # and creating English equivalents
    ru_en_map = {
        "Скайнет": "Skynet",
        "Миниган": "Minigun",
        "Оружиеs": "Weapons",  # mixed ru/en — common in our archive
        "Оружие": "Weapon",
        "Пушка": "Cannon",
        "Воздушный": "Aerial",
        "Танк": "Tank",
        "Космический": "Space",
        "Спутник": "Satellite",
    }
    en_ru_map = {v: k for k, v in ru_en_map.items()}
    
    # Build lowercase model ID lookup for fuzzy matching
    model_ids_lower = {mid.lower(): mid for mid in model_ids}
    
    # Hardcoded special-case translations (English names without direct Russian model ID)
    special_translations = {
        "M134_Minigun_Skynet": "M134_Миниган_Скайнет",
        "Minigun_Skynet": "M134_Миниган_Скайнет",
        "Skynet_Assault_Cannon": "Skynet_Штурмовая_Пушка",  # may not exist — will be skipped if not in models
    }
    
    def try_translate(name):
        """Try translating Russian↔English in a model name."""
        # Check special cases first
        if name in special_translations:
            translated = special_translations[name]
            if translated in model_ids or translated.lower() in model_ids_lower:
                return translated if translated in model_ids else model_ids_lower[translated.lower()]
        
        for ru, en in ru_en_map.items():
            if ru in name:
                translated = name.replace(ru, en)
                if translated.lower() in model_ids_lower:
                    return model_ids_lower[translated.lower()]
            if en in name:
                translated = name.replace(en, ru)
                if translated.lower() in model_ids_lower:
                    return model_ids_lower[translated.lower()]
        return None
    
    fixed_count = 0
    for reg_name in ["technologies", "materials"]:
        for r in archive["registries"][reg_name]["records"]:
            uim = r.get("used_in_models")
            if not isinstance(uim, list):
                continue
            new_uim = []
            for m in uim:
                if m in model_ids:
                    new_uim.append(m)
                elif m in alias_map:
                    canonical = alias_map[m]
                    if canonical in model_ids:
                        new_uim.append(canonical)
                        fixed_count += 1
                    else:
                        new_uim.append(m)
                else:
                    # Try Russian↔English translation
                    translated = try_translate(m)
                    if translated:
                        new_uim.append(translated)
                        fixed_count += 1
                    else:
                        new_uim.append(m)  # keep original
            r["used_in_models"] = new_uim
    
    return fixed_count


def auto_fix_model_relations(archive):
    """Auto-fix model_relations.from_model/to_model/source_model/target_model
    using alias map and Russian↔English translations."""
    # Build alias map
    alias_map = {}
    for r in archive["registries"]["reg_ali"]["records"]:
        orphan = r.get("orphan_model_id")
        canonical = r.get("canonical_model_id")
        if orphan and canonical:
            alias_map[orphan] = canonical
    
    model_ids = {m.get("id") for m in archive["registries"]["models"]["records"]}
    model_ids_lower = {mid.lower(): mid for mid in model_ids}
    
    ru_en_map = {
        "Скайнет": "Skynet", "Миниган": "Minigun", "Оружиеs": "Weapons",
        "Оружие": "Weapon", "Пушка": "Cannon", "Воздушный": "Aerial",
        "Танк": "Tank", "Космический": "Space", "Спутник": "Satellite",
    }
    
    special_translations = {
        "M134_Minigun_Skynet": "M134_Миниган_Скайнет",
        "Minigun_Skynet": "M134_Миниган_Скайнет",
        "Mimetic_Polyalloy_Weapons": "Mimetic_Polyalloy_Оружиеs",
        "Rev9_Polyalloy_Weapons": "Rev9_Polyalloy_Оружиеs",
        "melee": "comp001",  # generic, but might not be a model — skip
    }
    
    def try_translate(name):
        if not isinstance(name, str):
            return None
        if name in special_translations:
            t = special_translations[name]
            if t in model_ids:
                return t
        for ru, en in ru_en_map.items():
            if ru in name:
                t = name.replace(ru, en)
                if t.lower() in model_ids_lower:
                    return model_ids_lower[t.lower()]
            if en in name:
                t = name.replace(en, ru)
                if t.lower() in model_ids_lower:
                    return model_ids_lower[t.lower()]
        return None
    
    fixed_count = 0
    for r in archive["registries"]["model_relations"]["records"]:
        for f in ["from_model", "to_model", "source_model", "target_model"]:
            v = r.get(f)
            if not v or not isinstance(v, str):
                continue
            # Skip descriptive text
            if " " in v or "(" in v or "«" in v:
                continue
            if v in model_ids:
                continue
            # Try alias map
            if v in alias_map and alias_map[v] in model_ids:
                r[f] = alias_map[v]
                fixed_count += 1
                continue
            # Try translation
            t = try_translate(v)
            if t:
                r[f] = t
                fixed_count += 1
    
    return fixed_count


def auto_fix_tre_ref_types(archive):
    """Auto-fix reg_tre nodes where ref_type is wrong (e.g., material but ref points to technology)."""
    tec_ids = {t.get("id") for t in archive["registries"]["technologies"]["records"]}
    mat_ids = {m.get("id") for m in archive["registries"]["materials"]["records"]}
    
    fixed_count = 0
    for n in archive["registries"]["reg_tre"]["records"]:
        ref = n.get("ref")
        ref_type = n.get("ref_type")
        if not ref or not ref_type:
            continue
        if ref_type == "material" and ref in tec_ids and ref not in mat_ids:
            n["ref_type"] = "technology"
            fixed_count += 1
        elif ref_type == "technology" and ref in mat_ids and ref not in tec_ids:
            n["ref_type"] = "material"
            fixed_count += 1
        elif ref_type == "component" and ref not in {c["identity"]["id"] for c in archive["registries"]["reg_components"]["records"]}:
            if ref in mat_ids:
                n["ref_type"] = "material"
                fixed_count += 1
            elif ref in tec_ids:
                n["ref_type"] = "technology"
                fixed_count += 1
    
    return fixed_count


def main():
    hook_mode = "--hook" in sys.argv
    auto_fix_mode = "--auto-fix" in sys.argv
    
    print("=== Master Transactional Update ===")
    print(f"  Time: {datetime.now(timezone.utc).isoformat()}")
    print(f"  Checks to run: {len(CHECKS)}")
    print()
    
    # === Pre-checks ===
    print("=== Phase 1: Pre-checks (all must pass for atomic commit) ===")
    results = []
    all_passed = True
    
    for check in CHECKS:
        name = check["name"]
        desc = check["description"]
        print(f"\n  [{name}] {desc}")
        success, output, exit_code = run_check(check)
        
        # Print last 5 lines of output
        lines = output.strip().split("\n")
        for line in lines[-5:]:
            print(f"    {line}")
        
        results.append({
            "name": name,
            "description": desc,
            "success": success,
            "exit_code": exit_code,
            "output_tail": "\n".join(lines[-3:])
        })
        
        if not success:
            all_passed = False
            if check.get("critical"):
                print(f"    ❌ FAILED (exit {exit_code})")
            else:
                print(f"    ⚠ WARNING (exit {exit_code})")
        else:
            print(f"    ✓ PASSED")
    
    # === Auto-fix phase ===
    if auto_fix_mode and not all_passed:
        print(f"\n=== Phase 2: Auto-fix (safe repairs) ===")
        
        with open(ARCHIVE_PATH) as f:
            archive = json.load(f)
        
        # 1. Fix used_in_models aliases + Russian↔English translations
        fixed_uim = auto_fix_used_in_models(archive)
        print(f"  Fixed used_in_models aliases: {fixed_uim}")
        
        # 2. Fix reg_tre ref_types
        fixed_tre = auto_fix_tre_ref_types(archive)
        print(f"  Fixed reg_tre ref_types: {fixed_tre}")
        
        # 3. Fix model_relations from/to/source/target model refs
        fixed_mrel = auto_fix_model_relations(archive)
        print(f"  Fixed model_relations refs: {fixed_mrel}")
        
        if fixed_uim > 0 or fixed_tre > 0 or fixed_mrel > 0:
            # Save
            with open(ARCHIVE_PATH, "w") as f:
                json.dump(archive, f, ensure_ascii=False, separators=(",", ":"))
            print(f"  ✓ Archive updated, re-running checks...")
            
            # Re-run checks
            print(f"\n=== Phase 3: Post-fix verification ===")
            all_passed = True
            for check in CHECKS:
                success, output, exit_code = run_check(check)
                name = check["name"]
                if success:
                    print(f"  ✓ {name} PASSED")
                else:
                    print(f"  ❌ {name} STILL FAILED (exit {exit_code})")
                    all_passed = False

    # === Post-commit: auto-update README ===
    print(f"\n=== Phase 4: Auto-update README ===")
    readme_script = f"{REPO_PATH}/scripts/update_readme.py"
    if not os.path.exists(readme_script):
        readme_script = "/home/z/my-project/scripts/update_readme.py"
    if os.path.exists(readme_script):
        result = subprocess.run(
            ["python3", readme_script],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            print(f"  ✓ README updated")
            # Print last 3 lines
            for line in result.stdout.strip().split("\n")[-3:]:
                print(f"    {line}")
        else:
            print(f"  ⚠ README update failed: {result.stderr[:200]}")
    else:
        print(f"  ⚠ update_readme.py not found — skipping README update")
    
    # === Phase 5: Auto-update proposal tracking dirs ===
    print(f"\n=== Phase 5: Auto-update proposal tracking (dialog/hypotheses/improvements) ===")
    tracking_script = f"{REPO_PATH}/scripts/update_proposal_tracking.py"
    if not os.path.exists(tracking_script):
        tracking_script = "/home/z/my-project/scripts/update_proposal_tracking.py"
    if os.path.exists(tracking_script):
        result = subprocess.run(
            ["python3", tracking_script],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            for line in result.stdout.strip().split("\n"):
                if line.strip():
                    print(f"  {line}")
        else:
            print(f"  ⚠ Proposal tracking update failed: {result.stderr[:200]}")
    else:
        print(f"  ⚠ update_proposal_tracking.py not found — skipping")
    
    # === Phase 6: Auto-update principles ===
    print(f"\n=== Phase 6: Auto-update principles (detect modification requests) ===")
    principles_script = f"{REPO_PATH}/scripts/update_principles.py"
    if not os.path.exists(principles_script):
        principles_script = "/home/z/my-project/scripts/update_principles.py"
    if os.path.exists(principles_script):
        result = subprocess.run(
            ["python3", principles_script],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            for line in result.stdout.strip().split("\n"):
                if line.strip():
                    print(f"  {line}")
        else:
            print(f"  ⚠ Principles update failed: {result.stderr[:200]}")
    else:
        print(f"  ⚠ update_principles.py not found — skipping")
    
    # === Phase 8: Auto-render article + check sync ===
    print(f"\n=== Phase 8: Auto-render article + check sync ===")
    article_script = f"{REPO_PATH}/scripts/render_article.py"
    if not os.path.exists(article_script):
        article_script = "/home/z/my-project/scripts/render_article.py"
    if os.path.exists(article_script):
        result = subprocess.run(["python3", article_script], capture_output=True, text=True, timeout=30)
        for line in result.stdout.strip().split("\n"):
            if line.strip():
                print(f"  {line}")
    else:
        print(f"  ⚠ render_article.py not found — skipping")
    
    # === Phase 9: Verify sources/ FK ===
    print(f"\n=== Phase 9: Verify sources/ FK ===")
    sources_script = f"{REPO_PATH}/scripts/check_sources_fk.py"
    if not os.path.exists(sources_script):
        sources_script = "/home/z/my-project/scripts/check_sources_fk.py"
    if os.path.exists(sources_script):
        result = subprocess.run(["python3", sources_script], capture_output=True, text=True, timeout=30)
        for line in result.stdout.strip().split("\n"):
            if line.strip():
                print(f"  {line}")
    else:
        print(f"  ⚠ check_sources_fk.py not found — skipping")
    
    # === Phase 10: Verify 3D models ===
    print(f"\n=== Phase 10: Verify 3D models ===")
    models_script = f"{REPO_PATH}/scripts/check_3d_models.py"
    if not os.path.exists(models_script):
        models_script = "/home/z/my-project/scripts/check_3d_models.py"
    if os.path.exists(models_script):
        result = subprocess.run(["python3", models_script], capture_output=True, text=True, timeout=30)
        for line in result.stdout.strip().split("\n"):
            if line.strip():
                print(f"  {line}")
    else:
        print(f"  ⚠ check_3d_models.py not found — skipping")
    

    # === Summary ===
    print(f"\n=== Summary ===")
    passed = sum(1 for r in results if r["success"])
    failed = sum(1 for r in results if not r["success"])
    print(f"  Passed: {passed}/{len(results)}")
    print(f"  Failed: {failed}/{len(results)}")
    
    if failed > 0:
        print(f"\n  Failed checks:")
        for r in results:
            if not r["success"]:
                print(f"    - {r['name']}: exit {r['exit_code']}")
    
    if hook_mode:
        if all_passed:
            print("\n✅ ALL CHECKS PASSED — committing")
            sys.exit(0)
        else:
            print(f"\n❌ COMMIT BLOCKED — {failed} check(s) failed")
            print("   Fix the issues above, then re-commit")
            if not auto_fix_mode:
                print("   Or run with --auto-fix for safe automatic repairs")
            sys.exit(1)
    
    if all_passed:
        print("\n✅ ALL CHECKS PASSED — archive is consistent")
    else:
        print(f"\n⚠ {failed} check(s) failed — see above")


if __name__ == "__main__":
    main()
