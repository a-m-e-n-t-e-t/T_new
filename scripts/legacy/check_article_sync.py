#!/usr/bin/env python3
"""
Check article/ sync with archive.
Verifies article/current/article.md exists and is not stale (older than archive).

Phase 8 check in transactional_update.py.
"""
import json
import os
import sys
from datetime import datetime

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"
ARTICLE_PATH = f"{REPO_PATH}/article/current/article.md"


def main():
    print("=== Phase 8: Verify article/ sync ===")
    
    if not os.path.exists(ARTICLE_PATH):
        print(f"  ⚠ article/current/article.md not found — needs render")
        if "--hook" in sys.argv:
            sys.exit(0)  # WARNING, not critical
        return
    
    # Check if article is stale (older than archive)
    arch_mtime = os.path.getmtime(ARCHIVE_PATH)
    art_mtime = os.path.getmtime(ARTICLE_PATH)
    
    if art_mtime < arch_mtime:
        print(f"  ⚠ article is STALE (older than archive) — needs re-render")
        if "--hook" in sys.argv:
            sys.exit(0)  # WARNING
    else:
        sz = os.path.getsize(ARTICLE_PATH) / 1024
        print(f"  ✓ article is current ({sz:.1f} KB)")
    
    if "--hook" in sys.argv:
        sys.exit(0)


if __name__ == "__main__":
    main()
