#!/usr/bin/env python3
"""
Auto-render article from archive data.
Generates article/current/article.md with model catalog, component stats, etc.

Phase 8 in transactional_update.py.
"""
import json
import os
from datetime import datetime, timezone

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"
ARTICLE_DIR = f"{REPO_PATH}/article/current"
ARTICLE_PATH = f"{ARTICLE_DIR}/article.md"


def render_article():
    """Generate article.md from current archive state."""
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    
    meta = a.get("meta", {})
    version = meta.get("version", "?")
    
    # Collect stats
    models = a["registries"]["models"]["records"]
    components = a["registries"]["reg_components"]["records"]
    materials = a["registries"]["materials"]["records"]
    technologies = a["registries"]["technologies"]["records"]
    reg_tre = a["registries"]["reg_tre"]["records"]
    reg_dgp = a["registries"]["reg_dgp"]["records"]
    reg_evolution = a["registries"]["reg_evolution"]["records"]
    
    # Count layered components
    layered = sum(1 for c in components if "layered_design" in c.get("evolution", {}))
    
    # Count models with inheritance
    inheritance = sum(1 for r in reg_dgp if "computed_subsystem_inheritance" in r.get("profile_data", {}))
    
    # Group models by category
    by_cat = {}
    for m in models:
        cat = m.get("category", "other")
        by_cat.setdefault(cat, []).append(m)
    
    lines = [
        f"# Skynet Archive — Engineering Article (auto-rendered v{version})",
        "",
        f"> Auto-generated from archive/current/archive.json on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "> This article is a rendering of the archive data. Do not edit manually — auto-regenerated on every commit.",
        "",
        "## Миссия",
        "",
        "Создать наиболее близкие функционально (или более совершенные) аналоги моделей машин Скайнет,",
        "используя современные технологии 2025-2026+.",
        "",
        f"## Сводка (v{version})",
        "",
        f"| Параметр | Значение |",
        f"|----------|----------|",
        f"| **Моделей** | {len(models)} |",
        f"| **Компонентов** | {len(components)} ({layered} с layered_design) |",
        f"| **Материалов** | {len(materials)} |",
        f"| **Технологий** | {len(technologies)} |",
        f"| **reg_tre узлов** | {len(reg_tre)} |",
        f"| **reg_dgp записей** | {len(reg_dgp)} |",
        f"| **reg_evolution записей** | {len(reg_evolution)} |",
        f"| **Models with inheritance** | {inheritance}/{len(models)} |",
        f"| **Размер архива** | {os.path.getsize(ARCHIVE_PATH)/1024/1024:.1f} MB |",
        f"| **Версия схемы** | v{a.get('schema_version', '?')} |",
        "",
    ]
    
    # Model catalog by category
    lines.append("## Каталог моделей")
    lines.append("")
    for cat in sorted(by_cat.keys()):
        cat_models = by_cat[cat]
        lines.append(f"### {cat} ({len(cat_models)} моделей)")
        lines.append("")
        lines.append("| ID | Name |")
        lines.append("|-----|------|")
        for m in sorted(cat_models, key=lambda x: x.get("id", ""))[:20]:
            lines.append(f"| {m.get('id', '?')} | {m.get('name', '?')[:60]} |")
        if len(cat_models) > 20:
            lines.append(f"| ... | +{len(cat_models) - 20} more |")
        lines.append("")
    
    # Component summary
    lines.append("## Компоненты")
    lines.append("")
    lines.append(f"Всего {len(components)} уникальных типов компонентов, из них {layered} имеют layered_design (многослойную архитектуру с sub-assemblies).")
    lines.append("")
    
    # Layered components by type
    by_sub = {}
    for c in components:
        if "layered_design" in c.get("evolution", {}):
            st = c.get("identity", {}).get("subsystem_type", "?")
            by_sub.setdefault(st, []).append(c.get("identity", {}).get("name", "?"))
    
    if by_sub:
        lines.append("### Layered components по типу подсистемы")
        lines.append("")
        lines.append("| Подсистема | Компоненты |")
        lines.append("|-----------|------------|")
        for st in sorted(by_sub.keys()):
            items = by_sub[st]
            lines.append(f"| {st} | {', '.join(items[:5])}{'...' if len(items) > 5 else ''} ({len(items)}) |")
        lines.append("")
    
    # Weakest-link inheritance
    lines.append("## Weakest-Link Inheritance")
    lines.append("")
    lines.append(f"Принцип цепочечной надёжности: подсистема живёт столько, сколько её слабейший компонент.")
    lines.append(f"Вычислено для {inheritance}/{len(models)} моделей.")
    lines.append("")
    lines.append("Пример T-800 (bottleneck identification):")
    lines.append("- Model lifetime: 27y ← Stirling v3 (power_source)")
    lines.append("- Confidence: 0.3 ← primary plasma rifle (armament)")
    lines.append("- Total mass: 145.45 kg")
    lines.append("")
    
    # 3D models
    lines.append("## 3D модели")
    lines.append("")
    models_dir = f"{REPO_PATH}/3d_models"
    if os.path.exists(models_dir):
        glb_files = [f for f in os.listdir(models_dir) if f.endswith(".glb")]
        lines.append(f"**{len(glb_files)} GLB файлов** (1 на модель, 5 named layers внутри каждого)")
        lines.append("")
        lines.append("Просмотр: [3D Viewer](../../3d_models/viewer.html)")
        lines.append("")
    
    # Key engineering highlights
    lines.append("## Ключевые инженерные решения")
    lines.append("")
    lines.append("1. **Schema Primacy** — схема = источник истины, архив следует схеме")
    lines.append("2. **Weakest-Link Inheritance** — 17+ полей propagate (MIN/SUM/UNION)")
    lines.append("3. **Layered Design** — 66 компонентов с sub-assemblies + upgrade_materials")
    lines.append("4. **v5 Flexure Upgrade** — 5 методов (ECAP/LSP/USRP/geometry/TiN), ×4.8, 25→120y")
    lines.append("5. **Transactional Commits** — 3 critical checks (schema_primacy + scripts_drift + fk_integrity)")
    lines.append("6. **AI-38** — каждый запрос пользователя = гипотеза (auto-captured)")
    lines.append("7. **Auto-Update** — README + dialog + hypotheses + improvements + principles + article")
    lines.append("")
    
    # Principles reference
    lines.append("## Принципы")
    lines.append("")
    lines.append("40 принципов (28 initial from prompt v5.0 + 12 derived from conversations).")
    lines.append("См. [principles/current/principles.md](../../principles/current/principles.md)")
    lines.append("")
    
    # Footer
    lines.append("---")
    lines.append(f"*Auto-rendered by scripts/render_article.py on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}*")
    lines.append(f"*Archive version: v{version}*")
    lines.append(f"*Schema version: v{a.get('schema_version', '?')}*")
    
    content = "\n".join(lines)
    
    os.makedirs(ARTICLE_DIR, exist_ok=True)
    with open(ARTICLE_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    
    return len(lines)


def main():
    print("=== Phase 8: Auto-render article ===")
    lines = render_article()
    sz = os.path.getsize(ARTICLE_PATH) / 1024
    print(f"  ✓ Rendered: article/current/article.md ({lines} lines, {sz:.1f} KB)")


if __name__ == "__main__":
    main()
