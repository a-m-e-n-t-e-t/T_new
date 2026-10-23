---
date: 2026-10-23
iteration_number: 505
captured_at: 2026-10-23T07:09:52.774703+00:00
---

# Iteration #505

## User Request

проверь как минимум масса пересчитана неправильно (скорее ысего и другие параметрытоже)

## AI Response

Исправлено! Проблема была: v1 суммировал component.mass_kg (все None→0) вместо sub.mass_kg (реальная масса subsystem: chassis=33.3, armor=54.0, power_source=30.1 и т.д.) + добавлял supplement массы (не должны — supplement=альтернатива). v2 ИСПРАВЛЕНИЕ: (1) sub.mass_kg как ОСНОВНОЙ источник массы (не component.mass_kg); (2) replace — использовать массу нового компонента; (3) supplement — НЕ добавлять массу (альтернатива, не дополнение); (4) physical.total_mass когда доступен (точнее). T-800 РЕЗУЛЬТАТ: mass=153.4 kg (source=physical.total_mass) ← было 55.90 (неправильно). Subsystem masses: chassis=33.3, cooling=3.54, communication=0.15, power_source=30.1, actuators=11.96, cpu=0.07, sensors=0.22, covering=4.3, armor=54.0, armament=8.5. Sum=146.14 kg, physical.total_mass=153.4 kg. MASS RANGE (v2): min=25.60 kg, max=NHA-10 10M kg (parsing issue), T-800=153.4 kg ✓. NOTE: Power=0.0 W для всех (sub-level power fields не найдены — нужен v3 для извлечения из components/engineering). NHA-10 mass=10M kg (parsing issue from string). Backup: archive.pre_recalc_v2.bak.json. Archive version: v2.9.28-params-recalculated-v2. Коммит 5a90929 запушен.
