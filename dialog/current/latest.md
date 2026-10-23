---
date: 2026-10-23
iteration_number: 509
captured_at: 2026-10-23T07:41:15.012038+00:00
---

# Iteration #509

## User Request

теперь пересчитай параметры моделей

## AI Response

Пересчёт выполнен! Теперь с веб-верифицированными параметрами компонентов (mass, power, heat, dims) результаты значительно точнее. T-800: base_mass=146.14 kg, delta=+636.72 kg, final=790.12 kg (physical 153.4 + delta 636.72), power=828W, replaced=7, supplemented=16. Subsystem breakdown: armament base=8.5 delta=+570 final=578.5 (R=0 S=2) ← IPG 10kW 270kg + Coherent 300kg; power_source base=30.1 delta=+55.9 final=86.0 (R=2 S=3) ← NextGen RTG 55.9kg; sensors base=0.22 delta=+4.82 final=5.04 (R=3 S=2) ← Ouster 0.47kg + Innoviz 0.6kg + NG SIENS 0.5kg; cpu base=0.07 delta=+4.0 final=4.07 (R=0 S=3) ← BAE RAD5545 2.0kg; communication base=0.15 delta=+1.79 final=1.94 (R=1 S=1) ← Silvus 0.295kg + Starlink 1.5kg; covering base=4.3 delta=+0.2 final=4.5 (R=1 S=1); chassis/cooling/actuators/armor delta=0. Mass delta range: 1.79-636.72 kg, avg=411.37 kg (up from 14.06 when components had no mass). KEY INSIGHT: armament +570 kg from supplemented IPG 10kW (270kg) + Coherent 10.4kW (300kg) — these are HEAVY weapons significantly increasing model mass. Archive version: v2.9.29-params-recalculated-v3. Коммит 27b8962 запушен.
