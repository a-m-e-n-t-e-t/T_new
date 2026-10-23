---
date: 2026-10-23
iteration_number: 495
captured_at: 2026-10-23T03:58:46.785684+00:00
---

# Iteration #495

## User Request

добовляй

## AI Response

Добавлено! L3Harris NextGen RTG теперь в архиве. (1) Technology tec269 'NextGen RTG (L3Harris)' — SiGe thermoelectric solid-state, CDR passed Apr 2 2026, flight early 2030s, ~8% efficiency, ~110-300W, 55.9 kg, 50+ years, Pu-238, heritage GPHS-RTG (Cassini/New Horizons/Voyager), REAL (L3Harris), verified=true conf=0.92, sources=L3Harris+NASA NTRS+IEEE+NEI. (2) Component comp183 'nextgen_rtg' — power_source, SiGe unicouple, Ø420×1140mm, 55.9kg, 110W, is_alternative_to=comp182 (Stirling), verified=true, includes comparison_with_stirling field. (3) Evolution chain 'evo_chain_rtg_solid_state' — 3 phases: v1_heritage (GPHS-RTG Cassini/Voyager), v2_mmrtg (Curiosity/Perseverance), v3_nextgen_rtg (L3Harris CDR passed = current). Includes comparison_with_stirling_chain field. Archive теперь имеет 2 evolution chains: stirling_engine (comp182, Stirling, SPECULATIVE, 35.5% efficiency) + rtg_solid_state (comp183, NextGen RTG, REAL, 8% efficiency). Statistics: Technologies 169→170 (+1), Components 181→182 (+1), Evolution chains 1→2 (+1). Backup: archive.pre_nextgen_rtg.bak.json. Archive version: v2.9.19-nextgen-rtg-added. Коммит 45ab6dc запушен.
