# Principles — INDEX

> Свод принципов, управляющих развитием репозитория Skynet Archive.
> Canonical: `principles/current/principles.md`
> Auto-updated by: `scripts/update_principles.py` (Phase 6 in transactional_update.py)

## Статистика (auto-updated)

- **Total principles:** 12
- **Current version:** 1.0
- **Last updated:** 2026-10-22
- **Historical versions:** 0 (none)
- **Auto-update timestamp:** 2026-10-22 04:22 UTC

## Workflow

1. User proposal captured as hypothesis (AI-38, Принцип 3)
2. update_principles.py detects principle-modification keywords
3. If detected:
   - Save current → `principles/v{version}/principles.md` (historical)
   - Bump version in `principles/current/principles.md`
   - Note in CHANGELOG.md
4. User manually reviews + edits principle text
5. Commit (transactional checks run)

## Modification keywords (auto-detect)

`принцип`, `principle`, `правило`, `rule`, `V-rule`, `v_rule`, `schema-first`, `schema primacy`, `schema primacy`, `главенств`, `schema.*master`, `master.*schema`, `weakest-link`, `weakest link`, `наследован`, `layered`, `слоист`, `transactional`, `atomic`, `атомарн`, `AI-38`, `гипотеза`, `v5.*flexure`, `пятиосев`, `auto-update`, `автообновл`, `FK integrity`, `FK целостност`

## Principle list (auto-extracted from current)

- Принцип 1: Schema Primacy (главенство схемы)
- Принцип 2: Weakest-Link Inheritance (цепочечная надёжность)
- Принцип 3: AI-38 (предложение пользователя = гипотеза)
- Принцип 4: Transactional Commits (атомарность)
- Принцип 5: Layered Design (слоистая архитектура компонентов)
- Принцип 6: Field Inheritance (17+ полей)
- Принцип 7: Auto-Update on Commit (5 элементов)
- Принцип 8: Dialog Storage Optimization
- Принцип 9: Auto-FK-Drift Repair
- Принцип 10: Schema-Driven Pipeline (runtime schema reading)
- Принцип 11: v5 Flexure Upgrade (Пятиосевая оптимизация)
- Принцип 12: Compress Old Data