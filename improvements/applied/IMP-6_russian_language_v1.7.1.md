# IMP-6: Russian Language Requirement (v1.7.1)

**Статус:** APPLIED
**Дата:** 2026-10-20 (2026-10-20T05:57:46.795836+00:00)
**Schema version:** v1.7.1

## Запрос пользователя
«добавь что при обновлении архива значение полей должны быть на русском»

## Изменения

### 1. schema/v1.7.1.json.txt (новая)
- Новый field contract: `russian_language_standard`
- Новая V-rule: `V_RUSSIAN_LANGUAGE`
- Modified algorithms: alg_in, alg_out, sao — теперь требуют русский язык
- Preserved English patterns (white-list): URLs, IDs, технические формулы, изотопы, бренды, даты, числа с единицами, field keys

### 2. schema/CHANGELOG.md
- Entry для v1.7.1 (MINOR change)

### 3. concepts/russian_translation_map.json (новый)
- Comprehensive translation map (80+ переводов)
- Categories: канон-источники, персонажи, материалы, энергетика, верификация, производительность, common
- Используется alg_in при добавлении новых records

### 4. pipeline_v2.py (updated)
- Добавлена `check_v_russian_language()` функция
- Добавлен V_RUSSIAN_LANGUAGE в step9_v_rules
- Все будущие iterations будут проверять русский язык

### 5. README.md (updated)
- Schema badge: v1.6.0 → v1.7.1
- Alice Standards section → "Alice Standards + Russian Language (v1.7.1)"
- Добавлена Russian language requirement секция
- Migration plan: 6 phases (Phase 6 — Russian translation)

## V_RUSSIAN_LANGUAGE rule
- Check: for each string value in records, latin_chars / total_alpha < 0.5 (после исключения preserved patterns)
- Fail action: WARN — value помечается как needs_russian_translation
- Applies to: ALL registries

## Preserved English (white-list)
1. URLs (http://, https://)
2. IDs (T-800, GRACE-X, HK-Aerial, Rev-9, NHA-10, I-950, M-25, FK_Venom)
3. Technical formulas (Ti-6Al-4V, B₄C, Mg₃Sb₂, Bi₂Te₃, LLZO, MnSb₂, etc.)
4. Isotopes (Am-241, Pu-238, Sr-90, Po-210, Th-232, Ni-63, Y-90)
5. Brand names (Akida 2.0, BrainChip, BrainCo, FLIR Lepton, Boston Dynamics, etc.)
6. Dates (YYYY-MM-DD)
7. Numbers with units (200 Вт, 950-1150 МПа, 380 HV, 35 км/ч)
8. Field keys (for schema compliance — power_source, endoskeleton, etc.)
