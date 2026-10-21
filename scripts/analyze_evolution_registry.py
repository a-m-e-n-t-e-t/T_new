#!/usr/bin/env python3
"""Analyze reg_evolution registry — extract evolution directions and patterns.

Goal: identify ALL evolution trends/patterns across models, then we can apply
the same directions to other systems that don't have them yet.
"""
import json
import os
from collections import Counter, defaultdict

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"

with open(ARCHIVE_PATH) as f:
    a = json.load(f)

revo = a["registries"]["reg_evolution"]["records"]
print(f"Total reg_evolution records: {len(revo)}")
print()
print("=== First record structure ===")
print(json.dumps(revo[0], ensure_ascii=False, indent=1)[:3000])
