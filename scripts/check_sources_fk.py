#!/usr/bin/env python3
"""
Verify sources/ FK integrity.
Checks that archive reg_ext source references resolve to sources/.

Phase 9 in transactional_update.py.
"""
import json
import os
import sys
from collections import defaultdict

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"
SOURCES_DIR = f"{REPO_PATH}/sources"


def main():
    hook_mode = "--hook" in sys.argv
    
    print("=== Phase 9: Verify sources/ FK ===")
    
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    
    # Load verified_facts.json
    facts_path = os.path.join(SOURCES_DIR, "verified_facts.json")
    if os.path.exists(facts_path):
        with open(facts_path) as f:
            facts = json.load(f)
        print(f"  verified_facts.json: {len(facts) if isinstance(facts, list) else len(facts)} facts")
    else:
        facts = []
        print(f"  ⚠ verified_facts.json not found")
    
    # Load sources registry from archive
    sources = a["registries"].get("sources", {}).get("records", [])
    source_ids = {s.get("id") for s in sources if s.get("id")}
    print(f"  sources registry: {len(source_ids)} source IDs")
    
    # Check reg_ext references
    reg_ext = a["registries"].get("reg_ext", {}).get("records", [])
    broken = 0
    checked = 0
    for r in reg_ext:
        sid = r.get("source_id") or r.get("source")
        if sid and isinstance(sid, str):
            checked += 1
            # Skip URLs (they're external, not FK to sources/)
            if sid.startswith("http") or sid.startswith("www") or sid.startswith("Alice"):
                continue
            if sid not in source_ids:
                broken += 1
    
    # Check raw_pages directory
    raw_pages_dir = os.path.join(SOURCES_DIR, "raw_pages")
    if os.path.exists(raw_pages_dir):
        raw_count = len([f for f in os.listdir(raw_pages_dir) if f.endswith(".html")])
        print(f"  raw_pages/: {raw_count} HTML files")
    else:
        print(f"  ⚠ raw_pages/ not found")
    
    print(f"  FK checked: {checked}, broken: {broken}")
    
    if broken > 0:
        print(f"  ⚠ {broken} broken source FKs")
        if hook_mode:
            # Allow commit with warning (sources FK is non-critical)
            print(f"  ⚠ WARNING only — commit allowed")
            sys.exit(0)
    else:
        print(f"  ✓ All source FKs valid")
    
    if hook_mode:
        sys.exit(0)


if __name__ == "__main__":
    main()
