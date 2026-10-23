---
date: 2026-10-23
iteration_number: 491
captured_at: 2026-10-23T02:33:11.942965+00:00
---

# Iteration #491

## User Request

сначала (создай скрипт чтобы при создании нового скрипта проверялось возможно нужно дополнить существующие) потом (выполни слияние и проверь работу скриптов)

## AI Response

Выполнено обе части! ЧАСТЬ 1: Создан scripts/should_i_create_new_script.py — при создании нового скрипта проверяет все 107 существующих, использует Jaccard similarity по keywords (name + docstring + functions), возвращает recommendation: CREATE_NEW / EXTEND_EXISTING / MERGE_WITH / CREATE_NEW_BUT_REVIEW. Usage: --new-name X --description Y --keywords Z. Test: 'apply_verification_round5' → recommendation=CREATE_NEW_BUT_REVIEW, top match=apply_verification_materials_techs.py (J=0.19). ЧАСТЬ 2: Слияние HIGH priority — verification скриптов. Удалены 5 устаревших: apply_verification_round2/3/4.py, apply_verification_materials_techs.py, apply_verification_to_models.py. Создан ЕДИНЫЙ scripts/apply_verification.py с ALL_ROUNDS dict (rounds 1-4 data merged): --round all (default), --round N (1-4), --list. Round 1: 10 materials (8 verified + 2 fictional) + 7 technologies (5 verified + 2 fictional). Round 2: 9 materials + 6 technologies. Round 3: 5 materials + 7 technologies. Round 4: 3 materials + 7 direct technologies + 4 inherited from materials. Total: 27 unique materials + 24 direct + 4 inherited = 28 technologies. ПРОВЕРКА: --list показывает все раунды ✓; --round all применяет все ✓. Result: Materials 121/123 (98.4%), Technologies 167/169 (98.8%), Components 181/181 (100%), Models 17/167 (10.2%), OVERALL 486/640 (75.94%). REDUCTION: 5 scripts → 1 unified (-4 scripts, -80% в verification subgroup). Backup: archive.pre_unified_verify.bak.json. Archive version: v2.9.18-unified-verify-applied. Коммит 4433473 запушен.
