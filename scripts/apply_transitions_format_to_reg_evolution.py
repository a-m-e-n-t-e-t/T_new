#!/usr/bin/env python3
"""
apply_transitions_format_to_reg_evolution.py — Применить формат transitions[]
(как в reg_evolution_chains для stirling) к reg_evolution для всех моделей.

Применяет тот же формат (transition с from/to + changes) что и для эволюции Стирлингов:
  - Для каждой пары версий v_i → v_(i+1) в version_history
  - Создать transition с from_version, to_version, name, description, source
  - Для T-800 дополнительно: include detailed changes from technology_replacements

Структура transition (как в reg_evolution_chains):
  {
    "transition_id": "v1_to_v2",
    "transition_name": "v1 РИТЭГ → v2 ASRG",
    "applied_date": "2026-10-22",  # date when transition was documented
    "from_version": "v1",
    "from_name": "РИТЭГ",
    "to_version": "v2",
    "to_name": "ASRG",
    "description": "4× ASRG (Stirling+Pu-238) + TEG + SOFC + Ni-63 — hybrid 3-cascade",
    "source": "Alice v10.1 HTML 1-10.html",
    "changes_count": N,
    "changes": [...] (optional, for detailed transitions),
    "reconstruction_possible": true
  }

В reg_evolution[model]:
  - Add transitions[] array
  - For T-800: include detailed changes for v1→v2 (from technology_replacements[0])
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime, timezone

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")
BACKUP_PATH = os.path.join(REPO, "archive/current/archive.pre_transitions_format.bak.json")
OUTPUT_REPORT = "/home/z/my-project/download/transitions_format_applied.json"


def log(msg):
    print(f"[transitions] {msg}", flush=True)


def build_transitions_from_version_history(version_history, model_id, technology_replacements=None):
    """Build transitions[] array from version_history.
    
    For each pair (v_i, v_(i+1)) — create a transition.
    """
    transitions = []
    
    for i in range(len(version_history) - 1):
        v_from = version_history[i]
        v_to = version_history[i + 1]
        
        from_version = v_from.get("version", f"v{i+1}")
        to_version = v_to.get("version", f"v{i+2}")
        from_name = v_from.get("name", "")
        to_name = v_to.get("name", "")
        description = v_to.get("description", "")
        
        transition = {
            "transition_id": f"{from_version}_to_{to_version}",
            "transition_name": f"{from_version} {from_name} → {to_version} {to_name}",
            "applied_date": "2026-10-22",  # date when transition was documented
            "from_version": from_version,
            "from_name": from_name,
            "to_version": to_version,
            "to_name": to_name,
            "description": description,
            "source": "reg_evolution.version_history (Alice v10.1 HTML 1-10.html)",
            "reconstruction_possible": True,
            "reconstruction_method": (
                f"Apply transition reverse to reconstruct v{i+1} from v{i+2} state"
            )
        }
        
        transitions.append(transition)
    
    # For T-800 — augment v1→v2 transition with detailed changes from technology_replacements
    if technology_replacements and model_id == "T-800":
        # Find v1→v2 transition and add detailed changes
        for t in transitions:
            if t["transition_id"] == "v1_to_v2":
                changes = []
                # From tech_replacements[0]: Pu-238 RTG → ASRG Stirling
                if technology_replacements:
                    for tr in technology_replacements:
                        # Try to match transition by version in 'from' field
                        from_str = tr.get("from", "")
                        to_str = tr.get("to", "")
                        # Extract version from "X (vN)" pattern
                        import re
                        from_v_match = re.search(r'\(v(\d+)\)', from_str)
                        to_v_match = re.search(r'\(v(\d+)\)', to_str)
                        if from_v_match and to_v_match:
                            from_v = f"v{from_v_match.group(1)}"
                            to_v = f"v{to_v_match.group(1)}"
                            if from_v == t["from_version"] and to_v == t["to_version"]:
                                changes.append({
                                    "field": f"technology.{from_str.split(' (')[0]}",
                                    "old_value": from_str,
                                    "new_value": to_str,
                                    "reason": tr.get("reason", "")
                                })
                
                if changes:
                    t["changes_count"] = len(changes)
                    t["changes"] = changes
                    t["detailed_changes_source"] = "reg_evolution.technology_replacements"
                    log(f"  T-800 {t['transition_id']}: added {len(changes)} detailed changes")
                break
    
    return transitions


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"Backup to {BACKUP_PATH}")
    shutil.copy(ARCHIVE_PATH, BACKUP_PATH)
    
    # === Step 1: Process reg_evolution ===
    log(f"\n=== Step 1: Process reg_evolution (167 models) ===")
    reg_evo = archive["registries"].get("reg_evolution", {})
    evo_records = reg_evo.get("records", [])
    log(f"  Total records: {len(evo_records)}")
    
    models_processed = 0
    transitions_total = 0
    detailed_transitions = 0
    
    for rec in evo_records:
        model_id = rec.get("model_id", "?")
        version_history = rec.get("version_history", [])
        tech_replacements = rec.get("technology_replacements", [])
        
        if not version_history:
            continue
        
        transitions = build_transitions_from_version_history(
            version_history, model_id, tech_replacements
        )
        
        rec["transitions"] = transitions
        rec["transitions_count"] = len(transitions)
        rec["transitions_format_version"] = "1.0"
        rec["transitions_format_applied_date"] = "2026-10-22"
        rec["transitions_format_source"] = "stirling_engine reg_evolution_chains format"
        
        models_processed += 1
        transitions_total += len(transitions)
        if any(t.get("changes") for t in transitions):
            detailed_transitions += 1
    
    log(f"  Models processed: {models_processed}")
    log(f"  Total transitions created: {transitions_total}")
    log(f"  Models with detailed transitions: {detailed_transitions}")
    
    # === Step 2: Process reg_sub_layout ===
    log(f"\n=== Step 2: Process reg_sub_layout (167 models, has _restructured fields) ===")
    reg_sub = archive["registries"].get("reg_sub_layout", {})
    sub_records = reg_sub.get("records", [])
    log(f"  Total records: {len(sub_records)}")
    
    sub_processed = 0
    sub_transitions = 0
    
    for rec in sub_records:
        # Check if has _restructure fields
        restructured = rec.get("_restructured")
        restructure_from = rec.get("_restructure_from_version")
        restructure_to = rec.get("_restructure_to_version")
        restructure_date = rec.get("_restructure_date")
        
        if restructured and restructure_from and restructure_to:
            # Add transitions array with single restructuring transition
            transition = {
                "transition_id": f"restructure_{restructure_from}_to_{restructure_to}",
                "transition_name": f"Restructure {restructure_from} → {restructure_to}",
                "applied_date": restructure_date or "2026-10-21",
                "from_version": restructure_from,
                "to_version": restructure_to,
                "transition_type": "restructuring",
                "description": f"Full archive restructuring from {restructure_from} to {restructure_to}",
                "source": "reg_sub_layout _restructured fields",
                "reconstruction_possible": True,
                "reconstruction_method": "Reverse-apply archive restructuring operations"
            }
            rec.setdefault("transitions", []).append(transition)
            sub_processed += 1
            sub_transitions += 1
        
        # Also process version_history if present
        evolution = rec.get("evolution", {})
        vh = evolution.get("version_history", [])
        if vh:
            model_id = rec.get("identity", {}).get("model_id", "?")
            transitions_from_vh = build_transitions_from_version_history(vh, model_id)
            # Add to evolution.transitions (separate from top-level)
            evolution["transitions"] = transitions_from_vh
            evolution["transitions_count"] = len(transitions_from_vh)
            rec["evolution"] = evolution
            sub_transitions += len(transitions_from_vh)
    
    log(f"  Records with restructuring transitions: {sub_processed}")
    log(f"  Total transitions added (restructuring + version_history): {sub_transitions}")
    
    # === Step 3: Process reg_typ — add transitions format for type hierarchy ===
    log(f"\n=== Step 3: Process reg_typ (68 records, type hierarchy) ===")
    reg_typ = archive["registries"].get("reg_typ", {})
    typ_records = reg_typ.get("records", [])
    log(f"  Total records: {len(typ_records)}")
    
    # For reg_typ — add transitions format for type evolution (mostly empty)
    typ_processed = 0
    for rec in typ_records:
        # Mark as having transition format support
        rec["transitions_format_supported"] = True
        rec["transitions"] = []  # empty — no type transitions yet
        typ_processed += 1
    
    log(f"  Records marked with transitions format support: {typ_processed}")
    
    # === Step 4: Process reg_ali — add transitions format for alias resolution ===
    log(f"\n=== Step 4: Process reg_ali (16 records, aliases) ===")
    reg_ali = archive["registries"].get("reg_ali", {})
    ali_records = reg_ali.get("records", [])
    log(f"  Total records: {len(ali_records)}")
    
    ali_processed = 0
    for rec in ali_records:
        orphan_id = rec.get("orphan_model_id")
        canonical_id = rec.get("canonical_model_id")
        alias_type = rec.get("alias_type", "")
        
        if canonical_id:
            # Add transition: orphan → canonical
            transition = {
                "transition_id": f"alias_{orphan_id}_to_{canonical_id}",
                "transition_name": f"Alias resolution: {orphan_id} → {canonical_id}",
                "applied_date": "2026-10-21",  # original date
                "from_entity_id": orphan_id,
                "to_entity_id": canonical_id,
                "transition_type": "alias_resolution",
                "alias_type": alias_type,
                "description": f"Resolve orphan '{orphan_id}' ({alias_type}) to canonical '{canonical_id}'",
                "source": "reg_ali",
                "reconstruction_possible": True
            }
            rec.setdefault("transitions", []).append(transition)
            ali_processed += 1
        else:
            # Orphan without canonical — mark as unresolved
            rec["transitions"] = []
            rec["unresolved_orphan"] = True
    
    log(f"  Records with alias transition: {ali_processed}")
    
    # === Step 5: Save archive ===
    log(f"\n=== Step 5: Saving archive ===")
    archive["archive_version"] = "v2.9.12-transitions-format-applied"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["transitions_format_applied"] = {
        "date": "2026-10-22",
        "method": "apply_transitions_format_to_reg_evolution.py",
        "user_query": "Возможно для этих эволюций тоже необходимо создать записи того же формата как и для эволюции стирлингов",
        "format_source": "reg_evolution_chains (stirling_engine) — transition with from/to + changes",
        "registries_processed": [
            {
                "registry": "reg_evolution",
                "records_processed": models_processed,
                "transitions_created": transitions_total,
                "detailed_transitions_for_T-800": detailed_transitions
            },
            {
                "registry": "reg_sub_layout",
                "records_processed": sub_processed,
                "transitions_created": sub_transitions
            },
            {
                "registry": "reg_typ",
                "records_marked_with_format_support": typ_processed
            },
            {
                "registry": "reg_ali",
                "records_with_alias_transition": ali_processed
            }
        ]
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"Saved. New size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    
    # === Step 6: Verification ===
    log(f"\n=== Step 6: Verification ===")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    # reg_evolution T-800 sample
    for rec in archive["registries"]["reg_evolution"]["records"]:
        if rec.get("model_id") == "T-800":
            transitions = rec.get("transitions", [])
            log(f"  reg_evolution[T-800]:")
            log(f"    transitions_count: {len(transitions)}")
            log(f"    First 3 transitions:")
            for t in transitions[:3]:
                log(f"      {t.get('transition_id')}: {t.get('transition_name')}")
                if t.get("changes"):
                    log(f"        detailed changes: {len(t['changes'])}")
            break
    
    # reg_sub_layout T-800 sample
    for rec in archive["registries"]["reg_sub_layout"]["records"]:
        ident = rec.get("identity", {})
        if ident.get("model_id") == "T-800":
            transitions = rec.get("transitions", [])
            ev_transitions = rec.get("evolution", {}).get("transitions", [])
            log(f"  reg_sub_layout[T-800]:")
            log(f"    top-level transitions: {len(transitions)}")
            log(f"    evolution.transitions: {len(ev_transitions)}")
            break
    
    # reg_ali sample
    log(f"  reg_ali sample:")
    for rec in archive["registries"]["reg_ali"]["records"][:3]:
        transitions = rec.get("transitions", [])
        log(f"    {rec.get('id')} {rec.get('orphan_model_id')} → {rec.get('canonical_model_id')}: {len(transitions)} transitions")
    
    # === Save report ===
    report = {
        "verification_date": "2026-10-22",
        "action": "Applied transitions[] format (same as stirling reg_evolution_chains) to all evolution-related registries",
        "method": "apply_transitions_format_to_reg_evolution.py",
        "user_query": "Возможно для этих эволюций тоже необходимо создать записи того же формата как и для эволюции стирлингов",
        
        "registries_processed": {
            "reg_evolution (per-model timeline)": {
                "records_processed": models_processed,
                "transitions_created": transitions_total,
                "detailed_transitions": detailed_transitions,
                "format_applied": "Each version_history pair (v_i → v_(i+1)) → transition with from_version, to_version, name, description",
                "T-808_special": "v1_to_v2 transition augmented with detailed changes from technology_replacements"
            },
            "reg_sub_layout (per-model sub-layout)": {
                "records_processed": sub_processed,
                "transitions_created": sub_transitions,
                "format_applied": "Restructuring transitions (from_version → to_version) + version_history transitions"
            },
            "reg_typ (type hierarchy)": {
                "records_marked": typ_processed,
                "format_applied": "Marked with transitions_format_supported=true, transitions=[] (empty — reserved for future)"
            },
            "reg_ali (aliases)": {
                "records_with_transitions": ali_processed,
                "format_applied": "Alias resolution transitions (from_entity_id orphan → to_entity_id canonical)"
            }
        },
        
        "transition_format_example": {
            "transition_id": "v1_to_v2",
            "transition_name": "v1 РИТЭГ → v2 ASRG",
            "applied_date": "2026-10-22",
            "from_version": "v1",
            "from_name": "РИТЭГ",
            "to_version": "v2",
            "to_name": "ASRG",
            "description": "...",
            "source": "reg_evolution.version_history",
            "reconstruction_possible": True,
            "changes": "(optional) detailed field-level changes"
        },
        
        "archive_version_before": "v2.9.11-comp047-merged",
        "archive_version_after": "v2.9.12-transitions-format-applied",
        "backup_path": BACKUP_PATH,
    }
    
    Path(OUTPUT_REPORT).parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log(f"\nReport saved: {OUTPUT_REPORT}")
    log(f"\n=== DONE ===")


if __name__ == "__main__":
    main()
