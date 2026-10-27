---
date: 2026-10-23
iteration_number: 490
captured_at: 2026-10-23T02:22:50.210312+00:00
---

# Iteration #490

## User Request

проанализируй все скрипты возможно необходимо слияние

## AI Response

Проанализировал все 106 скриптов (47 project + 59 repo). Дубликатов по имени НЕТ, но есть 5 функциональных групп с overlap: (1) VERIFICATION (21 scripts — HIGH priority): merge 5 round scripts → apply_verification.py --round N (round2/3/4 + apply_verification_materials_techs + apply_verification_to_models); merge 4 target scripts → verify.py --target models|stirling|flexures|v5_flexures; merge 2 check scripts → check_unverified.py --mode ascending|components; merge 3 inheritance → inherit_verification.py --direction ascending|weakest_link. (2) EVOLUTION (9 scripts — MEDIUM priority): merge 7 stirling chain scripts → evolution_manager.py --action supersede|transitions|diffs|move_to_archive|move_v5|delete_comp|replace_TiN. (3) SYNC (7 scripts — MEDIUM priority): merge 7 sync scripts → sync.py --mode full|scripts_github|scripts_repo|conversation|dialog_worklog|autosync|article. (4) DIALOG_CAPTURE (6 scripts — LOW priority): process_message.py уже unified entry point; merge 4 dialog management → dialog_manager.py --action optimize|scan_principles|sync_worklog|migrate_to_counter. (5) PIPELINE (4 scripts — LOW priority): keep pipeline_v3.py (current), mark v2/message/recovery as DEPRECATED. POTENTIAL REDUCTION: 106 → ~70 scripts (36 reduction, 34%). Отчёты: concepts/scripts_analysis_for_merge.json + concepts/scripts_merge_analysis.json. Коммит 635455c запушен.
