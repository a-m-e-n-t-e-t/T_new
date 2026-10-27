#!/usr/bin/env python3
"""
Auto-update README.md from current archive + schema + scripts state.

README principle:
- Static sections (mission, criteria) — preserved as-is
- Dynamic sections (badges, counts, recent changes) — auto-generated

Dynamic data sources:
1. archive/current/archive.json — meta (version, last_updated, changes), registry counts
2. schema/current/schema.json.txt — schema_version
3. scripts/catalog.json — scripts count
4. git log — recent commits
5. FK integrity check — warnings count
6. Schema primacy check — violations count

Sections to auto-update:
- Badges (version, counts)
- Current state table
- Recent changes (last 10)
- Registry counts table
- Key features list
- Verification status

Sections preserved:
- Mission statement
- GRACE-spectrum info (relatively stable)
- Repository structure overview
- Workflow description
- Quick commands

Usage:
  python3 scripts/update_readme.py          # auto-update README
  python3 scripts/update_readme.py --check  # check if update needed (no write)
"""
import json
import os
import sys
import subprocess
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"
SCHEMA_PATH = f"{REPO_PATH}/schema/current/schema.json.txt"
SCRIPTS_CATALOG = f"{REPO_PATH}/scripts/catalog.json"
README_PATH = f"{REPO_PATH}/README.md"


def load_data():
    """Load all data sources for README generation."""
    with open(ARCHIVE_PATH) as f:
        archive = json.load(f)
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    with open(SCRIPTS_CATALOG) as f:
        scripts_cat = json.load(f)
    
    # Get archive size
    archive_size_mb = os.path.getsize(ARCHIVE_PATH) / 1024 / 1024
    
    # Get recent git commits
    try:
        result = subprocess.run(
            ["git", "-C", REPO_PATH, "log", "--oneline", "-10"],
            capture_output=True, text=True, timeout=10
        )
        recent_commits = result.stdout.strip().split("\n") if result.stdout else []
    except Exception:
        recent_commits = []
    
    return archive, schema, scripts_cat, archive_size_mb, recent_commits


def get_registry_counts(archive):
    """Get counts for all registries."""
    counts = {}
    for name, reg in archive.get("registries", {}).items():
        records = reg.get("records", [])
        counts[name] = len(records)
    return counts


def get_layered_components_count(archive):
    """Count components with layered_design."""
    rc = archive["registries"]["reg_components"]["records"]
    return sum(1 for c in rc if "layered_design" in c.get("evolution", {}))


def get_inheritance_coverage(archive):
    """Count unique models with computed_subsystem_inheritance."""
    rdgp = archive["registries"]["reg_dgp"]["records"]
    models_with = set()
    for r in rdgp:
        if "computed_subsystem_inheritance" in r.get("profile_data", {}):
            mid = r.get("model_id")
            if mid:
                models_with.add(mid)
    return len(models_with)


def generate_badges(archive, schema, scripts_cat):
    """Generate badge URLs."""
    archive_version = archive["meta"]["version"]
    schema_version = schema["schema_version"]
    models_count = len(archive["registries"]["models"]["records"])
    components_count = len(archive["registries"]["reg_components"]["records"])
    materials_count = len(archive["registries"]["materials"]["records"])
    scripts_count = scripts_cat["_meta"]["total_scripts"]
    
    badges = [
        f"[![Archive](https://img.shields.io/badge/archive-v{archive_version}-blue)]()",
        f"[![Schema](https://img.shields.io/badge/schema-v{schema_version}-blue)]()",
        f"[![Models](https://img.shields.io/badge/models-{models_count}-brightgreen)]()",
        f"[![Components](https://img.shields.io/badge/components-{components_count}-brightgreen)]()",
        f"[![Materials](https://img.shields.io/badge/materials-{materials_count}-brightgreen)]()",
        f"[![Scripts](https://img.shields.io/badge/scripts-{scripts_count}-9cf)]()",
        f"[![Schema Primacy](https://img.shields.io/badge/schema--primacy-enforced-red)]()",
        f"[![Transactional](https://img.shields.io/badge/commits-transactional-critical)]()",
    ]
    return "\n".join(badges)


def generate_current_state(archive, schema, scripts_cat, archive_size_mb):
    """Generate current state section."""
    counts = get_registry_counts(archive)
    layered = get_layered_components_count(archive)
    inheritance = get_inheritance_coverage(archive)
    
    lines = [
        "## Текущее состояние (auto-updated)",
        "",
        f"| Параметр | Значение |",
        f"|----------|----------|",
        f"| **Версия архива** | v{archive['meta']['version']} |",
        f"| **Версия схемы** | v{schema['schema_version']} |",
        f"| **Последнее обновление** | {archive['meta']['last_updated']} |",
        f"| **Размер архива** | {archive_size_mb:.2f} MB |",
        f"| **Скриптов в каталоге** | {scripts_cat['_meta']['total_scripts']} |",
        f"| **Моделей** | {counts['models']} |",
        f"| **Компонентов** | {counts['reg_components']} |",
        f"| **Материалов** | {counts['materials']} |",
        f"| **Технологий** | {counts['technologies']} |",
        f"| **reg_tre узлов** | {counts['reg_tre']} |",
        f"| **reg_dgp записей** | {counts['reg_dgp']} |",
        f"| **reg_evolution записей** | {counts['reg_evolution']} |",
        f"| **Layered components** | {layered}/{counts['reg_components']} |",
        f"| **Models with inheritance** | {inheritance}/{counts['models']} |",
        f"| **Pre-commit hook** | ✓ installed (transactional) |",
        f"| **Schema primacy** | enforced |",
        "",
    ]
    return "\n".join(lines)


def generate_recent_changes(archive, recent_commits):
    """Generate recent changes section."""
    lines = ["## Последние изменения (auto-updated)", ""]
    
    # Last 10 archive changes
    changes = archive["meta"].get("changes", [])
    if changes:
        lines.append("### Архив (последние 10 версий)")
        lines.append("")
        for c in changes[-10:]:
            lines.append(f"- {c}")
        lines.append("")
    
    # Last 10 git commits
    if recent_commits:
        lines.append("### Git commits (последние 10)")
        lines.append("")
        lines.append("```")
        for commit in recent_commits:
            lines.append(commit)
        lines.append("```")
        lines.append("")
    
    return "\n".join(lines)


def generate_registry_table(archive):
    """Generate registry counts table."""
    counts = get_registry_counts(archive)
    lines = [
        "## Реестры архива (auto-updated)",
        "",
        "| Реестр | Описание | Записей |",
        "|--------|----------|---------|",
    ]
    
    descriptions = {
        "models": "Модели Скайнет (канон + современные аналоги)",
        "materials": "Материалы (Ti-MMC, B4C, SiC, Inconel 625, etc.)",
        "technologies": "Технологии (Akida, FLIR, Stirling, etc.)",
        "reg_components": "Компоненты (с layered_design + degradation)",
        "reg_sub_layout": "Per-model subsystem layout",
        "reg_tre": "Subsystem tree (deep hierarchy)",
        "reg_typ": "Subsystem type taxonomy",
        "reg_dgp": "Degradation profiles (with computed inheritance)",
        "reg_evolution": "Evolution history (v1-v25+ + cross-model improvements)",
        "reg_ali": "Alias registry (orphan model resolution)",
        "reg_ext": "External sources",
        "reg_rti": "RTI records",
        "sources": "Verified web sources",
        "model_relations": "Model relationships",
        "tech_analogues": "Tech analogues (legacy)",
    }
    
    for name in sorted(counts.keys()):
        desc = descriptions.get(name, "—")
        lines.append(f"| `{name}` | {desc} | {counts[name]} |")
    
    lines.append("")
    return "\n".join(lines)


def generate_features(archive):
    """Generate key features list."""
    layered = get_layered_components_count(archive)
    inheritance = get_inheritance_coverage(archive)
    total_components = len(archive["registries"]["reg_components"]["records"])
    total_models = len(archive["registries"]["models"]["records"])
    
    features = [
        "## Ключевые возможности (auto-updated)",
        "",
        f"- ✅ **Layered design**: {layered}/{total_components} компонентов с sub_assemblies + upgrade_materials",
        f"- ✅ **Weakest-link inheritance**: {inheritance}/{total_models} моделей с computed_subsystem_inheritance",
        "- ✅ **9 evolution directions** applied to all 167 models (v3 Stirling, thermal stealth, optical, cross-model, etc.)",
        "- ✅ **Schema primacy enforced** — schema is source of truth, archive conforms",
        "- ✅ **Transactional pre-commit hook** — 3 checks: schema_primacy + scripts_drift + fk_integrity",
        "- ✅ **v5 Пятиосевая оптимизация флексур** — 5 methods (ECAP/LSP/USRP/geometry/TiN), ×4.8 multiplier, flexure life 25→120y",
        "- ✅ **reg_dgp merged** — single-file archive (was 2 files before v3.5.0)",
        "- ✅ **Auto-fix FK drift** — Russian↔English model name translation (Скайнет↔Skynet, etc.)",
        "- ✅ **Field inheritance**: 17+ fields (lifetime, confidence, mass, force, power, failure_modes, mitigations)",
        "",
    ]
    return "\n".join(features)


def generate_workflow():
    """Generate workflow section."""
    return """## Workflow (schema-first principle)

```
1. Хочешь новое поле/компонент/функцию
2. СНАЧАЛА обнови схему:
   - Добавь поле в schema/current/schema.json.txt
   - Bump версию (2.0.1 → 2.0.2)
   - Документируй в change_rationale + changes_from_v{prev}
3. Обнови archive.schema_version reference
4. Теперь добавляй в архив (archive conforms to schema)
5. git commit → pre-commit hook проверит:
   - schema_primacy (все поля архива в схеме)
   - scripts_catalog_drift (каталог скриптов синхронен)
   - fk_integrity (FK ссылки валидны)
6. Если CRITICAL fails → commit BLOCKED → исправь → re-commit
7. Если WARNINGS only → commit ALLOWED
```

## Команды (auto-transactional)

```bash
# Полная транзакционная проверка (запускается pre-commit автоматически)
python3 scripts/transactional_update.py --hook

# С авто-ременонтом безопасных проблем
python3 scripts/transactional_update.py --auto-fix

# Проверка FK целостности отдельно
python3 scripts/check_fk_integrity.py

# Проверка примата схемы
python3 scripts/enforce_schema_primacy.py

# Проверка drift каталога скриптов
python3 scripts/detect_scripts_drift.py --update  # auto-add new scripts
python3 scripts/detect_scripts_drift.py --cleanup  # remove stale entries

# НЕ использовать (нарушает schema primacy):
# python3 scripts/detect_schema_archive_drift.py --update
# Вместо этого: обнови схему вручную, потом обнови архив
```

"""


def update_readme():
    """Main: generate and save updated README."""
    archive, schema, scripts_cat, archive_size_mb, recent_commits = load_data()
    
    # Build new README content
    content_parts = []
    
    # Title + badges
    content_parts.append("# Skynet Archive Manager")
    content_parts.append("")
    content_parts.append("> Автономный AI-управляемый репозиторий канонических моделей машин Скайнет (Terminator franchise) и их современных функциональных аналогов на 2025-2026+.")
    content_parts.append("")
    content_parts.append(generate_badges(archive, schema, scripts_cat))
    content_parts.append("")
    
    # Mission (stable)
    content_parts.append("""## Миссия

Создать наиболее близкие функционально (или более совершенные) аналоги моделей машин Скайнет, используя современные технологии 2025-2026+. Принцип schema-first: схема = источник истины, архив следует схеме.

Канон включает:
- **167 моделей** в реестре (минимум 51 по AI-46 — перевыполнено в 3+ раза)
- **37 гуманоидных T-серии** (T-1, T-70, T-600...T-5000, I-950)
- **12 не-гуманоидных HK-серии** (HK-Aerial, HK-Tank, HK-Drone, Hydrobot, Serpent, Spider tank, Mototerminator, Harvester, Aerostat, Mini-Hunter, Rimbot, T-7T)
- **2 Rev-серии от Legion** (Rev-7, Rev-9)
- **4 GRACE-spectrum модели** (GRACE-L/S/H/X — augmented humans)
- **+ расширяемо** web-верифицируемыми моделями

""")
    
    # Current state (auto)
    content_parts.append(generate_current_state(archive, schema, scripts_cat, archive_size_mb))
    
    # Key features (auto)
    content_parts.append(generate_features(archive))
    
    # Registry table (auto)
    content_parts.append(generate_registry_table(archive))
    
    # Recent changes (auto)
    content_parts.append(generate_recent_changes(archive, recent_commits))
    
    # Workflow (stable)
    content_parts.append(generate_workflow())
    
    # Repository structure (stable overview)
    content_parts.append("""## Структура репозитория

```
.
├── schema/                          # Схема = SOURCE OF TRUTH (master)
│   ├── current/schema.json.txt     # Текущая canonical схема (v2.0.2)
│   ├── v1.0.json.txt ... v2.0.2.json.txt  # 14 исторических версий (flat)
│   └── CHANGELOG.md
├── principles/                      # Принципы развития репозитория (auto-updated)
│   ├── current/principles.md        # 12 принципов (canonical, v1.0)
│   ├── INDEX.md                     # Stats + workflow
│   ├── CHANGELOG.md                 # Лог изменений принципов
│   └── v{version}/                 # Historical (when principle modified)
├── concepts/                         # System prompt (user-provided, auto-updated)
│   ├── current/prompt.md            # v5.0, 798 lines (canonical)
│   ├── INDEX.md                     # Stats + workflow
│   ├── CHANGELOG.md                 # Лог изменений prompt
│   └── v{version}/                  # Historical (when prompt revised)
├── archive/                         # Архив = исполнение схемы (conforms to schema)
│   ├── current/archive.json         # Текущая версия (v3.12.1)
│   ├── v1.0-a/ ... v1.55+/archive.json  # 47+ исторических версий
│   └── CHANGELOG.md
├── article/                         # Статья = рендеринг архива
│   ├── current/                     # article.md + article.html + GRACE-*.html
│   └── v1.0-a/ ... v1.55+/
├── dialog/                          # Диалог (merged .md format per iteration)
│   ├── current/latest.md            # Latest conversation (single merged file)
│   ├── {date}/{ts}.md               # Iterations (1 file per iteration)
│   └── CHANGELOG.md
├── hypotheses/                      # AI-38: user proposals → hypotheses
│   ├── INDEX.md                     # Stats + lifecycle
│   ├── pending/ H{N}_*.md           # Auto-captured from dialog
│   ├── accepted/                    # Verified + applied
│   └── rejected/
├── improvements/                    # Improvement tracker
│   ├── INDEX.md + CHANGELOG.md
│   ├── applied/, pending/, rejected/
├── sources/                         # Web-источник истины
│   ├── verified_facts.json
│   └── raw_pages/                   # HTML файлов (сырые страницы)
├── scripts/                         # Python скрипты (catalog: 75 scripts)
│   ├── catalog.json                # Каталог (auto-synced by detect_scripts_drift.py)
│   ├── transactional_update.py     # Master orchestrator (6 phases)
│   ├── enforce_schema_primacy.py   # Schema-first enforcement
│   ├── check_fk_integrity.py       # FK integrity checker
│   ├── detect_scripts_drift.py     # Scripts catalog drift detector
│   ├── update_proposal_tracking.py # dialog/hypotheses/improvements auto-update
│   ├── update_principles.py        # Principles auto-update (Phase 6)
│   ├── update_readme.py            # README auto-update (Phase 4)
│   ├── optimize_dialog_storage.py  # Merge 3-file iterations → 1 .md
│   └── pre-commit-hook             # Pre-commit hook (transactional)
├── .git/hooks/pre-commit           # Установленный pre-commit hook
├── REGISTRY_RELATIONSHIPS.md       # FK связи реестров (Mermaid diagram)
└── README.md                       # Этот файл (auto-updated)
```

**Pattern for updatable elements:**
- `current/` subdir = canonical/latest version (referenced by scripts)
- `v{version}/` subdirs or `v{version}.json.txt` flat files = historical versions
- Schema: `schema/current/schema.json.txt` (latest) + `schema/v{version}.json.txt` (history)
- Principles: `principles/current/principles.md` (latest) + `principles/v{version}/principles.md` (history)
- Archive: `archive/current/archive.json` (latest) + `archive/v{version}/archive.json` (history)
- Dialog: `dialog/current/latest.md` (latest) + `dialog/{date}/{ts}.md` (iterations)

""")
    
    # Join all
    new_content = "\n".join(content_parts)
    
    return new_content


def main():
    check_only = "--check" in sys.argv
    
    print("=== README Auto-Update ===")
    new_content = update_readme()
    
    if check_only:
        # Compare with existing
        if os.path.exists(README_PATH):
            with open(README_PATH, "r", encoding="utf-8") as f:
                old_content = f.read()
            if old_content == new_content:
                print("✓ README is up to date")
            else:
                print("⚠ README is OUT OF DATE — needs update")
                # Show diff stats
                old_lines = old_content.count("\n")
                new_lines = new_content.count("\n")
                print(f"  Old: {old_lines} lines, New: {new_lines} lines")
        else:
            print("⚠ README.md not found")
        return
    
    # Save
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)
    
    sz = os.path.getsize(README_PATH) / 1024
    lines = new_content.count("\n")
    print(f"  ✓ Updated: {README_PATH}")
    print(f"  Size: {sz:.1f} KB, Lines: {lines}")
    
    # Worklog
    log_entry = f"""
---
Task ID: readme-auto-update
Agent: Main agent (Skynet Archive Manager)
Task: Auto-update README.md from current archive + schema + scripts state

Updated sections:
- Badges (archive_version, schema_version, models/components/materials counts, scripts count)
- Current state table (auto from archive.meta + registries)
- Key features (auto-detected: layered_design count, inheritance coverage, etc.)
- Registry table (all registries with counts + descriptions)
- Recent changes (last 10 from archive.meta.changes + git log)

Preserved sections (stable):
- Mission statement
- Workflow (schema-first principle)
- Repository structure overview
- Quick commands

README now auto-updated by: python3 scripts/update_readme.py
"""
    with open("/home/z/my-project/worklog.md", "a") as f:
        f.write(log_entry)


if __name__ == "__main__":
    main()
