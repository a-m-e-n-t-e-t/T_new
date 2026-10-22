# Prompts — INDEX

> CANONICAL system prompt defining all operational rules for the Skynet Archive agent.
> Canonical: `prompts/current/prompt.md`
> Auto-updated by: `scripts/update_prompts.py` (Phase 7 in transactional_update.py)

## Статистика (auto-updated)

- **Current version:** v5.0
- **Line count:** 799
- **Size:** 91.4 KB
- **Char count:** 60990
- **Last updated:** 2026-10-22 04:43 UTC
- **Historical versions:** 0 (none)
- **External source:** `/home/z/my-project/upload/skynet_archive_prompt_v5.0.md`
- **Attached to first dialog:** `dialog/2026-10-19/00-00-00.md`

## Workflow

1. User provides prompt externally (`/home/z/my-project/upload/...`)
2. update_prompts.py re-imports to `prompts/current/prompt.md` if newer
3. Detects prompt revision proposals in dialog (keywords: промпт, prompt, v5.1, etc.)
4. If detected: save historical + bump version + log in CHANGELOG
5. User manually applies revision (per AI-N12, agent doesn't modify prompt directly)
6. Commit (transactional checks run)

## Modification keywords (auto-detect)

`промпт`, `prompt`, `v5.1`, `v5.2`, `v5.3`, `v6.0`, `revision`, `ревизия`, `AI-N12`, `meta.*hypothesis`, `system prompt`, `системный промпт`, `Skynet Archive Manager v5`, `rule.*revision`, `правило.*ревизия`
