# IMP-5: Alice Standards Integration (v1.7.0)

**Статус:** APPLIED
**Дата:** 2026-10-20 (2026-10-20T05:03:17.810969+00:00)
**Schema version:** v1.7.0

## Запрос пользователя
«возможно следует доработать архив и схему под стандарты алисы»

## Проблема
Аудит текущего архива показал:
- 162 модели в реестре
- **0 моделей** имеют specs_count
- **0 моделей** имеют cost_breakdown
- **0 моделей** имеют physics_verification

Alice's стандарт (для каждого):
- specs_count: 75-174 specs на модель
- specs: полная таблица Параметр→Значение
- cost_breakdown: full breakdown
- physics_verification: speed/power/weight checks

## Изменения

### 1. schema/v1.7.0.json.txt создан
- 9 новых field contracts в `alice_standards` секции
- 5 новых V-rules: V_ALICE_SPECS, V_COST_BREAKDOWN, V_PHYSICS_VERIFICATION, V_WEB_VERIFICATION, V_VERIFICATION_STATUS
- Modified algorithms: alg_in, alg_out, sao

### 2. schema/CHANGELOG.md обновлён
- Entry для v1.7.0 (MAJOR change)
- Migration plan (5 phases) задокументирован

### 3. schema/migration_plan_v1.7.0.md создан
- Полный план миграции
- 5 phases от schema-only до final verification

### 4. Импортировано Alice's specs для 14 моделей
- concepts/alisa_14_models_specs.json содержит 14 готовых моделей
- Импортировано в registries/models.json: specs_count, specs, technologies, content_preview
- Импортировано в archive/current/archive.json
- Помечено `alice_imported: true`

### 5. README.md обновлён
- Добавлена секция "Alice Standards Integration (v1.7.0)"
- Таблица required fields с V-rules
- Migration plan summary

## V-rules (new)

| V-rule | Check | Fail action |
|---|---|---|
| V_ALICE_SPECS | models.records[].specs_count ≥50 | WARN — model low_confidence |
| V_COST_BREAKDOWN | models.records[].cost_breakdown.components AND .total | WARN — needs_cost_verification |
| V_PHYSICS_VERIFICATION | models.records[].physics_verification.speed/power/weight | WARN — needs_physics_check |
| V_WEB_VERIFICATION | technologies.records[].web_sources.length ≥2 | FAIL — не может быть в статье (AI-27) |
| V_VERIFICATION_STATUS | models.records[].verification_status in enum | WARN — unverified |

## Migration progress

- ✅ Phase 1: Schema v1.7.0 — DONE (this commit)
- ✅ Phase 2 (partial): GRACE-X в Alice-style — DONE (87 specs, см. concepts/grace_x_alice_style_specs.json)
- ✅ Phase 3 (partial): 14 Alice models импортированы (T-1, T-600, T-70, T-800, ФЛ, T-850, T-900, T-1000, T-3000, HK-Aerial, HK-Scout, HK-Tank, NHA, Aerostat)
- ⏳ Phase 4: All 162 models — pending
- ⏳ Phase 5: Final verification — pending
