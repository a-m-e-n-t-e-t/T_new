# Scripts — Skynet Archive Manager v5.0

## Unified Entry Points (NEW — 2026-10-23)

These unified scripts replace multiple legacy scripts with `--flag` dispatchers:

| Unified Script | Replaces | Usage |
|---|---|---|
| `apply_verification.py` | 5 round scripts (round1-4 + models) | `--round all\|1\|2\|3\|4` or `--list` |
| `verify.py` | 4 target scripts (models, stirling, flexures, v5_flexures) | `--target models\|stirling\|flexures\|v5_flexures\|all` |
| `check_unverified.py` | 2 check scripts (ascending, components) | `--mode ascending\|components\|all` |
| `inherit_verification.py` | 3 inheritance scripts | `--direction ascending\|weakest_link\|weakest_link_lifetime\|all` |
| `evolution_manager.py` | 7 evolution scripts | `--action supersede\|transitions\|diffs\|move_to_archive\|move_v5\|delete_comp\|replace_TiN\|all` |
| `sync.py` | 7 sync scripts | `--mode full\|scripts_github\|scripts_repo\|conversation\|dialog_worklog\|autosync\|article\|all` |
| `dialog_manager.py` | 4 dialog management scripts | `--action optimize\|scan_principles\|sync_worklog\|migrate_to_counter\|all` |

## Helper Scripts

| Script | Purpose |
|---|---|
| `should_i_create_new_script.py` | Check if new script should be created or existing extended (prevents duplication) |
| `process_message.py` | Main entry point for processing user messages (pre-check + capture + git sync) |
| `capture_dialog_iteration.py` | Record dialog iteration to `dialog/{date}/{NNN}.md` |
| `autosync_helper.py` | Drift detection between files and session_context.json |

## Pipeline

| Script | Status |
|---|---|
| `v2/pipeline_v3.py` | **CURRENT** (schema-driven, 11 phases) |
| `v1/message_pipeline.py` | DEPRECATED (legacy) |
| `v2/pipeline_v2.py` | DEPRECATED |
| `v2/recovery_pipeline_v2.py` | DEPRECATED |

## Legacy Scripts

23 old scripts have been moved to `scripts/legacy/` directory.
They are still functional and called by unified scripts via subprocess.
New development should use unified scripts instead.

## Directory Structure

```
scripts/
├── apply_verification.py          # ← UNIFIED (merged 5 scripts)
├── verify.py                      # ← UNIFIED (merged 4 scripts)
├── check_unverified.py            # ← UNIFIED (merged 2 scripts)
├── inherit_verification.py        # ← UNIFIED (merged 3 scripts)
├── evolution_manager.py           # ← UNIFIED (merged 7 scripts)
├── sync.py                        # ← UNIFIED (merged 7 scripts)
├── dialog_manager.py              # ← UNIFIED (merged 4 scripts)
├── should_i_create_new_script.py  # ← HELPER (prevents script duplication)
├── process_message.py             # ← MAIN ENTRY POINT
├── capture_dialog_iteration.py    # ← DIALOG CAPTURE
├── autosync_helper.py             # ← DRIFT CHECK
├── v1/                            # Version 1 (legacy pipeline)
├── v2/                            # Version 2 (current pipeline_v3.py)
├── legacy/                        # 23 old scripts (called by unified scripts)
├── catalog.json                   # Scripts catalog
└── README.md                      # This file
```

## Script Reduction Summary

| Metric | Before | After | Δ |
|---|---|---|---|
| Total scripts (repo_structure) | 59 | 36 visible + 23 legacy | -23 visible |
| Verification group | 21 | 2 (apply_verification.py + verify.py) | -19 |
| Evolution group | 9 | 1 (evolution_manager.py) | -8 |
| Sync group | 7 | 1 (sync.py) | -6 |
| Dialog group | 6 | 1 (dialog_manager.py) | -5 |
| Pipeline group | 4 | 1 current + 3 deprecated | -3 active |
