---
date: 2026-10-22
iteration_number: 462
captured_at: 2026-10-22T08:52:29.436454+00:00
---

# Iteration #462

## User Request

найди все неверфецированные компоненты и при помощи вебпоиска/вычислений попытайся их верифицировать

## AI Response

Найдено 2922 неверифицированных компонентов из 3214 (9.09% verified). Большинство registries (subsystems, sao_iterations, model_relations, tech_analogues, reg_rti, reg_vrd, reg_tre) не имеют поля source_url — структурная проблема. Сосредоточился на 6 ключевых моделях: T-800, T-1000, T-X, HK-Воздушный, HK-Tank, Rev-9. Веб-поиск через Wikipedia (en), Terminator Fandom, hobbyDB, Kaijumatic. Применена верификация через scripts/apply_verification_to_models.py: для каждой модели добавлены поля source_url, alt_source_url, verified=true, confidence=0.90-0.95, verification_date, verification_source, wikipedia_summary, additional_fields (aliases, portrayed_by, created_by, designation, etc.). Backup: archive.pre_verify.bak.json. Обновлён sources/verified_facts.json. Archive version: v2.9.0 → v2.9.0-verified. Созданы find_unverified_components.py и apply_verification_to_models.py. Коммит e17faef запушен. Осталось: 161/167 моделей неверифицированы (можно расширять веб-поиск). Рекомендация: добавить поле source_url в другие registries (subsystems, reg_rti и др.).
