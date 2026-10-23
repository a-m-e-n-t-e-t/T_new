---
date: 2026-10-23
iteration_number: 511
captured_at: 2026-10-23T07:58:32.803617+00:00
---

# Iteration #511

## User Request

новый компонент power_source маштабируется

## AI Response

Исправлено! NextGen RTG (comp183) теперь масштабируется пропорционально массе модели. БЫЛО: scaling='uniform', 55.9 kg для ВСЕХ моделей (T-1000 72kg получал 55.9kg RTG = 78% массы — абсурд; HK-Tank 12798kg получал 55.9kg = 0.4% — слишком мало). СТАЛО: scaling='proportional', формула: rtg_mass = 55.9 × (model_mass / 153.4). Базелин: T-800 (153.4 kg → 55.9 kg RTG). 42 модели обновлены: T-800=55.9kg(×1.0), T-1000=26.1kg(×0.47), T-X=48.6kg(×0.87), T-900=48.8kg(×0.87), T-888=54.3kg(×0.97), T-850=59.4kg(×1.06), T-870=64.1kg(×1.15), Rev-9=171.5kg(×3.07), GRACE=200.0kg(×3.58), HK-Воздушный=1092.6kg(×19.56), HK-Tank=4664.5kg(×83.42), Harvester=3324.5kg(×59.47). comp183 обновлён: scaling='proportional', scaling_base_model='T-800', scaling_base_mass_kg=153.4, scaling_base_rtg_mass_kg=55.9, scaling_formula='rtg_mass = 55.9 × (model_mass / 153.4)'. Каждый компонент RTG теперь имеет: mass_kg=scaled, power_W=scaled(110×factor), scale_factor, scaling_note. Backup: archive.pre_rtg_scaling.bak.json. Archive version: v2.9.33-rtg-scaled. Коммит dfea455 запушен.
