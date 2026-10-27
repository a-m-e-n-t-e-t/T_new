---
date: 2026-10-23
iteration_number: 494
captured_at: 2026-10-23T03:53:37.543614+00:00
---

# Iteration #494

## User Request

есть ли он в архиве

## AI Response

НЕТ — L3Harris NextGen RTG как отдельная сущность в архиве ОТСУТСТВУЕТ. Поиск по всем registries показал: 'nextgen rtg' = 0 matches, 'next gen rtg' = 0 matches, 'l3harris' = 1 match (но это в tec155 BAE Systems/L3Harris APKWS — про оружие, не RTG), 'gphs' = упоминается в reg_evolution (NASA GPHS-РИТЭГ proven design) и reg_vrf (Anodisc 47 + GPHS-RTG design). ЧТО ЕСТЬ в архиве по RTG-связанным технологиям: tec008 Po-210 RTG Booster (verified), tec046 Am-241 RTG (verified), tec047 Sr-90 TEG (verified), tec055 Americium-241 RTG (verified), tec056 Advanced Stirling Radioisotope Generator ASRG (verified, NASA ASRG documentation), tec084 Radioisotope Thermoelectric Generator RTG (verified, Wikipedia RTG), tec093 TEG SnSe cascade (verified), tec137 W-Ni-Fe γ-screen (verified), tec164 Pu-238 RTG (verified, Alice v10.1+DOE 2008). Компоненты с RTG: comp051 rtg_capsule (verified), comp171 sr90_rtg_300w (verified), comp172 alternative_am241_rtg (verified). НО: NextGen RTG (L3Harris, CDR Apr 2 2026) — это НОВАЯ сущность которой нет в архиве. Можно добавить как новую технологию tec170+ или новый компонент comp183+. Рекомендация: создать tec170 'NextGen RTG (L3Harris)' в reg technologies с verified=true, confidence=0.92, source=L3Harris+NASA NTRS, и добавить в evolution chain stirling_engine как alternative к Stirling (solid-state vs moving parts). Коммит не сделан — ожидает решения пользователя.
