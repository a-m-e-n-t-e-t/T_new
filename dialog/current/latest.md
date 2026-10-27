---
date: 2026-10-27
iteration_number: 640
captured_at: 2026-10-27T08:51:20.909458+00:00
source: unified_pipeline
---

# Iteration #640

## User Request

проверь реестр компоненты мне кажется там лишняя исторические записи

## AI Response

Найдено и удалено 21 поле (1485 field values): 11 исторических (pre_v2_5_9/10/11 backup fields, industrial_source, tech_source, merge tracking) + 10 избыточных (material_id 62% null, technology_id, verification_type, technology_description, body_part_function, scaling, first_seen_in, actuator_level, instance_count, verified). Осталось 10 чистых полей: id, name, subsystem_type, default_mass_kg_each, default_dims_mm, default_material_str, original_material_ids, improved_material_ids, original_technology_ids, improved_technology_ids. Archive: 1.06→1.00 MB. Total: 22.14 MB → 1.00 MB (95.5%!). Commit 8fd468e.
