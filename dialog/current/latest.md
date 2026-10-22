---
date: 2026-10-22
iteration_number: 464
captured_at: 2026-10-22T09:02:43.747782+00:00
---

# Iteration #464

## User Request

откати комит из преведущего сообщения, ты перепутал направление наследования (ты сделал от большего к меньшим а нужно от меньших к большим)

## AI Response

Откатил предыдущий коммит 99ad0d5 через git revert (коммит 6ed932d). Создал новый скрипт inherit_verification_to_models.py с правильным направлением: ОТ компонентов (меньшие) К моделям (большие). Алгоритм: для каждой модели находим все компоненты где defaults.first_seen_in == model_id; если хотя бы один компонент имеет provenance.verified=true — модель наследует verified=true, confidence=max(component confidence), source_url, inherited_from_components=[comp_ids]. Результат: до — 6/167 verified (web), после — 16/167 verified (6 web + 10 inherited). 10 моделей унаследовали верификацию: GRACE-X (20 comps), GRACE-S (19), GRACE-H (15), GRACE-L (10), T-1 (3), T-900 family (2), T-800 with minigun (1), M-95/Self IS (1), HK-Tank (1, дубликат web), T-800 Alice v10.1 (1). 151 моделей не имеют компонентов в reg_components. Archive version: v2.9.3-inherited-to-models. Backup: archive.pre_inherit_v2.bak.json. Коммиты 6ed932d (revert) + 3ae6629 (fix) запушены.
