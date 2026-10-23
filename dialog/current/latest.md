---
date: 2026-10-23
iteration_number: 512
captured_at: 2026-10-23T08:05:09.580758+00:00
---

# Iteration #512

## User Request

(NextGen RTG) возможно даже для базовой модели должен маштабироваться

## AI Response

Исправлено! Вы правы — даже T-800 (базелин) не должен получать 55.9 kg RTG. 55.9 kg — это реальная масса GPHS-RTG для космических аппаратов (Cassini ~5700 kg), а не для гуманоидного робота (~153 kg). НОВЫЙ ПОДХОД: rtg_mass = model_mass × 10% (10% от массы модели). rtg_power = rtg_mass × 0.72 W/kg. 42 модели обновлены ВКЛЮЧАЯ T-800: T-800=153.4kg→RTG=15.34kg power=11.0W (было 55.9kg!); T-1000=71.6kg→7.16kg 5.2W; T-X=133.3kg→13.33kg 9.6W; T-700=88.9kg→8.89kg 6.4W; T-600=178.6kg→17.86kg 12.9W; Rev-9=470.4kg→47.04kg 33.9W; GRACE=548.8kg→54.88kg 39.5W; Harvester=9122.9kg→912.29kg 656.9W; HK-Tank=12797.9kg→1279.79kg 921.5W. comp183 обновлён: scaling='proportional_model_mass', scaling_ratio=0.10, scaling_formula='rtg_mass = model_mass × 0.10', default_mass_kg_each=None (no fixed mass — scales per model). T-800 power_source: base=30.1kg, delta=+15.34kg, final=45.44kg (было 86.0kg с 55.9kg RTG). Backup: archive.pre_rtg_scale_v2.bak.json. Archive version: v2.9.34-rtg-scaled-v2. Коммит a2cb4ea запушен.
