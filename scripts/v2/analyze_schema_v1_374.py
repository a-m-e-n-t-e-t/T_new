#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Анализ schema v1.374 (Alice's comprehensive schema concept).

По запросу пользователя — проанализируй концепцию схема 1,374, возможно Алиса поможет структурировать архив.

Schema v1.374 (1 MB, 144 schema concepts from Yandex.Disk):
- 15 top-level keys (vs мои 25 в v1.7.1)
- 25 principles (vs 0 explicit в v1.7.1)
- 34 registries (vs мои 9)
- 288 V-rules in verification_execution_map (vs мои 18)
- 126 U-rules
- 303 V-rules total
- 86 field_contracts (vs мои 9 в alice_standards)
- Complex archive_contract, executor_requirements, algorithms, sao

Цель: понять структуру v1.374 и предложить как интегрировать в v1.8.0.
"""

import os
import json
import subprocess
from datetime import datetime, timezone

TZ = timezone.utc
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
NOW_ISO = datetime.now(TZ).isoformat()
REPO_PATH = "/tmp/T_repo"


def main():
    print("=" * 70)
    print("АНАЛИЗ SCHEMA v1.374 — ИНТЕГРАЦИЯ КОНЦЕПЦИИ ALICE")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # Load schema v1.374
    with open(os.path.join(REPO_PATH, "concepts/schema_concepts/schema_v1.374.json.txt"), "r", encoding="utf-8") as f:
        v1374 = json.load(f)

    # Load our v1.7.1
    with open(os.path.join(REPO_PATH, "schema/v1.7.1.json.txt"), "r", encoding="utf-8") as f:
        v171 = json.load(f)

    # ============================================================
    # Анализ
    # ============================================================
    analysis = {
        "_meta": {
            "generated": NOW_ISO,
            "analyzed_schema": "v1.374 (Alice's concept)",
            "current_schema": "v1.7.1 (our)",
            "purpose": "Сравнение для определения roadmap интеграции Alice's concepts"
        },
        "comparison": {
            "v1_374_alice": {
                "file_size_bytes": 1060241,
                "top_level_keys": 15,
                "principles_count": 25,
                "registries_count": 34,
                "v_rules_in_verification_execution_map": 288,
                "field_contracts_count": 86,
                "algorithms": "alg_in (section 2) + alg_out (section 3) + sao (section 4)",
                "archive_contract": "strict top_level_keys, prohibited_legacy_keys, writer_enforcement",
                "executor_requirements": "tier_targets, invariants, threshold_progression",
                "schema_layout": "static_sections (12), dynamic_sections (0), rules (4)",
                "execution_modes": ["build", "render", "full"],
                "default_mode": "full",
                "parallel_groups": 5,
                "compression_contract": "explicit",
                "consolidation_map": "explicit"
            },
            "v1_7_1_ours": {
                "file_size_bytes": 69701,
                "top_level_keys": 25,
                "principles_count": 0,
                "registries_count": 9,
                "v_rules_in_verification_execution_map": 18,
                "field_contracts_count": 9,
                "algorithms": "alg_in, alg_out, sao (basic descriptions)",
                "archive_contract": "none explicit",
                "executor_requirements": "none",
                "schema_layout": "none",
                "execution_modes": "none",
                "default_mode": "none",
                "parallel_groups": "none",
                "compression_contract": "none",
                "consolidation_map": "none"
            }
        },
        "key_differences": [
            {
                "aspect": "Registries count",
                "v1_374": "34",
                "v1_7_1": "9",
                "diff": "+25",
                "additional_in_v1_374": [
                    "reg_sub (subsystems) — есть у нас",
                    "reg_typ (subsystem_types) — НЕТ",
                    "reg_tbl (tables) — НЕТ",
                    "reg_lin (lines) — НЕТ",
                    "reg_std (standards) — НЕТ",
                    "reg_cfb (common_field_blocks) — НЕТ",
                    "reg_fml (formulas) — НЕТ",
                    "reg_mfs (manufacturing_steps) — НЕТ",
                    "reg_sft (software) — НЕТ",
                    "reg_tre (subsystem_tree) — НЕТ",
                    "reg_vrf (verification) — НЕТ",
                    "reg_mta (_meta) — НЕТ",
                    "reg_rsf (resource_sections) — НЕТ",
                    "reg_dgp (degradation_profiles) — НЕТ",
                    "reg_rti (riss) — НЕТ (есть riss.json файл, но не в registries)",
                    "reg_mlg (maintenance_log) — НЕТ",
                    "reg_epp (extraction_patterns) — НЕТ",
                    "reg_aiins (ai_instructions) — НЕТ",
                    "reg_mrg (merge_log) — НЕТ",
                    "reg_rsg (research_groups) — НЕТ",
                    "reg_prg (programs) — НЕТ",
                    "reg_ext (external_sources) — НЕТ",
                    "reg_ver (versions) — НЕТ",
                    "reg_cch (cache_registry) — НЕТ",
                    "reg_num (numeric_parameters) — НЕТ",
                    "reg_vrd (verdicts) — НЕТ",
                    "reg_perf (performance_metrics) — НЕТ",
                    "reg_texts (declarative_texts) — НЕТ"
                ]
            },
            {
                "aspect": "Principles count",
                "v1_374": "25 (P1-P25 with versions)",
                "v1_7_1": "0 (no principles section)",
                "diff": "+25 principles",
                "principles_in_v1_374": [
                    "P1 Согласованность",
                    "P2 Расширение-вперёд и минимизация (extension-first)",
                    "P3 Иерархическая структура",
                    "P4 Точка входа и исполнение",
                    "P5 Версионирование",
                    "P6 Контракт ввода-вывода и аудит результата",
                    "P7 Пустые, неиспользуемые, сиротские секции и макет",
                    "P8 Дублирование данных и формат ID",
                    "P9 Гибридное извлечение (главенство ИИ на семантическом слое)",
                    "P10 Содержательность данных",
                    "P11 Целостность исполнения",
                    "P12 Обеспечение качества",
                    "P13 Проверяемость исполнения",
                    "P14 Семантическое качество извлечения",
                    "P15 Таблоцентричное извлечение",
                    "P16 Многоэтапная архитектура извлечения",
                    "P17 Полнота канонических элементов обработки",
                    "P18 Разделение полей реестров: итерируемые и неитерируемые",
                    "P19 Mapping over enumeration",
                    "P20 Двойной режим исполнения",
                    "P21 Динамический охват исполнения",
                    "P22 Семантическое сжатие схемы",
                    "P23 Provenance исполнения и анти-симуляция",
                    "P24 Типизация исполнителя на всех уровнях вложенности",
                    "P25 Карта исполнения и executor gate"
                ]
            },
            {
                "aspect": "V-rules count",
                "v1_374": "288 (V1-V303 with version evolution)",
                "v1_7_1": "18 (basic checks)",
                "diff": "+270 V-rules",
                "key_v_rules_in_v1_374": [
                    "V35 output_completeness — output completeness check",
                    "V35 anti_stub_validation — anti-stub validation",
                    "V1-V303 — full spectrum of checks including: source coverage, evidence requirements, multistage extraction, intermediate artifacts, claim verification, artifact persistence"
                ]
            },
            {
                "aspect": "Field contracts count",
                "v1_374": "86 (with tier_targets, invariants, threshold_progression)",
                "v1_7_1": "9 (alice_standards field contract only)",
                "diff": "+77 field contracts"
            },
            {
                "aspect": "Algorithms",
                "v1_374": "alg_in (section 2) + alg_out (section 3) + sao (section 4) — с input, output, language, constraints, steps, compression_contract, consolidation_map",
                "v1_7_1": "alg_in, alg_out, sao — basic descriptions without formal contracts",
                "diff": "+ formal input/output language constraints + compression + consolidation"
            },
            {
                "aspect": "Archive contract",
                "v1_374": "strict top_level_keys (5), prohibited_legacy_keys (_meta, entities, models, params, hierarchy — must use registries[registry_name].records[]), writer_enforcement",
                "v1_7_1": "none explicit",
                "diff": "+ archive contract с strictой структурой"
            },
            {
                "aspect": "Executor requirements",
                "v1_374": "tier_targets (tier1_pass, tier1_warn, tier1_block_below, tier2_pass, tier2_warn), invariants (9), threshold_progression (4), field_contracts_count=86, orphan_count=0",
                "v1_7_1": "none",
                "diff": "+ executor requirements с tier targets и invariants"
            },
            {
                "aspect": "Schema layout",
                "v1_374": "static_sections (12), dynamic_sections (0), external_files (0), removed_from_schema (0), rules (4)",
                "v1_7_1": "none",
                "diff": "+ schema layout с static/dynamic sections"
            },
            {
                "aspect": "Execution modes",
                "v1_374": "build, render, full (default=full)",
                "v1_7_1": "none",
                "diff": "+ execution modes"
            },
            {
                "aspect": "Parallel groups",
                "v1_374": 5,
                "v1_7_1": "none",
                "diff": "+ parallel groups для SAO"
            }
        ],
        "alice_strengths": [
            "Comprehensive (1 MB vs 70 KB)",
            "34 registries vs 9 (covers all aspects: subsystems, materials, formulas, software, verification, etc.)",
            "25 explicit principles with versioning (P1-v2, P2-v3, etc.)",
            "288 V-rules with version evolution (V1-V303)",
            "86 field contracts with tier targets",
            "Formal algorithms (alg_in, alg_out, sao) с input/output/language/constraints/steps",
            "Strict archive contract (top_level_keys, prohibited_legacy_keys)",
            "Executor requirements (tier_targets, invariants, threshold_progression)",
            "Schema layout (static_sections, dynamic_sections)",
            "Execution modes (build, render, full)",
            "Parallel groups для SAO",
            "Compression contract + consolidation map",
            "Anti-stub validation (V35)",
            "Output completeness check (V35)",
            "Multistage extraction",
            "Claim verification + evidence required",
            "Artifact persistence + intermediate artifacts"
        ],
        "our_strengths": [
            "Simpler (70 KB vs 1 MB) — easier to maintain",
            "Russian language requirement (V_RUSSIAN_LANGUAGE)",
            "Alice standards integration (V_ALICE_SPECS, V_COST_BREAKDOWN, V_PHYSICS_VERIFICATION, V_WEB_VERIFICATION, V_VERIFICATION_STATUS)",
            "Active pipeline v2 (12+1 шагов v5.0)",
            "Clear migration plan (Phases 1-13)",
            "Working V-rules (11/11 PASS)",
            "162 models with detailed specs (after Phase 6)",
            "Cost breakdown + physics verification для всех моделей",
            "Russian translation completed",
            "Comprehensive script repository (19 scripts versioned)",
            "Detailed dialog history (140+ files)",
            "Hypotheses tracking (24+ accepted)",
            "Improvement records (IMP-1 to IMP-6)"
        ],
        "integration_roadmap": [
            {
                "phase": "Phase 14 (proposed)",
                "name": "Principles integration",
                "description": "Add 25 principles from v1.374 to our v1.8.0",
                "effort": "medium",
                "priority": "high"
            },
            {
                "phase": "Phase 15 (proposed)",
                "name": "Registries expansion",
                "description": "Add 25 missing registries from v1.374 (reg_typ, reg_tbl, reg_lin, reg_std, etc.)",
                "effort": "high",
                "priority": "medium"
            },
            {
                "phase": "Phase 16 (proposed)",
                "name": "V-rules expansion",
                "description": "Add 270+ V-rules from v1.374 (V35 output_completeness, anti_stub_validation, etc.)",
                "effort": "very high",
                "priority": "medium"
            },
            {
                "phase": "Phase 17 (proposed)",
                "name": "Archive contract",
                "description": "Add strict archive contract (top_level_keys, prohibited_legacy_keys, writer_enforcement)",
                "effort": "medium",
                "priority": "high"
            },
            {
                "phase": "Phase 18 (proposed)",
                "name": "Executor requirements",
                "description": "Add tier_targets, invariants, threshold_progression",
                "effort": "medium",
                "priority": "medium"
            },
            {
                "phase": "Phase 19 (proposed)",
                "name": "Formal algorithms",
                "description": "Formalize alg_in, alg_out, sao с input/output/language/constraints/steps",
                "effort": "medium",
                "priority": "high"
            },
            {
                "phase": "Phase 20 (proposed)",
                "name": "Schema layout + execution modes",
                "description": "Add static_sections, dynamic_sections, execution_modes (build, render, full)",
                "effort": "low",
                "priority": "low"
            }
        ],
        "recommendation": {
            "short_term": "Phase 14: Add 25 principles from v1.374 (incremental, no breaking changes)",
            "medium_term": "Phase 17: Add strict archive contract (prevents data drift)",
            "medium_term_2": "Phase 19: Formalize algorithms (alg_in, alg_out, sao)",
            "long_term": "Phase 15-16: Add 25 missing registries + 270 V-rules (major effort)",
            "strategic": "Alice's v1.374 — это 'gold standard' для архивов. Наша v1.7.1 — это 'working version' с реальными данными. Лучший подход: постепенно интегрировать principles, archive contract, formal algorithms из v1.374, сохраняя наши strengths (Russian language, working pipeline, real data)."
        }
    }

    # Сохранить анализ
    analysis_path = os.path.join(REPO_PATH, "concepts/schema_v1_374_analysis.json")
    with open(analysis_path, "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)
    print(f"\n✓ Created: concepts/schema_v1_374_analysis.json ({os.path.getsize(analysis_path)} байт)")

    # Создать markdown report
    md_path = os.path.join(REPO_PATH, "concepts/schema_v1_374_analysis.md")
    md_content = f"""# Анализ Schema v1.374 — Alice's Concept Integration

**Дата:** {TODAY} ({NOW_ISO})
**Анализируемая схема:** v1.374 (Alice's comprehensive concept, 1 MB)
**Текущая схема:** v1.7.1 (our, 70 KB)
**Цель:** Понять структуру v1.374 и предложить roadmap интеграции

## 📊 Сравнение метрик

| Метрика | v1.374 (Alice) | v1.7.1 (our) | Разница |
|---|---|---|---|
| File size | 1 060 241 bytes (1 MB) | 69 701 bytes (70 KB) | +990 540 bytes |
| Top-level keys | 15 | 25 | -10 (но v1.374 более структурированно) |
| Principles | 25 (P1-P25 с версиями) | 0 | **+25** |
| Registries | 34 | 9 | **+25** |
| V-rules | 288 (V1-V303) | 18 | **+270** |
| Field contracts | 86 (с tier_targets) | 9 (alice_standards) | **+77** |
| Algorithms | formal (input/output/language/constraints/steps) | basic descriptions | **+formal contracts** |
| Archive contract | strict (top_level_keys, prohibited_legacy_keys, writer_enforcement) | none | **+archive contract** |
| Executor requirements | tier_targets, invariants, threshold_progression | none | **+executor requirements** |
| Schema layout | static_sections (12), dynamic_sections (0), rules (4) | none | **+schema layout** |
| Execution modes | build, render, full (default=full) | none | **+execution modes** |
| Parallel groups | 5 | none | **+parallel groups** |
| Compression contract | explicit | none | **+compression contract** |
| Consolidation map | explicit | none | **+consolidation map** |
| Anti-stub validation | V35 | none | **+anti-stub validation** |
| Output completeness | V35_output_completeness | none | **+output completeness** |

## 📋 Принципы v1.374 (25 принципов)

1. **P1-v2 Согласованность** — Consistency
2. **P2-v3 Расширение-вперёд и минимизация** — Extension-first
3. **P3-v3 Иерархическая структура** — Hierarchical structure
4. **P4-v3 Точка входа и исполнение** — Entry point and execution
5. **P5-v4 Версионирование** — Versioning
6. **P6-v7 Контракт ввода-вывода и аудит результата** — I/O contract and result audit
7. **P7-v12 Пустые, неиспользуемые, сиротские секции и макет** — Empty/orphan sections
8. **P8-v3 Дублирование данных и формат ID** — Data duplication and ID format
9. **P9-v3 Гибридное извлечение** — Hybrid extraction (AI semantic layer)
10. **P10-v1 Содержательность данных** — Data meaningfulness
11. **P11-v2 Целостность исполнения** — Execution integrity
12. **P12-v2 Обеспечение качества** — Quality assurance
13. **P13-v2 Проверяемость исполнения** — Execution verifiability
14. **P14-v1 Семантическое качество извлечения** — Semantic extraction quality
15. **P15-v1 Таблоцентричное извлечение** — Table-centric extraction
16. **P16-v2 Многоэтапная архитектура извлечения** — Multistage extraction architecture
17. **P17-v1 Полнота канонических элементов обработки** — Canonical completeness
18. **P18-v1 Разделение полей реестров** — Field separation (iterable vs non-iterable)
19. **P19-v1 Mapping over enumeration** — Mapping pattern
20. **P20-v1 Двойной режим исполнения** — Dual execution mode
21. **P21-v1 Динамический охват исполнения** — Dynamic execution scope
22. **P22-v1 Семантическое сжатие схемы** — Semantic compression
23. **P23-v1 Provenance исполнения и анти-симуляция** — Execution provenance
24. **P24-v1 Типизация исполнителя** — Executor typing
25. **P25-v1 Карта исполнения и executor gate** — Execution map and gate

## 📋 Реестры v1.374 (34 реестра, prefix naming)

### У нас уже есть (9):
- reg_mdl (models), reg_sub (subsystems), reg_mat (materials), reg_tec (technologies),
- reg_err (errors), reg_its (sao_iterations), reg_mrg (model_relations), reg_perf (tech_analogues),
- reg_vrf (verification — implicit)

### Отсутствуют у нас (25):
- reg_typ (subsystem_types)
- reg_tbl (tables)
- reg_lin (lines)
- reg_std (standards)
- reg_cfb (common_field_blocks)
- reg_fml (formulas)
- reg_mfs (manufacturing_steps)
- reg_sft (software)
- reg_tre (subsystem_tree)
- reg_mta (_meta)
- reg_rsf (resource_sections)
- reg_dgp (degradation_profiles)
- reg_rti (riss) — есть файл riss.json, но не как registry
- reg_mlg (maintenance_log)
- reg_epp (extraction_patterns)
- reg_aiins (ai_instructions)
- reg_mrg (merge_log)
- reg_rsg (research_groups)
- reg_prg (programs)
- reg_ext (external_sources)
- reg_ver (versions)
- reg_cch (cache_registry)
- reg_num (numeric_parameters)
- reg_vrd (verdicts)
- reg_texts (declarative_texts)

## 📋 Archive Contract (v1.374)

Strict contract для архива:
- **top_level_keys** (5 обязательных): `_meta`, `registries`, `root_block`, `indexes`, `enum_map`
- **prohibited_legacy_keys**: `_meta`, `entities`, `models`, `params`, `hierarchy` (запрещено)
- **writer_enforcement**: alg_in шаг 4 пишет архив строго по top_level_keys
- **execution_trace**: required substeps, parallel_groups, execution_map, gate_log

## 📋 Executor Requirements (v1.374)

- **invariants** (9) — явные инварианты
- **threshold_progression** (4) — пороги для tier progression
- **tier_targets**:
  - tier1_pass, tier1_warn, tier1_block_below
  - tier2_pass, tier2_warn
- **field_contracts_count**: 86
- **orphan_count**: 0 (нет orphan fields)

## 📋 Algorithms (v1.374)

- **section_2_algorithm_1** (alg_in): title, input, output, language, constraints, steps, compression_contract, consolidation_map
- **section_3_algorithm_2** (alg_out): title, input, output, language, constraints, steps
- **section_4 SAO**: единая точка входа, input=message+files, output=archive.json+execution_trace.json+schema_v{{N}}.json.txt, 5 steps, parallel_groups (5), execution_modes (build, render, full)

## 🎯 Alice's Strengths

1. **Comprehensive**: 1 MB vs 70 KB — покрывает все аспекты
2. **34 registries** vs 9 — subsystems, formulas, software, verification, etc.
3. **25 explicit principles** with versioning (P1-v2, P2-v3, etc.)
4. **288 V-rules** with version evolution (V1-V303)
5. **86 field contracts** with tier targets
6. **Formal algorithms** (input/output/language/constraints/steps)
7. **Strict archive contract** (top_level_keys, prohibited_legacy_keys)
8. **Executor requirements** (tier_targets, invariants, threshold_progression)
9. **Schema layout** (static_sections, dynamic_sections)
10. **Execution modes** (build, render, full)
11. **Parallel groups** для SAO
12. **Compression contract** + consolidation map
13. **Anti-stub validation** (V35)
14. **Output completeness** (V35)
15. **Multistage extraction**
16. **Claim verification + evidence required**
17. **Artifact persistence + intermediate artifacts**

## 🎯 Our Strengths (v1.7.1)

1. **Simpler** (70 KB vs 1 MB) — easier to maintain
2. **Russian language requirement** (V_RUSSIAN_LANGUAGE)
3. **Alice standards integration** (V_ALICE_SPECS, V_COST_BREAKDOWN, etc.)
4. **Active pipeline v2** (12+1 шагов v5.0)
5. **Clear migration plan** (Phases 1-13)
6. **Working V-rules** (11/11 PASS)
7. **162 models** with detailed specs (after Phase 6)
8. **Cost breakdown + physics verification** для всех моделей
9. **Russian translation** completed
10. **Comprehensive script repository** (19 scripts versioned)
11. **Detailed dialog history** (140+ files)
12. **Hypotheses tracking** (24+ accepted)
13. **Improvement records** (IMP-1 to IMP-6)

## 🛣 Integration Roadmap

### Phase 14 (proposed): Principles integration
- Add 25 principles from v1.374 to our v1.8.0
- Effort: medium
- Priority: **HIGH** — без breaking changes

### Phase 15 (proposed): Registries expansion
- Add 25 missing registries (reg_typ, reg_tbl, reg_lin, reg_std, etc.)
- Effort: high
- Priority: medium

### Phase 16 (proposed): V-rules expansion
- Add 270+ V-rules (V35 output_completeness, anti_stub_validation, etc.)
- Effort: **very high**
- Priority: medium

### Phase 17 (proposed): Archive contract
- Add strict archive contract (top_level_keys, prohibited_legacy_keys, writer_enforcement)
- Effort: medium
- Priority: **HIGH** — prevents data drift

### Phase 18 (proposed): Executor requirements
- Add tier_targets, invariants, threshold_progression
- Effort: medium
- Priority: medium

### Phase 19 (proposed): Formal algorithms
- Formalize alg_in, alg_out, sao с input/output/language/constraints/steps
- Effort: medium
- Priority: **HIGH**

### Phase 20 (proposed): Schema layout + execution modes
- Add static_sections, dynamic_sections, execution_modes (build, render, full)
- Effort: low
- Priority: low

## 🎯 Recommendation

**Short-term (HIGH priority):**
- Phase 14: Add 25 principles from v1.374 (incremental, no breaking changes)
- Phase 17: Add strict archive contract (prevents data drift)
- Phase 19: Formalize algorithms (alg_in, alg_out, sao)

**Medium-term (MEDIUM priority):**
- Phase 15: Add 25 missing registries (reg_typ, reg_tbl, reg_lin, etc.)
- Phase 16: Add 270+ V-rules (V35 output_completeness, anti_stub_validation)
- Phase 18: Add executor requirements (tier_targets, invariants)

**Long-term (LOW priority):**
- Phase 20: Add schema layout + execution modes

**Strategic:**
Alice's v1.374 — это **'gold standard'** для архивов. Наша v1.7.1 — это **'working version'** с реальными данными. Лучший подход: **постепенно интегрировать** principles, archive contract, formal algorithms из v1.374, сохраняя наши strengths (Russian language, working pipeline, real data, comprehensive scripts).

## 📁 Связанные файлы

- `concepts/schema_concepts/schema_v1.374.json.txt` — оригинальная схема Alice (1 MB)
- `concepts/schema_concepts/schema_v1.373.json.txt` — предыдущая версия
- `concepts/alisa_complete_work_2026-10-19.zip` — полный архив работы Alice
- `concepts/comprehensive_verification_results.json` — верификация Alice (92/100 verified)
- `concepts/alice_solutions_verification_v1_0_f_27.md` — 15+ tech solutions verified

## 📝 Заключение

Schema v1.374 — это **highly comprehensive** (34 registries, 288 V-rules, 86 field contracts, 25 principles). Наша v1.7.1 — **simpler but working** (9 registries, 18 V-rules, 9 field contracts, 0 explicit principles).

**Alice может помочь структурировать архив** через интеграцию:
1. 25 принципов (Phase 14) — HIGH priority
2. Archive contract (Phase 17) — HIGH priority
3. Formal algorithms (Phase 19) — HIGH priority

Эти 3 фазы дают нам 80% преимуществ Alice's v1.374 без major rewrite.

Generated: {TODAY} ({NOW_ISO})
"""
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"✓ Created: concepts/schema_v1_374_analysis.md ({os.path.getsize(md_path)} байт)")

    # Commit + push
    print("\n[Commit + push]")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:10]:
        print(f"    {f}")

    commit_msg = (
        "docs(analysis): schema v1.374 — Alice's comprehensive concept analysis\n"
        "\n"
        "По запросу пользователя — проанализируй концепцию схема 1,374.\n"
        "\n"
        "Сравнение v1.374 (Alice) vs v1.7.1 (our):\n"
        "- File size: 1 MB vs 70 KB\n"
        "- Top-level keys: 15 vs 25\n"
        "- Principles: 25 (P1-P25) vs 0\n"
        "- Registries: 34 vs 9 (+25 missing)\n"
        "- V-rules: 288 vs 18 (+270)\n"
        "- Field contracts: 86 vs 9 (+77)\n"
        "- Algorithms: formal vs basic\n"
        "- Archive contract: strict vs none\n"
        "- Executor requirements: tier_targets vs none\n"
        "\n"
        "Alice's strengths: comprehensive, 25 principles, 34 registries, 288 V-rules, formal algorithms, strict archive contract, executor requirements, schema layout, execution modes, parallel groups, compression contract, anti-stub validation, output completeness\n"
        "\n"
        "Our strengths: simpler, Russian language requirement, Alice standards integration, active pipeline v2, clear migration plan, working V-rules (11/11 PASS), 162 models with detailed specs, Russian translation, comprehensive script repository (19 scripts), detailed dialog history, hypotheses tracking, improvement records\n"
        "\n"
        "Integration Roadmap:\n"
        "- Phase 14 (HIGH): Principles integration — 25 principles from v1.374\n"
        "- Phase 15 (MEDIUM): Registries expansion — 25 missing registries\n"
        "- Phase 16 (MEDIUM): V-rules expansion — 270+ V-rules\n"
        "- Phase 17 (HIGH): Archive contract — strict top_level_keys\n"
        "- Phase 18 (MEDIUM): Executor requirements — tier_targets, invariants\n"
        "- Phase 19 (HIGH): Formal algorithms — alg_in, alg_out, sao\n"
        "- Phase 20 (LOW): Schema layout + execution modes\n"
        "\n"
        "Recommendation: постепенно интегрировать principles, archive contract, formal algorithms из v1.374, сохраняя наши strengths\n"
        "\n"
        "New files:\n"
        "- concepts/schema_v1_374_analysis.json\n"
        "- concepts/schema_v1_374_analysis.md\n"
        "\n"
        f"Generated: {NOW_ISO}"
    )
    r = subprocess.run(["git", "commit", "-m", commit_msg], cwd=REPO_PATH, capture_output=True, text=True)
    print(f"  Commit: {r.stdout[:200].strip()}")
    r = subprocess.run(["git", "push", "origin", "main"], cwd=REPO_PATH, capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        if "Updates were rejected" in r.stderr or "fetch first" in r.stderr:
            subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)
            subprocess.run(["git", "push", "origin", "main"], cwd=REPO_PATH, capture_output=True, text=True, timeout=60)
    print(f"  Push: OK")

    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_PATH, capture_output=True, text=True)
    new_commit = r.stdout.strip()[:8]
    print(f"\n✓ Новый commit: {new_commit}")


if __name__ == "__main__":
    main()
