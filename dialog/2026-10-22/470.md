---
date: 2026-10-22
iteration_number: 470
captured_at: 2026-10-22T15:49:11.456383+00:00
---

# Iteration #470

## User Request

Нужно ли хранить подобные компоненты или их можно выводить через эволюции

## AI Response

РЕКОМЕНДАЦИЯ: ХРАНИТЬ ОБОИХ, нельзя выводить через эволюции на лету. Анализ 5 multi-version groups показал: только 1 пара (comp047/comp182) — настоящая эволюция (fpse_stirling v2 baseline → v3 upgraded). 4 другие группы (chest, limbs, pelvis, skull) — НЕ дубликаты, а разные subsystems одного anatomical part (armor vs covering vs chassis — разные материалы, разные функции). ПРИЧИНЫ ХРАНИТЬ ОБЕ ВЕРСИИ Stirling: (1) comp047 содержит v5_upgrade_path (5 методов оптимизации флексур) — это БУДУЩАЯ эволюция, ещё не применённая к comp182; (2) comp047 имеет REAL reality (NASA ASC-e space-qualified, verified=true), comp182 — SPECULATIVE (Alice v10.1 design); (3) comp047 используется для baseline verification, comp182 — для what-if design exploration; (4) comp047 usage_status=not_integrated уже явно говорит 'Migrated to comp182 for all 42 models' — архитектурная мета уже есть. РЕКОМЕНДАЦИЯ: добавить явные поля — superseded_by (для comp047), supersedes (для comp182), is_current_version (boolean), evolution_chain_id ('stirling_engine'), evolution_phase ('v2_baseline'/'v3_upgraded'). ОПЦИОНАЛЬНО: создать registries/evolution_chains/ для централизованного tracking — example: chain_id='stirling_engine' с phases [v2_baseline→comp047 (superseded), v3_upgraded→comp182 (current), v5_future→null (planned, based_on comp182)]. ЧТО НЕЛЬЗЯ ДЕЛАТЬ: выводить эволюции на лету (dynamic) — потеряем history, v5 upgrade path, и verified=true для REAL baseline. Отчёт: concepts/evolution_vs_duplicates_analysis.json. Коммит c804056 запушен.
