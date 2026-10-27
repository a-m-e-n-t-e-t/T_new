#!/usr/bin/env python3
"""
Verify 3D model files match archive models.
Checks that each model in archive has a corresponding .glb file in 3d_models/.

Phase 10 in transactional_update.py.
"""
import json
import os
import sys

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"
MODELS_DIR = f"{REPO_PATH}/3d_models"


def main():
    hook_mode = "--hook" in sys.argv
    
    print("=== Phase 10: Verify 3D models ===")
    
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    
    models = a["registries"]["models"]["records"]
    model_ids = {m.get("id") for m in models if m.get("id")}
    print(f"  Archive models: {len(model_ids)}")
    
    if not os.path.exists(MODELS_DIR):
        print(f"  ⚠ 3d_models/ not found")
        if hook_mode:
            sys.exit(0)
        return
    
    # Get GLB files
    glb_files = set()
    for f in os.listdir(MODELS_DIR):
        if f.endswith(".glb"):
            # Remove .glb extension
            model_file_id = f[:-4]
            glb_files.add(model_file_id)
    
    print(f"  3D model files (.glb): {len(glb_files)}")
    
    # Check coverage
    missing = model_ids - glb_files
    extra = glb_files - model_ids
    
    if missing:
        print(f"  ⚠ {len(missing)} models without 3D file:")
        for mid in sorted(missing)[:10]:
            print(f"    - {mid}")
        if len(missing) > 10:
            print(f"    ... +{len(missing) - 10} more")
    else:
        print(f"  ✓ All {len(model_ids)} models have 3D files")
    
    if extra:
        print(f"  ℹ {len(extra)} extra 3D files (no matching model in archive)")
    
    total_size = sum(os.path.getsize(os.path.join(MODELS_DIR, f)) for f in os.listdir(MODELS_DIR) if f.endswith(".glb"))
    print(f"  Total GLB size: {total_size/1024/1024:.1f} MB")
    
    if hook_mode:
        # Missing 3D models is WARNING, not CRITICAL
        sys.exit(0)


if __name__ == "__main__":
    main()
