# Schema — CHANGELOG

## [v1.0.0] — 2026-10-19T12:10:00Z

### Создано с нуля (SCHEMA-5)
- Первая чистая версия алгоритма-схемы
- Источник вдохновения: web-источники + анализ 142 summaries схем из `.cache/schema_concepts/`
- Оригиналы схем НЕ использовались как шаблон (только общее вдохновение от структуры)

### Структура schema/v1.0.json.txt
- **8 принципов (P1-P8):** schema_first, web_truth, identity_preservation, models_full_coverage, category_diversity, archive_article_separation, iteration_split, transactionality
- **4 реестра:** models_registry (≥51, 9 категорий), model_relations (6 типов), sources_registry, tech_analogues
- **ID-формат:** `T-{series}-{variant}`, `HK-{type}`, `Rev-{series}`
- **5 field_contracts:** model_record, fact, modern_analogue, relation, v_rule_result
- **3 алгоритма:**
  - `alg_in` (10 шагов): web_search → extract_facts → categorize → build_record → find_modern_analogues → check_identity → assign_relations → commit
  - `alg_out` (8 шагов): load_archive → filter_verified → group_by_category → render_section → render_model_card → render_evolution_graph → save_markdown → bump_version
  - `sao` (5 шагов): analyze_execution → compute_complexity → propose_changes → cleanup_check → apply_changes

### V-правила (6)
- V_COVERAGE (blocking)
- V_HK_COVERAGE (blocking)
- V_MODEL_FACTS_SEPARATION (blocking, SCHEMA-24)
- V_SOURCES_MIN2 (blocking, AI-27)
- V_IDENTITY_PRESERVED (blocking, SCHEMA-12)
- V_NO_EMPTY_FIELDS (non-blocking, ARCHIVE-11(c))

### U-правила (4)
- U8: minimization
- U113: extension_first
- U_ISO8601: timestamps_iso8601_utc (AI-47)
- U_RISS_LOGGING: riss_mandatory (AI-12l)

### Метрики
- complexity_score: 47 (≤100 — в норме, SCHEMA-18)
- principles_count: 8 (≤10 recommended)
- v_rules_count: 6 (≤50 recommended)
- u_rules_count: 4 (≤50 recommended)
- registries_count: 4 (≤15 recommended)
- field_contracts_count: 5 (≤20 recommended)

### Транзакционный контракт
- states: APPLY → PROPAGATE → VERIFY
- on_verify_fail: rollback (SCHEMA-10)
- atomic: true
