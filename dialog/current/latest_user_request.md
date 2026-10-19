# User Request — 2026-10-19 17:20:00 UTC

циклично выполняй сессии пока не будут выполнены вебпоиски для всех моделей

## Контекст

После успешной new session (commit `3c07b72` — Hydrobot upgraded), пользователь дал команду циклично выполнять сессии пока не будут выполнены вебпоиски для всех моделей.

Согласно H1 (applied to schema v1.1.0) — auto-execute pending alg_in/alg_out steps в той же итерации.

## Запланированные циклические действия

1. WebSearch batch 1 (5 queries): Harvester, Spider_tank, Mini-Hunter, Serpent, Rimbot — Cloudflare-blocked или low confidence модели
2. WebSearch batch 2 (5 queries): T-710, T-810, T-820, T-831, T-835 — варианты T-700/T-800
3. WebSearch batch 3 (5 queries): T-853, T-870, T-882, T-910, T-920 — варианты T-800/T-900
4. WebSearch batch 4 (5 queries): Serpent (retry), Rimbot (retry), T-20/T-90/T-200/T-300/T-400/T-500 — early_ground_units

Цель: выполнить web-verification для всех моделей, какие возможно. Модели без отдельных wiki pages — остаются low_confidence per SCHEMA-21 (не исключать).
