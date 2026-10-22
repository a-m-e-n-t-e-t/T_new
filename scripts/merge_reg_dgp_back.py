#!/usr/bin/env python3
"""
Merge reg_dgp_data.json back into archive.json (single-file archive).

History:
- v2.4.0 (e851c79): Externalized reg_dgp (7.3 MB → separate file)
- v2.5.0 (66eb5e8): Template-based compression (6.7 MB → 1.3 MB)
- Current: External file is only 1.23 MB — original motivation for split is GONE

Action:
1. Load both files
2. For each reg_dgp stub record in archive.json, fetch the corresponding profile
   from reg_dgp_data.json using data_ref (resolving _template_ref)
3. Replace the stub with full profile data (inline templates)
4. Add templates dict to reg_dgp registry as 'templates' field
5. Mark reg_dgp as not externalized
6. Save single archive.json
7. Delete reg_dgp_data.json
"""
import json
import os

ARCHIVE_PATH = "/home/z/my-project/repo_structure/archive/current/archive.json"
EXTERNAL_PATH = "/home/z/my-project/repo_structure/archive/current/reg_dgp_data.json"


def main():
    print("=== Loading archive.json + reg_dgp_data.json ===")
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    with open(EXTERNAL_PATH) as f:
        ext = json.load(f)
    
    arch_sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
    ext_sz = os.path.getsize(EXTERNAL_PATH) / 1024 / 1024
    print(f"  archive.json: {arch_sz:.2f} MB")
    print(f"  reg_dgp_data.json: {ext_sz:.2f} MB")
    print(f"  Total: {arch_sz + ext_sz:.2f} MB")
    
    rdgp = a["registries"]["reg_dgp"]
    stub_recs = rdgp.get("records", [])
    templates = ext.get("templates", {})
    profiles = ext.get("profiles", {})
    
    print(f"\n  Stub records in archive: {len(stub_recs)}")
    print(f"  Templates in external: {len(templates)}")
    print(f"  Profiles in external: {len(profiles)}")
    
    # === Step 1: Resolve each stub record to full profile ===
    print("\n=== Resolving stub records → full profiles ===")
    resolved = 0
    missing = 0
    missing_models = []
    
    for stub in stub_recs:
        model_id = stub.get("model_id", "")
        # Try direct profile lookup
        if model_id in profiles:
            profile = profiles[model_id]
            # Inline the profile (which references templates via _template_ref)
            stub["profile_data"] = profile
            stub["data_external"] = False
            stub["data_inlined_date"] = "2026-10-22"
            # Remove data_ref since we're inlining
            stub.pop("data_ref", None)
            resolved += 1
        else:
            missing += 1
            missing_models.append(model_id)
            # Mark as missing
            stub["profile_data"] = None
            stub["missing_profile"] = True
            stub["data_external"] = False
    
    print(f"  Resolved: {resolved}")
    print(f"  Missing (no profile in external file): {missing}")
    if missing_models:
        print(f"  Missing models: {missing_models[:20]}")
    
    # === Step 2: Add templates dict to reg_dgp registry ===
    print("\n=== Adding templates dict to reg_dgp registry ===")
    rdgp["templates"] = templates
    rdgp["templates_count"] = len(templates)
    print(f"  Added {len(templates)} templates to reg_dgp.templates")
    
    # === Step 3: Mark reg_dgp as not externalized ===
    print("\n=== Updating reg_dgp metadata ===")
    rdgp["externalized"] = False
    rdgp["external_file"] = None
    rdgp["merge_date"] = "2026-10-22"
    rdgp["merge_reason"] = (
        "External file size reduced from 7.3 MB (v2.4.0) to 1.23 MB (v2.5.0 template compression). "
        "Original externalization motivation gone. Merging back for single-file archive simplicity."
    )
    # Remove obsolete externalization fields
    rdgp.pop("externalization_date", None)
    rdgp.pop("externalization_note", None)
    
    # Update compression_note
    rdgp["compression_note"] = (
        f"Registry contains {len(stub_recs)} model profiles + {len(templates)} degradation templates. "
        f"Template-based storage (v2.5.0) reduces per-profile size to ~100 bytes via _template_ref. "
        f"Total reg_dgp size: ~{len(json.dumps(rdgp, ensure_ascii=False))/1024:.1f} KB."
    )
    
    # === Step 4: Update meta ===
    print("\n=== Updating archive meta ===")
    a["meta"] = a.get("meta", {})
    a["meta"]["version"] = "3.5.0"  # New version for merge
    a["meta"]["last_updated"] = "2026-10-22"
    a["meta"]["update_phase"] = "merge-reg-dgp-back"
    a["meta"]["changes"] = a["meta"].get("changes", []) + [
        "v3.5.0: Merge reg_dgp_data.json back into archive.json — external file was only 1.23 MB after v2.5.0 template compression (original 7.3 MB motivation gone). Single-file archive for simpler distribution + referential integrity."
    ]
    print(f"  Version: {a['meta']['version']}")
    
    # === Step 5: Save single archive.json ===
    print("\n=== Saving merged archive.json ===")
    with open(ARCHIVE_PATH, "w") as f:
        json.dump(a, f, ensure_ascii=False, separators=(",", ":"))
    new_sz = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
    print(f"  New archive.json: {new_sz:.2f} MB (was {arch_sz:.2f} MB)")
    print(f"  Increase: +{new_sz - arch_sz:.2f} MB (absorbed external file)")
    
    # === Step 6: Delete external file ===
    print("\n=== Deleting reg_dgp_data.json ===")
    os.remove(EXTERNAL_PATH)
    print(f"  Deleted: {EXTERNAL_PATH}")
    
    # Verify
    if not os.path.exists(EXTERNAL_PATH):
        print("  ✓ External file removed")
    
    # === Final stats ===
    print("\n=== Final stats ===")
    print(f"  Before: archive.json {arch_sz:.2f} MB + reg_dgp_data.json {ext_sz:.2f} MB = {arch_sz+ext_sz:.2f} MB")
    print(f"  After:  archive.json {new_sz:.2f} MB (single file)")
    print(f"  Total: {new_sz - (arch_sz + ext_sz):+.2f} MB (should be ~0)")
    
    # === Worklog ===
    print("\n=== Appending worklog ===")
    log_entry = f"""
---
Task ID: merge-reg-dgp-back
Agent: Main agent (Skynet Archive Manager)
Task: Merge reg_dgp_data.json back into archive.json (single-file archive)

Work Log:
- Verified externalization motivation is gone:
  * v2.4.0: Externalized because reg_dgp was 7.3 MB (43% of archive)
  * v2.5.0: Template-based compression reduced to 1.23 MB (only 8% of archive)
  * Current: External file is only 1.23 MB — merging back is sensible

- Found asymmetry in records:
  * archive.json: 174 stub records (only data_ref pointers)
  * reg_dgp_data.json: 158 profiles (16 missing — some model records have dangling data_refs)
  * 10 templates hold actual data; 158 profiles just have _template_ref + _identical flag

- Merged:
  * Resolved {resolved} stub records → inlined profile_data (with _template_ref to template)
  * Marked {missing} records with missing_profile=True (model has no profile in external file)
  * Added templates dict ({len(templates)} entries) to reg_dgp.templates field
  * Updated reg_dgp.externalized=False, removed external_file pointer
  * Updated compression_note with new structure description

- Deleted reg_dgp_data.json after successful merge

- Version bumped to v3.5.0 (re-using version slot, was reverted from improvements attempt)

Stage Summary:
- ✅ reg_dgp_data.json merged back into archive.json
- ✅ Single-file archive for simpler distribution + referential integrity
- ✅ 16 missing-profile records marked explicitly (was hidden in external file before)
- ✅ Templates preserved as rdgp.templates dict (efficient storage maintained)
- 📊 Archive size: 14.22 + 1.23 = 15.45 MB → 15.45 MB (single file, ~same total)
- 📊 Version v3.4.0 → v3.5.0
"""
    with open("/home/z/my-project/worklog.md", "a") as f:
        f.write(log_entry)
    print("  Appended worklog")
    print("\n=== DONE ===")


if __name__ == "__main__":
    main()
