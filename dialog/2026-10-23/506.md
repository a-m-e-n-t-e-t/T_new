---
date: 2026-10-23
iteration_number: 506
captured_at: 2026-10-23T07:16:36.274252+00:00
---

# Iteration #506

## User Request

но некоторые компоненты были добавлены а некоторые заменены

## AI Response

Исправлено в v3! Теперь учитываются оба действия: REPLACE (старый удалён → новый добавлен: delta=new_mass - old_mass) и SUPPLEMENT (новый добавлен: delta=+new_mass). T-800 РЕЗУЛЬТАТ v3: base_mass=146.14 kg, delta=+55.9 kg (от NextGen RTG supplement), final=209.3 kg (physical 153.4 + delta 55.9). Power=828.0 W. Replaced=7, Supplemented=16. Subsystem breakdown: power_source base=30.1 delta=+55.9 final=86.0 (R=2 S=3 — NextGen RTG 55.9kg добавлен); sensors base=0.22 delta=0 final=0.22 (R=3 S=2 — replaced но new mass=None → delta=0); communication base=0.15 delta=0 final=0.15 (R=1 S=1 — replaced но new mass=None); chassis base=33.3 delta=0 final=33.3 (R=0 S=1); cooling base=3.54 delta=0 final=3.54 (R=0 S=3); cpu base=0.07 delta=0 final=0.07 (R=0 S=3); covering base=4.3 delta=0 final=4.3 (R=1 S=1); armor base=54.0 delta=0 final=54.0 (R=0 S=0); armament base=8.5 delta=0 final=8.5 (R=0 S=2); actuators base=11.96 delta=0 final=11.96 (R=0 S=0). TOTAL: Replaced=334, Supplemented=1149, Mass delta range 0.00-55.90 kg. NOTE: delta=0 для большинства потому что новые компоненты имеют mass_kg=None. Только NextGen RTG (comp183, 55.9 kg) имеет explicit mass → +55.9 kg. Backup: archive.pre_recalc_v3.bak.json. Archive version: v2.9.29-params-recalculated-v3. Коммит 9e45f58 запушен.
