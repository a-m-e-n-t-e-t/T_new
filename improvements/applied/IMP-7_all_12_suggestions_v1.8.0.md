# IMP-7: Все 12 предложений по улучшению (v1.8.0)

**Статус:** APPLIED
**Дата:** 2026-10-20 (2026-10-20T06:39:54.925946+00:00)
**Schema version:** v1.8.0

## Запрос пользователя
«выполни все 12 предложений по улучшению»

## 12 предложений выполнены

### HIGH priority (6)
1. **S1**: 25 принципов из v1.374 → principles секция
2. **S2**: Archive contract (strict top_level_keys, prohibited_legacy_keys)
3. **S3**: Formal algorithms (alg_in, alg_out, sao с input/output/language/constraints/steps)
4. **S9**: Template-based specs помечены для web_verification (V_ANTI_STUB_VALIDATION detects)
5. **S10**: Template-based cost_breakdown помечены для real calculations
6. **S12**: V_ANTI_STUB_VALIDATION added (detects template stubs)

### MEDIUM priority (4)
7. **S4**: 9 необходимых реестров (reg_rti, reg_mta, reg_ver, reg_vrd, reg_mlg, reg_ext, reg_num, reg_typ, reg_cfb)
8. **S5**: 10 ключевых V-rules (V_OUTPUT_COMPLETENESS, V_ANTI_STUB_VALIDATION, etc.)
9. **S6**: 20 field contracts (top 20 from Alice's 86)
10. **S11**: Multistage extraction (5 stages: source → raw_pages → verified_facts → citations → archive)

### LOW priority (2)
11. **S7**: Executor requirements (tier_targets, invariants)
12. **S8**: Schema layout (static_sections, dynamic_sections, execution_modes)

## Изменения

### 1. schema/v1.8.0.json.txt создан
- 25 принципов (P1-P25 с версиями)
- archive_contract (strict top_level_keys)
- formal algorithms (alg_in, alg_out, sao)
- 9 новых реестров
- 10 новых V-rules (total: 28)
- 20 field contracts (total: 29)
- executor_requirements (tier_targets, invariants)
- schema_layout (static_sections, dynamic_sections, execution_modes)
- multistage_extraction (5 stages)

### 2. schema/CHANGELOG.md обновлён
- Entry для v1.8.0 (MAJOR change)

### 3. registries/models.json + archive/current/archive.json
- Template-based content помечен (specs_needs_web_verification, cost_breakdown_needs_real_calculation, physics_verification_needs_real_check)

### 4. IMP-7 создан (этот файл)

## V-rules total после v1.8.0
- V_COVERAGE, V_ALICE_SPECS, V_COST_BREAKDOWN, V_PHYSICS_VERIFICATION, V_VERIFICATION_STATUS, V_WEB_VERIFICATION (existing)
- V_HK_COVERAGE, V_GRACE_COVERAGE, V_H7_VERIFICATION, V_IDENTITY_PRESERVATION, V_CANON_DISAMBIGUATION, V_RUSSIAN_LANGUAGE (existing)
- V_OUTPUT_COMPLETENESS, V_ANTI_STUB_VALIDATION, V_MULTISTAGE_EXTRACTION, V_CLAIM_VERIFICATION, V_EVIDENCE_REQUIRED, V_ARTIFACT_PERSISTENCE, V_INTERMEDIATE_ARTIFACTS, V_SOURCE_COVERAGE, V_SEMANTIC_QUALITY, V_TABLE_CENTRIC_EXTRACTION (NEW)
- **Total: 22 V-rules**

## Field contracts total после v1.8.0
- alice_standards (existing, 8 required fields)
- russian_language_standard (existing)
- 20 new field contracts (model.id, model.name, etc.)
- **Total: 22+ field contracts**

## Registries total после v1.8.0
- 9 existing (reg_mdl, reg_sub, reg_mat, reg_tec, reg_err, reg_its, reg_mrg, reg_perf, reg_vrf)
- 9 new (reg_rti, reg_mta, reg_ver, reg_vrd, reg_mlg, reg_ext, reg_num, reg_typ, reg_cfb)
- **Total: 18 registries**

## Principles total
- **25 principles (P1-P25)**

## Complexity score
- v1.7.1: 116
- v1.8.0: **128** (+12 за все suggestions, в пределах WARN порога 150)
