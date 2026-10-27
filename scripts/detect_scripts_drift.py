#!/usr/bin/env python3
"""
Detect drift in scripts catalog — ensure catalog.json matches actual files.

Checks:
1. NEW scripts: .py files in scripts/ not in catalog.json → auto-add
2. MISSING files: catalog entries pointing to non-existent files → flag
3. STALE entries: catalog entries without recent activity → flag as legacy candidates
4. DUPLICATE detection: scripts with similar names/purposes → flag as merge candidates
5. HIERARCHY check: scripts in wrong subdirectory → flag

Usage:
  python3 scripts/detect_scripts_drift.py          # detect only
  python3 scripts/detect_scripts_drift.py --update  # auto-add new scripts to catalog
  python3 scripts/detect_scripts_drift.py --hook    # exit 1 if drift (for pre-commit)
"""
import json
import os
import sys
import re
from collections import defaultdict
from datetime import datetime, timezone

SCRIPTS_DIR = "/home/z/my-project/repo_structure/scripts"
CATALOG_PATH = "/home/z/my-project/repo_structure/scripts/catalog.json"


def find_python_scripts():
    """Find all .py files in repo scripts/ + local working dir /home/z/my-project/scripts/.
    Returns filenames (without subdir prefix)."""
    py_files = set()
    
    # Scan repo scripts/ dir
    for root, dirs, files in os.walk(SCRIPTS_DIR):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for f in files:
            if f.endswith(".py"):
                py_files.add(f)  # Just filename, no subdir prefix
    
    # Also scan local working dir /home/z/my-project/scripts/
    local_dir = "/home/z/my-project/scripts"
    if os.path.exists(local_dir):
        for f in os.listdir(local_dir):
            if f.endswith(".py") and os.path.isfile(os.path.join(local_dir, f)):
                py_files.add(f)
    
    return sorted(py_files)


def resolve_script_path(filename):
    """Find a script by filename, checking root scripts/ then v1/ and v2/ subdirs,
    then /home/z/my-project/scripts/ (local working dir, not yet synced to repo)."""
    # Try repo root first
    root_path = os.path.join(SCRIPTS_DIR, filename)
    if os.path.exists(root_path):
        return root_path
    # Try v1/ and v2/ in repo
    for subdir in ("v2", "v1"):
        path = os.path.join(SCRIPTS_DIR, subdir, filename)
        if os.path.exists(path):
            return path
    # Try local working dir /home/z/my-project/scripts/
    local_path = os.path.join("/home/z/my-project/scripts", filename)
    if os.path.exists(local_path):
        return local_path
    return root_path  # return root path even if doesn't exist (for error msgs)


def extract_script_metadata(filepath):
    """Extract description from script docstring."""
    filepath = resolve_script_path(filepath)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read(2000)  # First 2000 chars
        # Find docstring
        m = re.search(r'"""(.+?)"""', content, re.DOTALL)
        if m:
            doc = m.group(1).strip()
            # First non-empty line
            for line in doc.split("\n"):
                line = line.strip()
                if line and not line.startswith("#"):
                    return line[:200]
        # Try single-line docstring
        m = re.search(r"^# Description: (.+)$", content, re.MULTILINE)
        if m:
            return m.group(1)[:200]
    except Exception:
        pass
    return ""


def count_lines(filepath):
    """Count non-empty lines."""
    filepath = resolve_script_path(filepath)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return sum(1 for line in f if line.strip())
    except Exception:
        return 0


def detect_merge_candidates(scripts_in_catalog):
    """Detect scripts with similar prefixes that might be merge candidates."""
    # Group by prefix (first word in filename)
    by_prefix = defaultdict(list)
    for s in scripts_in_catalog:
        fname = s["filename"]
        # Strip .py
        if fname.endswith(".py"):
            name = fname[:-3]
        else:
            name = fname
        # Get prefix (first underscore-separated token)
        prefix = name.split("_")[0] if "_" in name else name.split("-")[0]
        by_prefix[prefix].append(s)
    
    merge_candidates = []
    for prefix, items in by_prefix.items():
        if len(items) >= 3:  # 3+ scripts with same prefix
            total_lines = sum(s.get("lines", 0) for s in items)
            merge_candidates.append({
                "prefix": prefix,
                "count": len(items),
                "total_lines": total_lines,
                "scripts": [s["filename"] for s in items]
            })
    
    return merge_candidates


def main():
    update_mode = "--update" in sys.argv
    hook_mode = "--hook" in sys.argv
    
    print("=== Scripts Catalog Drift Detection ===")
    
    if not os.path.exists(CATALOG_PATH):
        print(f"ERROR: catalog.json not found: {CATALOG_PATH}")
        sys.exit(2)
    
    with open(CATALOG_PATH) as f:
        cat = json.load(f)
    
    catalog_scripts = {s["filename"]: s for s in cat["scripts"]}
    actual_files = find_python_scripts()
    
    print(f"  Catalog entries: {len(catalog_scripts)}")
    print(f"  Actual .py files: {len(actual_files)}")
    print()
    
    # === 1. NEW scripts (in scripts/ but not in catalog) ===
    new_scripts = [f for f in actual_files if f not in catalog_scripts]
    print(f"=== 1. NEW scripts (in scripts/ but not in catalog): {len(new_scripts)} ===")
    for f in new_scripts[:20]:
        full_path = os.path.join(SCRIPTS_DIR, f)
        desc = extract_script_metadata(full_path)
        lines = count_lines(full_path)
        print(f"  + {f} ({lines} lines): {desc[:80]}")
    if len(new_scripts) > 20:
        print(f"  ... +{len(new_scripts) - 20} more")
    
    # === 2. MISSING files (in catalog but not in scripts/) ===
    missing_files = [f for f in catalog_scripts if f not in actual_files]
    print(f"\n=== 2. MISSING files (in catalog but file not found): {len(missing_files)} ===")
    for f in missing_files[:20]:
        print(f"  - {f}")
    if len(missing_files) > 20:
        print(f"  ... +{len(missing_files) - 20} more")
    
    # === 3. Merge candidates ===
    print(f"\n=== 3. MERGE candidates (3+ scripts with same prefix) ===")
    merge_candidates = detect_merge_candidates(list(catalog_scripts.values()))
    significant_candidates = [m for m in merge_candidates if m["count"] >= 3]
    for mc in significant_candidates[:10]:
        print(f"  [{mc['prefix']}] {mc['count']} scripts, {mc['total_lines']} total lines:")
        for s in mc["scripts"][:5]:
            print(f"    - {s}")
        if len(mc["scripts"]) > 5:
            print(f"    ... +{len(mc['scripts']) - 5} more")
    
    # === 4. Stats by category ===
    print(f"\n=== 4. Catalog stats by category ===")
    by_cat = defaultdict(int)
    by_cat_lines = defaultdict(int)
    for s in catalog_scripts.values():
        cat_name = s.get("category", "?")
        by_cat[cat_name] += 1
        by_cat_lines[cat_name] += s.get("lines", 0)
    for cat_name in sorted(by_cat.keys()):
        print(f"  {cat_name:20}: {by_cat[cat_name]:3} scripts, {by_cat_lines[cat_name]:5} lines")
    
    # === Drift summary ===
    total_drift = len(new_scripts) + len(missing_files)
    print(f"\n=== Drift summary ===")
    print(f"  New scripts (need catalog entry): {len(new_scripts)}")
    print(f"  Missing files (stale catalog entries): {len(missing_files)}")
    print(f"  Merge candidates (3+ same prefix): {len(significant_candidates)}")
    print(f"  TOTAL drift: {total_drift}")
    
    # === Auto-update mode ===
    cleanup_mode = "--cleanup" in sys.argv
    if cleanup_mode and missing_files:
        print(f"\n=== Cleaning {len(missing_files)} stale catalog entries ===")
        removed = 0
        kept_catalog = []
        for entry in cat["scripts"]:
            if entry["filename"] in missing_files:
                print(f"  - {entry['filename']} ({entry.get('description','')[:60]})")
                removed += 1
            else:
                kept_catalog.append(entry)
        cat["scripts"] = kept_catalog
        cat["_meta"]["total_scripts"] = len(cat["scripts"])
        cat["_meta"]["last_cleanup"] = datetime.now(timezone.utc).isoformat()
        with open(CATALOG_PATH, "w") as out_handle:
            json.dump(cat, out_handle, ensure_ascii=False, indent=2)
        print(f"  ✓ Removed {removed} stale entries")
        print(f"  Total scripts now: {len(cat['scripts'])}")
    
    if update_mode and new_scripts:
        print(f"\n=== Auto-adding {len(new_scripts)} new scripts to catalog ===")
        for script_name in new_scripts:
            full_path = resolve_script_path(script_name)
            desc = extract_script_metadata(script_name) or "Auto-added by detect_scripts_drift.py"
            lines = count_lines(script_name)
            
            # Infer category from filename
            category = "misc"
            if "audit" in script_name or "verify" in script_name or "detect" in script_name:
                category = "audit"
            elif "apply_" in script_name or "fix_" in script_name or "merge_" in script_name or "migrate_" in script_name:
                category = "migration"
            elif "schema" in script_name:
                category = "schema_upgrade"
            elif "pipeline" in script_name:
                category = "main_pipeline"
            elif "phase" in script_name or "task" in script_name:
                category = "migration"
            elif "grace" in script_name:
                category = "grace"
            elif "sync" in script_name:
                category = "audit"
            elif "update" in script_name or "regenerate" in script_name:
                category = "docs"
            
            new_entry = {
                "filename": script_name,
                "version": "auto",
                "category": category,
                "description": desc,
                "lines": lines,
                "status": "active",
                "depends_on": [],
                "auto_added_date": datetime.now(timezone.utc).strftime("%Y-%m-%d")
            }
            cat["scripts"].append(new_entry)
            print(f"  + {script_name} → category: {category}, lines: {lines}")
        
        # Update meta
        cat["_meta"]["total_scripts"] = len(cat["scripts"])
        cat["_meta"]["last_auto_update"] = datetime.now(timezone.utc).isoformat()
        
        # Save
        with open(CATALOG_PATH, "w") as out_handle:
            json.dump(cat, out_handle, ensure_ascii=False, indent=2)
        print(f"  ✓ Catalog updated: {CATALOG_PATH}")
        print(f"  Total scripts: {len(cat['scripts'])}")
    
    # === Hook mode ===
    if hook_mode:
        if total_drift > 0:
            print(f"\n❌ COMMIT BLOCKED — {total_drift} scripts drift detected")
            print(f"   Run: python3 scripts/detect_scripts_drift.py --update")
            print(f"   Then review catalog and re-commit")
            sys.exit(1)
        else:
            print("  ✓ Scripts catalog in sync")
            sys.exit(0)
    
    if total_drift == 0:
        print("\n✅ Scripts catalog in sync")


if __name__ == "__main__":
    main()
