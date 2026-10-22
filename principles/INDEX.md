# Principles — INDEX

> Свод принципов, управляющих развитием репозитория Skynet Archive.
> Canonical: `principles/current/principles.md`
> Auto-updated by: `scripts/update_principles.py` (Phase 6 in transactional_update.py)

## Статистика (auto-updated)

- **Total principles:** 0
- **Current version:** 2.10
- **Last updated:** 2026-10-22
- **Historical versions:** 9 (v2.1, v2.2, v2.3, v2.4, v2.5, v2.6, v2.7, v2.8, v2.9)
- **Auto-update timestamp:** 2026-10-22 06:29 UTC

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
