---
date: 2026-10-22
iteration_number: 466
captured_at: 2026-10-22T09:13:48.219186+00:00
---

# Iteration #466

## User Request

какой стирлинг используется у т800? проверь его верификации по дереву вложенности

## AI Response

T-800 использует ДВА Stirling-компонента: (1) comp047 (fpse_stirling, v2 baseline) — NASA ASC-e Free Piston Stirling Engine, Ø80×70mm, 1.3kg each, 40 instances, 46% efficiency, conf=0.8, REAL, VERIFIED. Source: NASA ASC-e Stirling (nasa.gov). usage_status=not_integrated (migrated to comp182). (2) comp182 (fpse_stirling_v3_upgraded) — v3 upgrade, Alice v10.1, conf=0.85, SPECULATIVE, VERIFIED. Source: Alice v10.1 HTML 1-10.html block #7. Replaces comp047 for all 42 models. Дерево верификации (все verified=True): Level 0 T-800 model (conf=0.95, Wikipedia) → Level 1: 2 components (comp047+comp182) → Level 2: 5+8 sub_assemblies (hot_head/heater/piston_cylinder/flexures/working_gas + hot/heater/piston/cylinder/gas/flexures/working/alt) → Level 3: 11 materials (mat003 Ta-10W 0.92 ATI datasheet, mat038 FPSE 0.8, mat052 Inconel 625 0.8, mat055 MarM-247 0.8, mat099 SiC mono 0.95, mat100 Inconel 718 0.95, mat101 Helium 0.95, mat102 DLC 0.95, mat103 Nikasil 0.95, mat104 Porous SiC 0.92, mat105 CrN 0.85) + 2 technologies (tec044 FPSE Stirling NASA, tec162 Laser Surface Texturing). ИТОГ: ALL_ELEMENTS_VERIFIED (29 total, min_conf=0.8, max_conf=0.95). Weakest link: comp047 conf=0.8, но VERIFIED с REAL reality_status (NASA ASC-e space-qualified). Отчёт: concepts/t800_stirling_verification_tree.json. Коммит eb5f446 запушен.
