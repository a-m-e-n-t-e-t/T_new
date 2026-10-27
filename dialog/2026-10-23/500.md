---
date: 2026-10-23
iteration_number: 500
captured_at: 2026-10-23T04:42:24.014939+00:00
---

# Iteration #500

## User Request

кажется что технологии и компоненты путаются между собой

## AI Response

Исправлено! Проведена полная реклассификация. ПРИНЦИП: Technology = метод/стандарт/алгоритм (FD-SOI, AMTEC, AESA); Component = физическое изделие (лазер, сенсор, насос); Material = вещество (B4C, Ti-6Al-4V). ИЗМЕНЕНИЯ: (1) Удалено 4 дубликата technology IDs (tec172-175 появлялись дважды из-за batch adds); (2) Перемещено 19 физических продуктов из technologies в components: tec171 BAE RAD5545→comp189 (rad-hardened SoC chip), tec173 HASEL Donut→comp187 (physical actuator), tec175 Type V COPV→comp188 (physical vessel) + US Navy railgun, tec176 Stanford/SLAC pump→comp190, tec177 FLIR NYX→comp191 (camera), tec178 InnovizThree→comp192 (sensor), tec179 Ouster OSDome→comp193 (LiDAR), tec180 TI AWR1243→comp194 (radar chip), tec181 Anokiwave AESA→comp195, tec182 NG SIENS→comp196 (IMU), tec184 optical metasurface→comp197, tec185 IPG 10kW→comp198, tec186 Coherent 10.4kW→comp199, tec187 AFS→comp200, tec189 Sandia power→comp201, tec190 Lockheed HPM→comp202, tec193 Silvus→comp203, tec194 Starlink+Iridium→comp204, tec195 XMind→comp205; (3) Перемещён 1 gas mixture из components в materials: comp186 N2+H2O atmosphere→mat134 (gas = material). ОСТАЮТСЯ TECHNOLOGIES (правильно классифицированы): tec170 SpiNNaker 2, tec172 Welion SSB + AMTEC, tec174 Self-healing DEA, tec183 VSA skin, tec188 QCL Princeton, tec191 Two-phase microchannel, tec192 V-Groove radiator, tec196-200 SnSe/SNU TEG/U Maryland SOFC/MPTM-2. FINAL COUNTS: Materials 133→134 (+1), Technologies 205→182 (-23: 4 dedup + 19 moved), Components 185→203 (+18: 19 from tech - 1 to materials). Archive version: v2.9.24-reclassified. Коммит db4d365 запушен.
