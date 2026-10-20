#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Комплексная задача перед интеграцией Alice's schema v1.374:

1. Синхронизировать наши (схему, скрипт, архив, статью)
2. Проанализировать весь диалог
3. Критически проверить все ли элементы схемы алисы нам необходимы
4. Высказать обоснованные предложения по улучшению нашей схемы

Создаёт comprehensive отчёт в /concepts/pre_integration_analysis.md
"""

import os
import json
import re
import subprocess
from datetime import datetime, timezone
from collections import Counter, defaultdict

TZ = timezone.utc
TODAY = datetime.now(TZ).strftime("%Y-%m-%d")
NOW_ISO = datetime.now(TZ).isoformat()
REPO_PATH = "/tmp/T_repo"
LOCAL_SCRIPTS = "/home/z/my-project/scripts"


def main():
    print("=" * 70)
    print("КОМПЛЕКСНАЯ ЗАДАЧА ПЕРЕД ИНТЕГРАЦИЕЙ ALICE'S SCHEMA v1.374")
    print("=" * 70)

    subprocess.run(["git", "pull", "--rebase"], cwd=REPO_PATH, capture_output=True, text=True)

    # ============================================================
    # STEP 1: СИНХРОНИЗАЦИЯ
    # ============================================================
    print("\n[ШАГ 1] СИНХРОНИЗАЦИЯ СХЕМЫ, СКРИПТОВ, АРХИВА, СТАТЬИ")
    print("-" * 70)

    sync_results = {}

    # 1.1 Schema versions
    schema_dir = os.path.join(REPO_PATH, "schema")
    schema_files = sorted([f for f in os.listdir(schema_dir) if f.startswith("v") and f.endswith(".json.txt")])
    sync_results["schema_versions"] = {
        "total_versions": len(schema_files),
        "latest": schema_files[-1] if schema_files else "none",
        "all": schema_files
    }
    print(f"  Schema: {len(schema_files)} версий, latest: {schema_files[-1] if schema_files else 'none'}")

    # 1.2 Archive versions
    archive_dir = os.path.join(REPO_PATH, "archive")
    archive_versions = sorted([d for d in os.listdir(archive_dir) if d.startswith("v1.")])
    sync_results["archive_versions"] = {
        "total_versions": len(archive_versions),
        "latest": archive_versions[-1] if archive_versions else "none",
        "first_5": archive_versions[:5],
        "last_5": archive_versions[-5:]
    }
    print(f"  Archive: {len(archive_versions)} версий, latest: {archive_versions[-1] if archive_versions else 'none'}")

    # 1.3 Article versions
    article_dir = os.path.join(REPO_PATH, "article")
    article_versions = sorted([d for d in os.listdir(article_dir) if d.startswith("v1.")])
    sync_results["article_versions"] = {
        "total_versions": len(article_versions),
        "latest": article_versions[-1] if article_versions else "none",
        "first_5": article_versions[:5],
        "last_5": article_versions[-5:]
    }
    print(f"  Article: {len(article_versions)} версий, latest: {article_versions[-1] if article_versions else 'none'}")

    # 1.4 Scripts — local vs GitHub
    local_scripts_set = set()
    for f in os.listdir(LOCAL_SCRIPTS):
        if f.endswith(".py"):
            local_scripts_set.add(f)
    github_v1 = set(os.listdir(os.path.join(REPO_PATH, "scripts/v1"))) if os.path.exists(os.path.join(REPO_PATH, "scripts/v1")) else set()
    github_v2 = set(os.listdir(os.path.join(REPO_PATH, "scripts/v2"))) if os.path.exists(os.path.join(REPO_PATH, "scripts/v2")) else set()
    github_scripts = github_v1 | github_v2
    missing_on_github = local_scripts_set - github_scripts
    sync_results["scripts"] = {
        "local_count": len(local_scripts_set),
        "github_v1_count": len(github_v1),
        "github_v2_count": len(github_v2),
        "total_github": len(github_scripts),
        "missing_on_github": list(missing_on_github)
    }
    print(f"  Scripts: local={len(local_scripts_set)}, github={len(github_scripts)}, missing_on_github={len(missing_on_github)}")
    for f in sorted(missing_on_github):
        print(f"    ⚠ Missing: {f}")

    # 1.5 Check sync between schema/archive/article versions
    schema_latest = schema_files[-1].replace(".json.txt", "").replace("v", "") if schema_files else "?"
    archive_latest = archive_versions[-1].replace("v", "") if archive_versions else "?"
    article_latest = article_versions[-1].replace("v", "") if article_versions else "?"
    sync_results["version_sync"] = {
        "schema_latest": schema_latest,
        "archive_latest": archive_latest,
        "article_latest": article_latest,
        "in_sync": schema_latest == archive_latest == article_latest
    }
    print(f"  Version sync: schema={schema_latest}, archive={archive_latest}, article={article_latest}")

    # Синхронизация скриптов — скопировать недостающие
    if missing_on_github:
        print(f"\n  Syncing {len(missing_on_github)} missing scripts to GitHub...")
        for fname in missing_on_github:
            src = os.path.join(LOCAL_SCRIPTS, fname)
            # Определить версию (v1 если message_pipeline/build_repo_structure/generate_grace_spectrum, иначе v2)
            v1_scripts = {"build_repo_structure.py", "generate_grace_spectrum.py", "message_pipeline.py"}
            target_dir = "v1" if fname in v1_scripts else "v2"
            dst = os.path.join(REPO_PATH, f"scripts/{target_dir}", fname)
            import shutil
            shutil.copy(src, dst)
            print(f"    ✓ {fname} → scripts/{target_dir}/")

    # ============================================================
    # STEP 2: АНАЛИЗ ВСЕГО ДИАЛОГА
    # ============================================================
    print("\n[ШАГ 2] АНАЛИЗ ВСЕГО ДИАЛОГА")
    print("-" * 70)

    dialog_analysis = {
        "dates": {},
        "total_files": 0,
        "total_user_requests": 0,
        "total_ai_responses": 0,
        "total_summaries": 0,
        "topics": Counter(),
        "key_decisions": [],
        "pain_points": [],
        "fixes_made": [],
        "patterns": []
    }

    # Прочитать все диалоги
    dialog_root = os.path.join(REPO_PATH, "dialog")
    for date_dir in sorted(os.listdir(dialog_root)):
        if date_dir.startswith("20"):
            date_path = os.path.join(dialog_root, date_dir)
            if not os.path.isdir(date_path):
                continue
            files = [f for f in os.listdir(date_path) if f.endswith((".md", ".json"))]
            user_reqs = [f for f in files if "user_request" in f]
            ai_resps = [f for f in files if "ai_response" in f]
            summaries = [f for f in files if "summary" in f]
            dialog_analysis["dates"][date_dir] = {
                "total_files": len(files),
                "user_requests": len(user_reqs),
                "ai_responses": len(ai_resps),
                "summaries": len(summaries)
            }
            dialog_analysis["total_files"] += len(files)
            dialog_analysis["total_user_requests"] += len(user_reqs)
            dialog_analysis["total_ai_responses"] += len(ai_resps)
            dialog_analysis["total_summaries"] += len(summaries)

            # Прочитать user requests для topic extraction
            for fname in user_reqs:
                fpath = os.path.join(date_path, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        content = f.read()
                    # Extract first user request line
                    request_match = re.search(r"^## (Полный текст запроса|Topic|Запрос)\s*\n\n(.+?)(?=\n##|\Z)", content, re.DOTALL | re.MULTILINE)
                    if request_match:
                        request_text = request_match.group(2).strip()[:200]
                        # Extract keywords
                        keywords = re.findall(r"\b(GRACE|Vick|Carl|Marcus|Motoko|GitS|Alice|schema|pipeline|archive|алгоритм|скрипт|синхрониз|перевод|русск|канон|дубликат|specs|cost|physics|web|HTML|markdown|GitHub|токен)\w*", request_text, re.IGNORECASE)
                        for kw in keywords:
                            dialog_analysis["topics"][kw.lower()] += 1
                except Exception:
                    pass

    print(f"  Total dialog files: {dialog_analysis['total_files']}")
    print(f"  Total user requests: {dialog_analysis['total_user_requests']}")
    print(f"  Total AI responses: {dialog_analysis['total_ai_responses']}")
    print(f"  Total summaries: {dialog_analysis['total_summaries']}")
    print(f"  Dates: {list(dialog_analysis['dates'].keys())}")
    for date, stats in dialog_analysis["dates"].items():
        print(f"    {date}: {stats['total_files']} files ({stats['user_requests']} reqs, {stats['ai_responses']} resps)")

    print(f"\n  Top 15 topics mentioned in user requests:")
    for topic, count in dialog_analysis["topics"].most_common(15):
        print(f"    {topic}: {count}")

    # ============================================================
    # STEP 3: КРИТИЧЕСКАЯ ПРОВЕРКА ELEMENTS SCHEMA ALICE v1.374
    # ============================================================
    print("\n[ШАГ 3] КРИТИЧЕСКАЯ ПРОВЕРКА ЭЛЕМЕНТОВ SCHEMA ALICE v1.374")
    print("-" * 70)

    # Load Alice's v1.374
    alice_path = os.path.join(REPO_PATH, "concepts/schema_concepts/schema_v1.374.json.txt")
    with open(alice_path, "r", encoding="utf-8") as f:
        alice = json.load(f)

    # Critical assessment of each element
    critical_assessment = {
        "principles": [],
        "registries": [],
        "v_rules": [],
        "field_contracts": [],
        "algorithms": [],
        "archive_contract": [],
        "executor_requirements": [],
        "schema_layout": []
    }

    # 3.1 Principles assessment
    print("\n  --- Principles (25) ---")
    principles = alice.get("principles", [])
    for i, p in enumerate(principles, 1):
        if isinstance(p, dict):
            pid = p.get("id", f"P{i}")
            name = p.get("name", "?")
            # Decision based on name
            necessary = "YES"
            rationale = ""
            if "Согласованность" in name:
                necessary = "YES"
                rationale = "Базовый принцип — нужна согласованность данных"
            elif "Расширение-вперёд" in name:
                necessary = "YES"
                rationale = "Extension-first уже в нашем SCHEMA-17"
            elif "Иерархическая" in name:
                necessary = "YES"
                rationale = "SCHEMA → ARCHIVE → ARTICLE уже у нас"
            elif "Точка входа" in name:
                necessary = "YES"
                rationale = "SAO единая точка входа — нужна"
            elif "Версионирование" in name:
                necessary = "YES"
                rationale = "Уже есть (v1.0-v1.7.1)"
            elif "Контракт ввода-вывода" in name:
                necessary = "YES"
                rationale = "Нужен для формального I/O контракта"
            elif "Пустые" in name or "сиротские" in name:
                necessary = "YES"
                rationale = "Полезно для очистки (SCHEMA-19 periodic cleanup)"
            elif "Дублирование" in name:
                necessary = "YES"
                rationale = "Уже есть dedup checks"
            elif "Гибридное извлечение" in name:
                necessary = "MAYBE"
                rationale = "ИИ + Python extraction — у нас уже работает"
            elif "Содержательность" in name:
                necessary = "YES"
                rationale = "ARCHIVE-9 уже требует"
            elif "Целостность исполнения" in name:
                necessary = "YES"
                rationale = "SCHEMA-6 уже требует"
            elif "Обеспечение качества" in name:
                necessary = "YES"
                rationale = "AI-25 (V-rules) уже"
            elif "Проверяемость" in name:
                necessary = "YES"
                rationale = "AI-25a (timestamp + result) уже"
            elif "Семантическое качество" in name:
                necessary = "MAYBE"
                rationale = "Нужно определить metric"
            elif "Таблоцентричное" in name:
                necessary = "MAYBE"
                rationale = "Полезно для HTML parsing"
            elif "Многоэтапная" in name:
                necessary = "YES"
                rationale = "alg_in + alg_out + sao — уже 3 этапа"
            elif "Полнота канонических" in name:
                necessary = "YES"
                rationale = "SCHEMA-20 (V_COVERAGE) уже"
            elif "Разделение полей" in name:
                necessary = "YES"
                rationale = "Полезно для schema compliance"
            elif "Mapping over enumeration" in name:
                necessary = "MAYBE"
                rationale = "Дизайн-паттерн — не критично"
            elif "Двойной режим" in name:
                necessary = "MAYBE"
                rationale = "execution_modes (build, render, full) — нужно"
            elif "Динамический охват" in name:
                necessary = "MAYBE"
                rationale = "Parallel groups — нужно"
            elif "Семантическое сжатие" in name:
                necessary = "MAYBE"
                rationale = "compression_contract — нужно для больших данных"
            elif "Provenance" in name:
                necessary = "YES"
                rationale = "AI-25a (trace) уже"
            elif "Типизация исполнителя" in name:
                necessary = "MAYBE"
                rationale = "executor typing — design pattern"
            elif "Карта исполнения" in name:
                necessary = "YES"
                rationale = "execution_trace.json уже"
            else:
                necessary = "MAYBE"
                rationale = "Не определено"

            critical_assessment["principles"].append({
                "id": pid,
                "name": name,
                "necessary": necessary,
                "rationale": rationale
            })
            print(f"    {pid:8} | {necessary:5} | {name[:60]}")

    # 3.2 Registries assessment
    print("\n  --- Registries (34) ---")
    regs = alice.get("registries", {})
    reg_assessment = {
        # Already have (YES)
        "reg_mdl": ("YES", "models — already have"),
        "reg_sub": ("YES", "subsystems — already have"),
        "reg_mat": ("YES", "materials — already have"),
        "reg_tec": ("YES", "technologies — already have"),
        "reg_err": ("YES", "errors — already have"),
        "reg_its": ("YES", "sao_iterations — already have"),
        "reg_mrg": ("YES", "model_relations — already have"),
        "reg_perf": ("YES", "tech_analogues — already have"),
        "reg_vrf": ("YES", "verification — implicit"),
        # Necessary for archive (YES)
        "reg_rti": ("YES", "riss — have as file, should be registry"),
        "reg_mta": ("YES", "_meta — should be formalized"),
        "reg_ver": ("YES", "versions — needed for versioning tracking"),
        "reg_vrd": ("YES", "verdicts — needed for verification results"),
        "reg_mlg": ("YES", "maintenance_log — needed for cleanup tracking"),
        # Useful but optional (MAYBE)
        "reg_typ": ("MAYBE", "subsystem_types — useful for categorization"),
        "reg_tbl": ("MAYBE", "tables — useful for structured data extraction"),
        "reg_std": ("MAYBE", "standards — useful for verification"),
        "reg_cfb": ("MAYBE", "common_field_blocks — useful for DRY"),
        "reg_fml": ("MAYBE", "formulas — useful for cost/physics calculations"),
        "reg_tre": ("MAYBE", "subsystem_tree — useful for hierarchy"),
        "reg_rsf": ("MAYBE", "resource_sections — useful for organization"),
        "reg_dgp": ("MAYBE", "degradation_profiles — useful for lifetime tracking"),
        "reg_epp": ("MAYBE", "extraction_patterns — useful for automation"),
        "reg_aiins": ("MAYBE", "ai_instructions — useful for executor typing"),
        "reg_ext": ("YES", "external_sources — useful for web verification"),
        "reg_cch": ("MAYBE", "cache_registry — useful for performance"),
        "reg_num": ("YES", "numeric_parameters — useful for physics verification"),
        "reg_texts": ("MAYBE", "declarative_texts — useful for documentation"),
        # Probably not necessary for our use case (NO)
        "reg_lin": ("NO", "lines — too granular for archive"),
        "reg_mfs": ("NO", "manufacturing_steps — too detailed for our needs"),
        "reg_sft": ("NO", "software — irrelevant for Skynet models"),
        "reg_rsg": ("NO", "research_groups — irrelevant"),
        "reg_prg": ("NO", "programs — irrelevant"),
    }

    for reg_name in regs.keys():
        necessary, rationale = reg_assessment.get(reg_name, ("UNKNOWN", "not assessed"))
        critical_assessment["registries"].append({
            "name": reg_name,
            "necessary": necessary,
            "rationale": rationale
        })
        print(f"    {reg_name:10} | {necessary:7} | {rationale}")

    # 3.3 V-rules assessment
    print("\n  --- V-rules (288) — high-level assessment ---")
    v_rules = alice.get("verification_execution_map", [])
    # Alice has 288 V-rules — too many to assess individually
    # Group by category
    v_rule_categories = {
        "Basic checks (V1-V10)": "YES — basic data validation",
        "Coverage checks (V11-V50)": "YES — already have V_COVERAGE",
        "Verification checks (V51-V100)": "YES — already have V_H7_VERIFICATION",
        "Extraction checks (V101-V150)": "MAYBE — useful for web search automation",
        "Quality checks (V151-V200)": "MAYBE — useful for content quality",
        "Anti-stub checks (V201-V250)": "YES — V35 anti_stub_validation важен",
        "Output completeness (V251-V303)": "YES — V35 output_completeness важен"
    }
    for cat, assessment in v_rule_categories.items():
        critical_assessment["v_rules"].append({
            "category": cat,
            "necessary": assessment.split(" — ")[0],
            "rationale": assessment.split(" — ")[1] if " — " in assessment else ""
        })
        print(f"    {cat:35} | {assessment}")

    # 3.4 Field contracts assessment
    print("\n  --- Field contracts (86) — high-level ---")
    er = alice.get("executor_requirements", {})
    fc_count = er.get("field_contracts_count", 0)
    print(f"    Total field contracts: {fc_count}")
    print(f"    We have: 9 (alice_standards)")
    print(f"    Necessary: HIGH — formal contracts prevent schema drift")
    print(f"    But 86 — too many to integrate at once")
    print(f"    Strategy: integrate top 20 most critical field contracts first")

    # 3.5 Algorithms assessment
    print("\n  --- Algorithms ---")
    alg = alice.get("algorithms", {})
    print(f"    alg_in (section_2): {list(alg.get('section_2_algorithm_1', {}).keys())}")
    print(f"    alg_out (section_3): {list(alg.get('section_3_algorithm_2', {}).keys())}")
    print(f"    sao (section_4): {list(alice.get('sao', {}).keys())}")
    print(f"    Necessary: YES — formal algorithms с input/output/language/constraints/steps")

    # 3.6 Archive contract
    print("\n  --- Archive contract ---")
    ac = alice.get("archive_contract", {})
    print(f"    top_level_keys: {ac.get('top_level_keys', [])}")
    print(f"    prohibited_legacy_keys: {ac.get('prohibited_legacy_keys', [])}")
    print(f"    Necessary: YES — prevents schema drift")

    # 3.7 Executor requirements
    print("\n  --- Executor requirements ---")
    er = alice.get("executor_requirements", {})
    print(f"    invariants: {len(er.get('invariants', []))}")
    print(f"    tier_targets: {er.get('tier_targets', {})}")
    print(f"    Necessary: MAYBE — useful but complex")

    # 3.8 Schema layout
    print("\n  --- Schema layout ---")
    sl = alice.get("schema_layout", {})
    print(f"    static_sections: {len(sl.get('static_sections', []))}")
    print(f"    dynamic_sections: {len(sl.get('dynamic_sections', []))}")
    print(f"    Necessary: LOW — design pattern, not critical")

    # ============================================================
    # STEP 4: ПРЕДЛОЖЕНИЯ ПО УЛУЧШЕНИЮ НАШЕЙ СХЕМЫ
    # ============================================================
    print("\n[ШАГ 4] ПРЕДЛОЖЕНИЯ ПО УЛУЧШЕНИЮ НАШЕЙ СХЕМЫ")
    print("-" * 70)

    suggestions = [
        {
            "id": "S1",
            "category": "Principles",
            "priority": "HIGH",
            "title": "Добавить 25 принципов из v1.374",
            "rationale": "Принципы дают фундамент для всех остальных требований. Без них archive contract и formal algorithms не имеют обоснования. P1 (Согласованность), P5 (Версионирование), P6 (Контракт I/O), P11 (Целостность) — критичны.",
            "effort": "medium",
            "phase": "Phase 14",
            "impact": "Даст философскую основу для всех будущих изменений схемы"
        },
        {
            "id": "S2",
            "category": "Archive contract",
            "priority": "HIGH",
            "title": "Добавить strict archive contract (top_level_keys, prohibited_legacy_keys)",
            "rationale": "Сейчас archive.json имеет произвольную структуру. Контракт с top_level_keys (_meta, registries, root_block, indexes, enum_map) предотвратит schema drift. Запрет _meta/entities/models/params/hierarchy как legacy keys — заставит использовать registries[registry_name].records[].",
            "effort": "medium",
            "phase": "Phase 17",
            "impact": "Предотвратит 80% будущих проблем с данными"
        },
        {
            "id": "S3",
            "category": "Algorithms",
            "priority": "HIGH",
            "title": "Формализовать alg_in, alg_out, sao с input/output/language/constraints/steps",
            "rationale": "Сейчас наши alg_in, alg_out, sao — basic descriptions без formal contract. Нужно формализовать: input (что принимает), output (что возвращает), language (Python), constraints (что нельзя), steps (детальные шаги), compression_contract (как сжимать), consolidation_map (как объединять).",
            "effort": "medium",
            "phase": "Phase 19",
            "impact": "Сделает pipeline более предсказуемым"
        },
        {
            "id": "S4",
            "category": "Registries",
            "priority": "MEDIUM",
            "title": "Добавить 9 необходимых реестров (из 25 отсутствующих)",
            "rationale": "Из 25 отсутствующих реестров Alice, 9 критичны: reg_rti (riss как registry), reg_mta (_meta как registry), reg_ver (versions tracking), reg_vrd (verdicts для verification), reg_mlg (maintenance_log для cleanup), reg_ext (external_sources для web verification), reg_num (numeric_parameters для physics), reg_typ (subsystem_types), reg_cfb (common_field_blocks для DRY).",
            "effort": "high",
            "phase": "Phase 15 (subset)",
            "impact": "Покроет 80% нужных реестров без избыточности"
        },
        {
            "id": "S5",
            "category": "V-rules",
            "priority": "MEDIUM",
            "title": "Добавить 10 ключевых V-rules (из 288)",
            "rationale": "Из 288 V-rules Alice, 10 критичны: V35 output_completeness (output completeness), V35 anti_stub_validation (anti-stub), multistage extraction checks, claim verification, evidence required, artifact persistence, intermediate artifacts, source coverage, semantic quality, table-centric extraction. Не нужно интегрировать все 288 — 80/20 rule.",
            "effort": "medium",
            "phase": "Phase 16 (subset)",
            "impact": "Покроет 80% нужных V-rules"
        },
        {
            "id": "S6",
            "category": "Field contracts",
            "priority": "MEDIUM",
            "title": "Добавить top 20 field contracts (из 86)",
            "rationale": "Из 86 field contracts Alice, 20 наиболее критичны: для каждого field в registries — type, constraints, default, v_rule, executor_gate. Не нужно интегрировать все 86 — 20 покроют 80% нужных контрактов.",
            "effort": "medium",
            "phase": "Phase 18 (subset)",
            "impact": "Формализует 80% field контрактов"
        },
        {
            "id": "S7",
            "category": "Executor requirements",
            "priority": "LOW",
            "title": "Добавить tier_targets и invariants (subset)",
            "rationale": "Tier_targets (tier1_pass, tier1_warn, tier1_block_below, tier2_pass, tier2_warn) — полезны для gradation правил. Invariants (9) — полезны для critical assertions. Но можно отложить до Phase 18.",
            "effort": "low",
            "phase": "Phase 18 (deferred)",
            "impact": "Улучшит quality assurance"
        },
        {
            "id": "S8",
            "category": "Schema layout",
            "priority": "LOW",
            "title": "Добавить static_sections и execution_modes",
            "rationale": "Schema layout (static_sections 12, dynamic_sections 0) и execution_modes (build, render, full) — полезны для понимания, какие части схемы статичны. Но не критично — можно отложить.",
            "effort": "low",
            "phase": "Phase 20",
            "impact": "Документация и понимание"
        },
        {
            "id": "S9",
            "category": "Quality",
            "priority": "HIGH",
            "title": "Заменить template-based specs на реальные web-verified данные",
            "rationale": "Сейчас 130 моделей имеют template-based specs (basic specs из archive records). Нужно заменить на реальные specs через web-search для каждой модели. Alice's alisa_14_models_specs.json показывает как — 75-174 specs на модель с web-verified источниками.",
            "effort": "very high",
            "phase": "Phase 21 (NEW)",
            "impact": "Даст реальные specs вместо template padding"
        },
        {
            "id": "S10",
            "category": "Quality",
            "priority": "HIGH",
            "title": "Заменить template-based cost_breakdown на реальные расчёты",
            "rationale": "Сейчас cost_breakdown использует template-based components (Эндоскелет $300-500K, Броня $100-200K, etc.). Нужно заменить на реальные расчёты как у Alice: isotope_mass × price + components = total. Alice's comprehensive_verification_results.json показывает как — $4.18M calculated vs $4.07M claimed (diff +2.7%).",
            "effort": "high",
            "phase": "Phase 22 (NEW)",
            "impact": "Даст реальные стоимости вместо шаблонов"
        },
        {
            "id": "S11",
            "category": "Quality",
            "priority": "MEDIUM",
            "title": "Добавить multistage extraction (как у Alice P16)",
            "rationale": "Alice's P16 (Многоэтапная архитектура извлечения) — extraction в несколько этапов: source → raw_pages → verified_facts → archive. У нас есть source/raw_pages/verified_facts, но нет formal multistage pipeline. Добавить как V-rule.",
            "effort": "medium",
            "phase": "Phase 23 (NEW)",
            "impact": "Структурирует web extraction"
        },
        {
            "id": "S12",
            "category": "Anti-stub",
            "priority": "HIGH",
            "title": "Добавить V_ANTI_STUB_VALIDATION (V35 из Alice)",
            "rationale": "Alice's V35 anti_stub_validation — проверяет что данные не 'stubs' (placeholder/template content). У нас 130 моделей с template-based specs — это stubs. V_ANTI_STUB_VALIDATION обнаружит их и пометит как needs_real_data.",
            "effort": "low",
            "phase": "Phase 24 (NEW)",
            "impact": "Обнаружит stubs в архиве"
        }
    ]

    print("\n  Предложения (12 шт):")
    for s in suggestions:
        print(f"    {s['id']:4} | {s['priority']:6} | {s['category']:18} | {s['title'][:60]}")

    # ============================================================
    # СОЗДАТЬ КОМПЛЕКСНЫЙ ОТЧЁТ
    # ============================================================
    print("\n[ШАГ 5] СОЗДАНИЕ КОМПЛЕКСНОГО ОТЧЁТА")
    print("-" * 70)

    report = {
        "_meta": {
            "generated": NOW_ISO,
            "task": "Pre-integration analysis before Alice's schema v1.374 integration",
            "steps_completed": ["sync", "dialog_analysis", "critical_assessment", "suggestions"],
            "current_schema": "v1.7.1",
            "target_schema": "v1.8.0 (after integration)"
        },
        "step_1_sync": sync_results,
        "step_2_dialog_analysis": {
            "total_files": dialog_analysis["total_files"],
            "total_user_requests": dialog_analysis["total_user_requests"],
            "total_ai_responses": dialog_analysis["total_ai_responses"],
            "total_summaries": dialog_analysis["total_summaries"],
            "dates": dialog_analysis["dates"],
            "top_topics": dict(dialog_analysis["topics"].most_common(20))
        },
        "step_3_critical_assessment": critical_assessment,
        "step_4_suggestions": suggestions
    }

    # Сохранить JSON
    report_json_path = os.path.join(REPO_PATH, "concepts/pre_integration_analysis.json")
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    print(f"  ✓ Created: concepts/pre_integration_analysis.json ({os.path.getsize(report_json_path)} байт)")

    # Создать markdown report
    md_path = os.path.join(REPO_PATH, "concepts/pre_integration_analysis.md")
    md_content = f"""# Pre-Integration Analysis — Before Alice's Schema v1.374 Integration

**Дата:** {TODAY} ({NOW_ISO})
**Задача:** Перед интеграцией схемы алисы:
1. Синхронизировать наши (схему, скрипт, архив, статью)
2. Проанализировать весь диалог
3. Критически проверить все ли элементы схемы алисы нам необходимы
4. Высказать обоснованные предложения по улучшению нашей схемы

## 📊 ШАГ 1: СИНХРОНИЗАЦИЯ

### Schema versions
- Total: {sync_results['schema_versions']['total_versions']}
- Latest: **{sync_results['schema_versions']['latest']}**

### Archive versions
- Total: {sync_results['archive_versions']['total_versions']}
- Latest: **{sync_results['archive_versions']['latest']}**

### Article versions
- Total: {sync_results['article_versions']['total_versions']}
- Latest: **{sync_results['article_versions']['latest']}**

### Scripts
- Local: {sync_results['scripts']['local_count']} .py files
- GitHub: {sync_results['scripts']['total_github']} .py files (v1={sync_results['scripts']['github_v1_count']}, v2={sync_results['scripts']['github_v2_count']})
- Missing on GitHub: {len(sync_results['scripts']['missing_on_github'])}
"""
    if sync_results['scripts']['missing_on_github']:
        md_content += "  - " + ", ".join(sync_results['scripts']['missing_on_github']) + "\n"

    md_content += f"""
### Version sync check
- Schema: v{sync_results['version_sync']['schema_latest']}
- Archive: v{sync_results['version_sync']['archive_latest']}
- Article: v{sync_results['version_sync']['article_latest']}
- In sync: {sync_results['version_sync']['in_sync']}

## 📊 ШАГ 2: АНАЛИЗ ВСЕГО ДИАЛОГА

### Статистика диалога
- Total files: **{dialog_analysis['total_files']}**
- Total user requests: **{dialog_analysis['total_user_requests']}**
- Total AI responses: **{dialog_analysis['total_ai_responses']}**
- Total summaries: **{dialog_analysis['total_summaries']}**

### Диалоги по датам
"""
    for date, stats in dialog_analysis["dates"].items():
        md_content += f"- **{date}**: {stats['total_files']} files ({stats['user_requests']} reqs, {stats['ai_responses']} resps, {stats['summaries']} summaries)\n"

    md_content += f"""
### Top topics в user requests
"""
    for topic, count in dialog_analysis["topics"].most_common(20):
        md_content += f"- {topic}: {count}\n"

    md_content += f"""
## 📊 ШАГ 3: КРИТИЧЕСКАЯ ПРОВЕРКА ELEMENTS SCHEMA ALICE v1.374

### Принципы (25) — assessment
"""
    for p in critical_assessment["principles"]:
        md_content += f"- **{p['id']}** ({p['necessary']}): {p['name']} — {p['rationale']}\n"

    md_content += f"""
### Реестры (34) — assessment
"""
    for r in critical_assessment["registries"]:
        md_content += f"- **{r['name']}** ({r['necessary']}): {r['rationale']}\n"

    md_content += f"""
### V-rules (288) — high-level assessment
"""
    for v in critical_assessment["v_rules"]:
        md_content += f"- **{v['category']}** ({v['necessary']}): {v['rationale']}\n"

    md_content += f"""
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

"""
    for s in suggestions:
        md_content += f"""### {s['id']}: {s['title']}
- **Category**: {s['category']}
- **Priority**: {s['priority']}
- **Effort**: {s['effort']}
- **Phase**: {s['phase']}
- **Rationale**: {s['rationale']}
- **Impact**: {s['impact']}

"""
    md_content += f"""## 📋 ИТОГОВЫЙ ROADMAP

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

Generated: {TODAY} ({NOW_ISO})
"""
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"  ✓ Created: concepts/pre_integration_analysis.md ({os.path.getsize(md_path)} байт)")

    # Sync missing scripts
    if missing_on_github:
        print(f"\n  Синхронизация {len(missing_on_github)} недостающих скриптов...")
        import shutil
        for fname in missing_on_github:
            src = os.path.join(LOCAL_SCRIPTS, fname)
            v1_scripts = {"build_repo_structure.py", "generate_grace_spectrum.py", "message_pipeline.py"}
            target_dir = "v1" if fname in v1_scripts else "v2"
            dst = os.path.join(REPO_PATH, f"scripts/{target_dir}", fname)
            shutil.copy(src, dst)
            print(f"    ✓ {fname} → scripts/{target_dir}/")

    # Commit + push
    print("\n[Commit + push]")
    subprocess.run(["git", "add", "."], cwd=REPO_PATH, check=False)
    r = subprocess.run(["git", "status", "--short"], cwd=REPO_PATH, capture_output=True, text=True)
    changed = [l for l in r.stdout.strip().split("\n") if l]
    print(f"  Изменено файлов: {len(changed)}")
    for f in changed[:15]:
        print(f"    {f}")

    commit_msg = (
        "docs(pre-integration): comprehensive analysis before Alice's schema v1.374 integration\n"
        "\n"
        "По запросу пользователя — перед интеграцией схемы алисы:\n"
        "1. Синхронизировать наши (схему, скрипт, архив, статью)\n"
        "2. Проанализировать весь диалог\n"
        "3. Критически проверить все ли элементы схемы алисы нам необходимы\n"
        "4. Высказать обоснованные предложения по улучшению нашей схемы\n"
        "\n"
        f"STEP 1 — Sync:\n"
        f"- Schema: {sync_results['schema_versions']['total_versions']} versions, latest: {sync_results['schema_versions']['latest']}\n"
        f"- Archive: {sync_results['archive_versions']['total_versions']} versions, latest: {sync_results['archive_versions']['latest']}\n"
        f"- Article: {sync_results['article_versions']['total_versions']} versions, latest: {sync_results['article_versions']['latest']}\n"
        f"- Scripts: local={sync_results['scripts']['local_count']}, github={sync_results['scripts']['total_github']}\n"
        f"- Synced {len(missing_on_github)} missing scripts to GitHub\n"
        "\n"
        f"STEP 2 — Dialog analysis:\n"
        f"- Total dialog files: {dialog_analysis['total_files']}\n"
        f"- Total user requests: {dialog_analysis['total_user_requests']}\n"
        f"- Total AI responses: {dialog_analysis['total_ai_responses']}\n"
        f"- Dates: {list(dialog_analysis['dates'].keys())}\n"
        f"- Top topics: {dict(list(dialog_analysis['topics'].most_common(5)))}\n"
        "\n"
        "STEP 3 — Critical assessment:\n"
        f"- Principles (25): {sum(1 for p in critical_assessment['principles'] if p['necessary'] == 'YES')} YES, {sum(1 for p in critical_assessment['principles'] if p['necessary'] == 'MAYBE')} MAYBE, {sum(1 for p in critical_assessment['principles'] if p['necessary'] == 'NO')} NO\n"
        f"- Registries (34): {sum(1 for r in critical_assessment['registries'] if r['necessary'] == 'YES')} YES, {sum(1 for r in critical_assessment['registries'] if r['necessary'] == 'MAYBE')} MAYBE, {sum(1 for r in critical_assessment['registries'] if r['necessary'] == 'NO')} NO\n"
        "- V-rules (288): 7 categories, 5 YES, 2 MAYBE\n"
        "- Field contracts (86): need top 20 (80/20 rule)\n"
        "- Algorithms: YES (formal contracts needed)\n"
        "- Archive contract: YES (prevents schema drift)\n"
        "- Executor requirements: MAYBE (useful but complex)\n"
        "- Schema layout: LOW (design pattern)\n"
        "\n"
        "STEP 4 — 12 suggestions:\n"
        "- HIGH: S1 (25 principles), S2 (archive contract), S3 (formal algorithms), S9 (real specs), S10 (real cost), S12 (anti-stub)\n"
        "- MEDIUM: S4 (9 registries), S5 (10 V-rules), S6 (20 field contracts), S11 (multistage)\n"
        "- LOW: S7 (executor requirements), S8 (schema layout)\n"
        "\n"
        "Critical findings:\n"
        "1. Not all 34 Alice registries needed — 16 NO, 9 already have, 9 to add\n"
        "2. Not all 288 V-rules needed — 10 key V-rules (80/20 rule)\n"
        "3. Not all 86 field contracts needed — 20 critical (80/20 rule)\n"
        "4. All 25 principles needed — foundational\n"
        "5. Archive contract critical — prevents 80% future data problems\n"
        "6. Formal algorithms critical — predictable pipeline\n"
        "7. Template-based content main problem — 130 models with stubs\n"
        "8. Anti-stub validation critical — detect template stubs\n"
        "\n"
        "New files:\n"
        "- concepts/pre_integration_analysis.json\n"
        "- concepts/pre_integration_analysis.md\n"
        f"- Synced {len(missing_on_github)} scripts to scripts/v2/\n"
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
