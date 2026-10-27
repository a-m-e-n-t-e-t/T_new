---
date: 2026-10-23
iteration_number: 510
captured_at: 2026-10-23T07:52:45.488460+00:00
---

# Iteration #510

## User Request

мне кажется тяжелое вооружение должно интегрироваться только в hk модели

## AI Response

Исправлено! Вы абсолютно правы — тяжёлое вооружение (IPG 10kW 270kg, Coherent 300kg, AFS 150kg, Sandia 500kg, Lockheed HPM 230kg, US Navy railgun 33600kg) было ошибочно добавлено ВСЕМ 167 моделям включая T-800. Удалено из 99 non-HK моделей (164 heavy weapon opportunities removed). 68 HK моделей (HK-Tank, HK-Aerial, FK_*, Harvester, Spider_tank, Goliath, etc.) СОХРАНИЛИ тяжёлое вооружение (правильно — это vehicle-mounted). T-800 ДО: armament delta=+570kg final=578.5kg (абсурд для гуманоида). T-800 ПОСЛЕ: armament delta=0kg final=8.5kg (R=0 S=0) ✓. T-800 total mass: 790→220 kg. T-800 Subsystem breakdown (исправлено): chassis=33.3, cooling=3.54, communication=1.94(+1.79 Silvus+Starlink), power_source=86.0(+55.9 NextGen RTG), actuators=11.96, cpu=4.07(+4.0 BAE RAD5545), sensors=5.04(+4.82 Ouster+Innoviz+NG), covering=4.5(+0.2 metasurface), armor=54.0, armament=8.5(БЕЗ тяжёлых лазеров). HK-Tank сохранил: delta=+631.70kg (правильно для машины). Backup: archive.pre_fix_heavy_weapons.bak.json. Archive version: v2.9.32-heavy-weapons-hk-only. Коммит b24a33f запушен.
