# Migration Plan: v1.6.0 → v1.7.0 (Alice Standards Integration)

**Дата:** 2026-10-20
**Schema version:** v1.7.0
**Reason:** Пользователь заметил, что Alice's работа была значительно более подробной

## Проблема

Аудит текущего архива показал:
- **162 модели** в реестре
- **0 моделей** имеют `specs_count` поле
- **0 моделей** имеют `cost_breakdown` поле
- **0 моделей** имеют `physics_verification` поле

Alice's стандарт (для каждого):
- `specs_count`: 75-174 specs на модель
- `specs`: полная таблица Параметр→Значение
- `cost_breakdown`: full breakdown (isotope × price + components = total)
- `physics_verification`: speed/power/weight checks
- `verification_status`: verified/plausible/caveat/errors
- `web_sources`: ≥2 per claim

## Решение

Schema v1.7.0 вводит требования:
1. **9 новых field contracts** в `alice_standards` секции
2. **5 новых V-rules**: V_ALICE_SPECS, V_COST_BREAKDOWN, V_PHYSICS_VERIFICATION, V_WEB_VERIFICATION, V_VERIFICATION_STATUS
3. **Modified algorithms**: alg_in, alg_out, sao — теперь требуют Alice-style поля

## Migration phases

### Phase 1: Schema only (this commit)
- ✅ schema/v1.7.0.json.txt создан
- ✅ schema/CHANGELOG.md обновлён
- ✅ 9 field contracts добавлены
- ✅ 5 V-rules добавлены
- Existing records продолжают работать (V-rules WARN, не FAIL)

### Phase 2: Pilot models (v1.7.1 — GRACE-X, GRACE-L, GRACE-S, GRACE-H)
- Переработать GRACE-X (87 specs — уже сделано, см. `concepts/grace_x_alice_style_specs.json`)
- Переработать GRACE-L (цель: 50+ specs)
- Переработать GRACE-S (цель: 70+ specs)
- Переработать GRACE-H (цель: 80+ specs)
- Updates models.json с specs_count, specs, cost_breakdown, physics_verification

### Phase 3: Top 10 models (v1.7.2)
Модели для приоритетной переработки (по canonical importance):
1. T-800 (174 specs — уже у Alice, импортировать)
2. T-1000 (87 specs — уже у Alice, импортировать)
3. T-3000 (46 specs — уже у Alice, импортировать)
4. T-X (specs нужно создать)
5. T-888 (specs нужно создать)
6. T-850 (64 specs — уже у Alice, импортировать)
7. T-900 (74 specs — уже у Alice, импортировать)
8. T-600 (75 specs — уже у Alice, импортировать)
9. HK-Tank (99 specs — уже у Alice, импортировать)
10. HK-Aerial (89 specs — уже у Alice, импортировать)

Import strategy: `concepts/alisa_14_models_specs.json` содержит 14 готовых моделей — можно импортировать напрямую.

### Phase 4: All 162 models (v1.7.3)
- Mass-update с automated script для оставшихся 152 моделей
- Каждая модель должна иметь ≥50 specs (минимум)
- Использовать web-search для каждой модели

### Phase 5: Final verification (v1.7.4)
- Run V_ALICE_SPECS на всех 162 моделях → все должны PASS
- Run V_COST_BREAKDOWN → все должны PASS
- Run V_PHYSICS_VERIFICATION → все должны PASS
- Run V_WEB_VERIFICATION → все tech должны PASS

## Alice's reference files (использовать как вдохновение)

- `concepts/alisa_14_models_specs.json` — 14 моделей с 75-174 specs каждая
- `concepts/alice_solutions_verification_v1_0_f_27.md` — 15+ tech solutions verified
- `concepts/comprehensive_verification_results.json` — 92/100 verified, 10 errors fixed
- `concepts/full_verification_results.json` — 49 verified facts
- `concepts/alisa_complete_work_2026-10-19.zip` — full Alice work (2.2 MB)

## Пример: GRACE-X (уже переработан в Alice-style)

См. `concepts/grace_x_alice_style_specs.json`:
- specs_count: 87
- specs: полная таблица Параметр→Значение с категориями
- technologies: 25 с web-источниками
- cost_breakdown: $9.2M (vs archive estimate $10-15M, within tolerance)
- physics_verification: 45 km/h BURST (requires 2.5 kW vs 1.2 kW available)
- verification_status: verified
- web_sources: 12+ источников с URL

## Ожидаемый результат

После Phase 5:
- Все 162 модели соответствуют Alice's стандарту
- V_ALICE_SPECS: 100% PASS
- V_COST_BREAKDOWN: 100% PASS
- V_PHYSICS_VERIFICATION: 100% PASS
- V_WEB_VERIFICATION: 100% PASS
- Coverage: 100% (с ≥2 web sources per claim)
- Errors: 0 (vs Alice 10 — мы строим на её исправлениях)
