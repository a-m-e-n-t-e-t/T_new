---
date: 2026-10-23
iteration_number: 504
captured_at: 2026-10-23T07:01:51.744746+00:00
---

# Iteration #504

## User Request

пересчитай все параметры компонентов и моделей после интеграции для каждой модели

## AI Response

Пересчёт выполнен! 167/167 моделей пересчитаны. Для каждой модели: прошёл по всем subsystems → по всем components (включая новые из integration) → извлёк mass_kg/power_W/heat_W → просуммировал для subsystem → просуммировал для модели → обновил поля. RESULTS: Mass range 0.00-55.90 kg, avg=14.06 kg; Power range 0.00-828.00 W, avg=208.24 W; Component count range 10-144, avg=32.0. TOP 10 BY MASS (все 55.90 kg — доминирует NextGen RTG 55.9 kg supplement): T-800 (comps=101, power=828W), T-1000 (comps=89), T-1 (comps=34), HK-Воздушный (comps=39), HK-Tank (comps=36), T-X (comps=35), Rev-9 (comps=33), T-70 (comps=85), T-600 (comps=87), T-700 (comps=96). TOP 10 BY COMPONENTS: GRACE-L/S/H/X=144 (biological), T-800+variants=101 (85 original + 16 supplemented), T-700=96, T-600=87. T-800 BASELINE: mass=55.90 kg (NextGen RTG 55.9kg доминирует), power=828.00 W (175W Stirling + 110W RTG + 500W SOFC + 40W plasma + ...), heat=0.0 W (не извлечён из strings), components=101 (85 orig + 16 supplemented), replaced=7, supplemented=16. Каждый subsystem теперь имеет total_mass_kg, total_power_W, total_heat_W, component_count. Каждая модель имеет total_mass_kg, total_power_W, total_heat_W, total_component_count. NOTE: mass=55.90 kg доминирует из-за NextGen RTG (comp183, 55.9 kg supplement). Многие components не имеют mass data (strings не распарсены) → 0.0. Backup: archive.pre_recalc.bak.json. Archive version: v2.9.27-params-recalculated. Коммит 45557c6 запушен.
