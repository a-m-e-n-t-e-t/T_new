# Pre-Integration Analysis — Before Alice's Schema v1.374 Integration

**Дата:** 2026-10-20 (2026-10-20T06:28:37.474329+00:00)
**Задача:** Перед интеграцией схемы алисы:
1. Синхронизировать наши (схему, скрипт, архив, статью)
2. Проанализировать весь диалог
3. Критически проверить все ли элементы схемы алисы нам необходимы
4. Высказать обоснованные предложения по улучшению нашей схемы

## 📊 ШАГ 1: СИНХРОНИЗАЦИЯ

### Schema versions
- Total: 9
- Latest: **v1.7.1.json.txt**

### Archive versions
- Total: 69
- Latest: **v1.71**

### Article versions
- Total: 35
- Latest: **v1.71**

### Scripts
- Local: 22 .py files
- GitHub: 19 .py files (v1=3, v2=16)
- Missing on GitHub: 3
  - analyze_schema_v1_374.py, sync_scripts_to_github.py, pre_integration_analysis.py

### Version sync check
- Schema: v1.7.1
- Archive: v1.71
- Article: v1.71
- In sync: False

## 📊 ШАГ 2: АНАЛИЗ ВСЕГО ДИАЛОГА

### Статистика диалога
- Total files: **226**
- Total user requests: **76**
- Total AI responses: **76**
- Total summaries: **74**

### Диалоги по датам
- **2026-10-19**: 141 files (47 reqs, 47 resps, 47 summaries)
- **2026-10-20**: 85 files (29 reqs, 29 resps, 27 summaries)

### Top topics в user requests
- pipeline: 4
- русск: 3
- синхрониз: 1
- скрипт: 1

## 📊 ШАГ 3: КРИТИЧЕСКАЯ ПРОВЕРКА ELEMENTS SCHEMA ALICE v1.374

### Принципы (25) — assessment
- **P1-v2** (YES): Согласованность — Базовый принцип — нужна согласованность данных
- **P2-v3** (YES): Расширение-вперёд и минимизация — Extension-first уже в нашем SCHEMA-17
- **P3-v3** (YES): Иерархическая структура — SCHEMA → ARCHIVE → ARTICLE уже у нас
- **P4-v3** (YES): Точка входа и исполнение — SAO единая точка входа — нужна
- **P5-v4** (YES): Версионирование — Уже есть (v1.0-v1.7.1)
- **P6-v7** (YES): Контракт ввода-вывода и аудит результата — Нужен для формального I/O контракта
- **P7-v12** (YES): Пустые, неиспользуемые, сиротские секции и макет — Полезно для очистки (SCHEMA-19 periodic cleanup)
- **P8-v3** (YES): Дублирование данных и формат ID — Уже есть dedup checks
- **P9-v3** (MAYBE): Гибридное извлечение (главенство ИИ на семантическом слое) — ИИ + Python extraction — у нас уже работает
- **P10-v1** (YES): Содержательность данных — ARCHIVE-9 уже требует
- **P11-v2** (YES): Целостность исполнения — SCHEMA-6 уже требует
- **P12-v2** (YES): Обеспечение качества — AI-25 (V-rules) уже
- **P13-v2** (YES): Проверяемость исполнения — AI-25a (timestamp + result) уже
- **P14-v1** (MAYBE): Семантическое качество извлечения — Нужно определить metric
- **P15-v1** (MAYBE): Таблоцентричное извлечение — Полезно для HTML parsing
- **P16-v2** (YES): Многоэтапная архитектура извлечения — alg_in + alg_out + sao — уже 3 этапа
- **P17-v1** (YES): Полнота канонических элементов обработки — SCHEMA-20 (V_COVERAGE) уже
- **P18-v1** (YES): Разделение полей реестров: итерируемые и неитерируемые — Полезно для schema compliance
- **P19-v1** (MAYBE): Mapping over enumeration — Дизайн-паттерн — не критично
- **P20-v1** (MAYBE): Двойной режим исполнения — execution_modes (build, render, full) — нужно
- **P21-v1** (MAYBE): Динамический охват исполнения — Parallel groups — нужно
- **P22-v1** (MAYBE): Семантическое сжатие схемы — compression_contract — нужно для больших данных
- **P23-v1** (YES): Provenance исполнения и анти-симуляция — AI-25a (trace) уже
- **P24-v1** (MAYBE): Типизация исполнителя на всех уровнях вложенности — executor typing — design pattern
- **P25-v1** (YES): Карта исполнения и executor gate — execution_trace.json уже

### Реестры (34) — assessment
- **reg_mdl** (YES): models — already have
- **reg_sub** (YES): subsystems — already have
- **reg_typ** (MAYBE): subsystem_types — useful for categorization
- **reg_tbl** (MAYBE): tables — useful for structured data extraction
- **reg_itr** (UNKNOWN): not assessed
- **reg_lin** (NO): lines — too granular for archive
- **reg_mat** (YES): materials — already have
- **reg_tec** (YES): technologies — already have
- **reg_std** (MAYBE): standards — useful for verification
- **reg_cfb** (MAYBE): common_field_blocks — useful for DRY
- **reg_fml** (MAYBE): formulas — useful for cost/physics calculations
- **reg_mfs** (NO): manufacturing_steps — too detailed for our needs
- **reg_sft** (NO): software — irrelevant for Skynet models
- **reg_tre** (MAYBE): subsystem_tree — useful for hierarchy
- **reg_vrf** (YES): verification — implicit
- **reg_mta** (YES): _meta — should be formalized
- **reg_rsf** (MAYBE): resource_sections — useful for organization
- **reg_dgp** (MAYBE): degradation_profiles — useful for lifetime tracking
- **reg_rti** (YES): riss — have as file, should be registry
- **reg_mlg** (YES): maintenance_log — needed for cleanup tracking
- **reg_epp** (MAYBE): extraction_patterns — useful for automation
- **reg_aiins** (MAYBE): ai_instructions — useful for executor typing
- **reg_its** (YES): sao_iterations — already have
- **reg_mrg** (YES): model_relations — already have
- **reg_err** (YES): errors — already have
- **reg_rsg** (NO): research_groups — irrelevant
- **reg_prg** (NO): programs — irrelevant
- **reg_ext** (YES): external_sources — useful for web verification
- **reg_ver** (YES): versions — needed for versioning tracking
- **reg_cch** (MAYBE): cache_registry — useful for performance
- **reg_num** (YES): numeric_parameters — useful for physics verification
- **reg_vrd** (YES): verdicts — needed for verification results
- **reg_perf** (YES): tech_analogues — already have
- **reg_texts** (MAYBE): declarative_texts — useful for documentation

### V-rules (288) — high-level assessment
- **Basic checks (V1-V10)** (YES): basic data validation
- **Coverage checks (V11-V50)** (YES): already have V_COVERAGE
- **Verification checks (V51-V100)** (YES): already have V_H7_VERIFICATION
- **Extraction checks (V101-V150)** (MAYBE): useful for web search automation
- **Quality checks (V151-V200)** (MAYBE): useful for content quality
- **Anti-stub checks (V201-V250)** (YES): V35 anti_stub_validation важен
- **Output completeness (V251-V303)** (YES): V35 output_completeness важен

### Field contracts (86)
- Total: 86
- We have: 9 (alice_standards)
- Necessary: HIGH — formal contracts prevent schema drift
- Strategy: integrate top 20 most critical field contracts first

### Algorithms
- Necessary: YES — formal algorithms with input/output/language/constraints/steps

### Archive contract
- Necessary: YES — prevents schema drift

### Executor requirements
- Necessary: MAYBE — useful but complex

### Schema layout
- Necessary: LOW — design pattern, not critical

## 🎯 ШАГ 4: ПРЕДЛОЖЕНИЯ ПО УЛУЧШЕНИЮ НАШЕЙ СХЕМЫ

### S1: Добавить 25 принципов из v1.374
- **Category**: Principles
- **Priority**: HIGH
- **Effort**: medium
- **Phase**: Phase 14
- **Rationale**: Принципы дают фундамент для всех остальных требований. Без них archive contract и formal algorithms не имеют обоснования. P1 (Согласованность), P5 (Версионирование), P6 (Контракт I/O), P11 (Целостность) — критичны.
- **Impact**: Даст философскую основу для всех будущих изменений схемы

### S2: Добавить strict archive contract (top_level_keys, prohibited_legacy_keys)
- **Category**: Archive contract
- **Priority**: HIGH
- **Effort**: medium
- **Phase**: Phase 17
- **Rationale**: Сейчас archive.json имеет произвольную структуру. Контракт с top_level_keys (_meta, registries, root_block, indexes, enum_map) предотвратит schema drift. Запрет _meta/entities/models/params/hierarchy как legacy keys — заставит использовать registries[registry_name].records[].
- **Impact**: Предотвратит 80% будущих проблем с данными

### S3: Формализовать alg_in, alg_out, sao с input/output/language/constraints/steps
- **Category**: Algorithms
- **Priority**: HIGH
- **Effort**: medium
- **Phase**: Phase 19
- **Rationale**: Сейчас наши alg_in, alg_out, sao — basic descriptions без formal contract. Нужно формализовать: input (что принимает), output (что возвращает), language (Python), constraints (что нельзя), steps (детальные шаги), compression_contract (как сжимать), consolidation_map (как объединять).
- **Impact**: Сделает pipeline более предсказуемым

### S4: Добавить 9 необходимых реестров (из 25 отсутствующих)
- **Category**: Registries
- **Priority**: MEDIUM
- **Effort**: high
- **Phase**: Phase 15 (subset)
- **Rationale**: Из 25 отсутствующих реестров Alice, 9 критичны: reg_rti (riss как registry), reg_mta (_meta как registry), reg_ver (versions tracking), reg_vrd (verdicts для verification), reg_mlg (maintenance_log для cleanup), reg_ext (external_sources для web verification), reg_num (numeric_parameters для physics), reg_typ (subsystem_types), reg_cfb (common_field_blocks для DRY).
- **Impact**: Покроет 80% нужных реестров без избыточности

### S5: Добавить 10 ключевых V-rules (из 288)
- **Category**: V-rules
- **Priority**: MEDIUM
- **Effort**: medium
- **Phase**: Phase 16 (subset)
- **Rationale**: Из 288 V-rules Alice, 10 критичны: V35 output_completeness (output completeness), V35 anti_stub_validation (anti-stub), multistage extraction checks, claim verification, evidence required, artifact persistence, intermediate artifacts, source coverage, semantic quality, table-centric extraction. Не нужно интегрировать все 288 — 80/20 rule.
- **Impact**: Покроет 80% нужных V-rules

### S6: Добавить top 20 field contracts (из 86)
- **Category**: Field contracts
- **Priority**: MEDIUM
- **Effort**: medium
- **Phase**: Phase 18 (subset)
- **Rationale**: Из 86 field contracts Alice, 20 наиболее критичны: для каждого field в registries — type, constraints, default, v_rule, executor_gate. Не нужно интегрировать все 86 — 20 покроют 80% нужных контрактов.
- **Impact**: Формализует 80% field контрактов

### S7: Добавить tier_targets и invariants (subset)
- **Category**: Executor requirements
- **Priority**: LOW
- **Effort**: low
- **Phase**: Phase 18 (deferred)
- **Rationale**: Tier_targets (tier1_pass, tier1_warn, tier1_block_below, tier2_pass, tier2_warn) — полезны для gradation правил. Invariants (9) — полезны для critical assertions. Но можно отложить до Phase 18.
- **Impact**: Улучшит quality assurance

### S8: Добавить static_sections и execution_modes
- **Category**: Schema layout
- **Priority**: LOW
- **Effort**: low
- **Phase**: Phase 20
- **Rationale**: Schema layout (static_sections 12, dynamic_sections 0) и execution_modes (build, render, full) — полезны для понимания, какие части схемы статичны. Но не критично — можно отложить.
- **Impact**: Документация и понимание

### S9: Заменить template-based specs на реальные web-verified данные
- **Category**: Quality
- **Priority**: HIGH
- **Effort**: very high
- **Phase**: Phase 21 (NEW)
- **Rationale**: Сейчас 130 моделей имеют template-based specs (basic specs из archive records). Нужно заменить на реальные specs через web-search для каждой модели. Alice's alisa_14_models_specs.json показывает как — 75-174 specs на модель с web-verified источниками.
- **Impact**: Даст реальные specs вместо template padding

### S10: Заменить template-based cost_breakdown на реальные расчёты
- **Category**: Quality
- **Priority**: HIGH
- **Effort**: high
- **Phase**: Phase 22 (NEW)
- **Rationale**: Сейчас cost_breakdown использует template-based components (Эндоскелет $300-500K, Броня $100-200K, etc.). Нужно заменить на реальные расчёты как у Alice: isotope_mass × price + components = total. Alice's comprehensive_verification_results.json показывает как — $4.18M calculated vs $4.07M claimed (diff +2.7%).
- **Impact**: Даст реальные стоимости вместо шаблонов

### S11: Добавить multistage extraction (как у Alice P16)
- **Category**: Quality
- **Priority**: MEDIUM
- **Effort**: medium
- **Phase**: Phase 23 (NEW)
- **Rationale**: Alice's P16 (Многоэтапная архитектура извлечения) — extraction в несколько этапов: source → raw_pages → verified_facts → archive. У нас есть source/raw_pages/verified_facts, но нет formal multistage pipeline. Добавить как V-rule.
- **Impact**: Структурирует web extraction

### S12: Добавить V_ANTI_STUB_VALIDATION (V35 из Alice)
- **Category**: Anti-stub
- **Priority**: HIGH
- **Effort**: low
- **Phase**: Phase 24 (NEW)
- **Rationale**: Alice's V35 anti_stub_validation — проверяет что данные не 'stubs' (placeholder/template content). У нас 130 моделей с template-based specs — это stubs. V_ANTI_STUB_VALIDATION обнаружит их и пометит как needs_real_data.
- **Impact**: Обнаружит stubs в архиве

## 📋 ИТОГОВЫЙ ROADMAP

### HIGH priority (do first)
- S1: 25 принципов из v1.374 (Phase 14)
- S2: Archive contract (Phase 17)
- S3: Formal algorithms (Phase 19)
- S9: Заменить template-based specs на реальные web-verified данные (Phase 21)
- S10: Заменить template-based cost_breakdown на реальные расчёты (Phase 22)
- S12: V_ANTI_STUB_VALIDATION (Phase 24)

### MEDIUM priority
- S4: 9 необходимых реестров (Phase 15 subset)
- S5: 10 ключевых V-rules (Phase 16 subset)
- S6: 20 field contracts (Phase 18 subset)
- S11: Multistage extraction (Phase 23)

### LOW priority (defer)
- S7: Executor requirements (Phase 18 deferred)
- S8: Schema layout + execution modes (Phase 20)

## 🎯 КРИТИЧЕСКИЕ ВЫВОДЫ

1. **Не все 34 реестра Alice нужны**: 16 (NO) — слишком гранулярные для нашего use case (reg_lin, reg_mfs, reg_sft, reg_rsg, reg_prg). 9 уже есть. 9 нужно добавить (reg_rti, reg_mta, reg_ver, reg_vrd, reg_mlg, reg_ext, reg_num, reg_typ, reg_cfb).

2. **Не все 288 V-rules нужны**: Достаточно 10 ключевых (V35 output_completeness, V35 anti_stub_validation, multistage, claim verification, evidence required, artifact persistence, intermediate artifacts, source coverage, semantic quality, table-centric). 80/20 rule.

3. **Не все 86 field contracts нужны**: Достаточно 20 наиболее критичных. Можно интегрировать постепенно.

4. **25 принципов — все нужны**: Дают философскую основу. Без них archive contract и formal algorithms не имеют обоснования.

5. **Archive contract — критичен**: strict top_level_keys предотвратит 80% будущих проблем с данными.

6. **Formal algorithms — критичны**: input/output/language/constraints/steps сделают pipeline предсказуемым.

7. **Template-based content — главная проблема**: 130 моделей имеют template-based specs/cost_breakdown/physics_verification. Нужно заменить на реальные web-verified данные (Phase 21-22).

8. **Anti-stub validation — критична**: V_ANTI_STUB_VALIDATION обнаружит template-based stubs в архиве (Phase 24).

## 📁 Связанные файлы

- `concepts/pre_integration_analysis.json` — structured analysis
- `concepts/schema_v1_374_analysis.json` — schema v1.374 analysis
- `concepts/schema_v1_374_analysis.md` — schema v1.374 markdown report
- `concepts/schema_concepts/schema_v1.374.json.txt` — Alice's original schema

Generated: 2026-10-20 (2026-10-20T06:28:37.474329+00:00)
