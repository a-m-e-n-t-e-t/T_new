# User Request — 2026-10-19 18:20:00 UTC

запусти новую сессию и выполни (riss unresolved (RI-004, RI-007) — для ревизии промта v5.0→v5.1)

## Контекст

После завершения циклической сессии (commit `25db896` — v1.0-f.5, web-verification цикл завершён, 20 high_confidence models, 201 verified facts), пользователь дал команду запустить новую сессию и выполнить оставшийся pending task: riss unresolved (RI-004, RI-007) — для ревизии промта v5.0→v5.1.

Согласно AI-N12 v5.0:
- ИИ не модифицирует промт напрямую (промт — внешний файл, недоступен агенту)
- Мета-гипотеза сохраняется в `/hypotheses/accepted/Meta_H{N}.md` с пометкой `meta=true`
- Мета-гипотеза **предлагается пользователю** для ручного включения в промт

## Запланированные действия

1. **AI-S16 — Восстановление контекста**:
   - Прочитать dialog/CHANGELOG.md (последние обмены)
   - Прочитать execution_trace.json (last commit 25db896, v1.0-f.5)
   - Прочитать riss.json (unresolved entries)

2. **Анализ riss unresolved**:
   - RI-004: schema_versions_missing_ranges (фактический список разрывов)
   - RI-005: zip_and_templates_claim (archive files СУЩЕСТВУЮТ)
   - RI-006: file_count_discrepancy (143 файла, не 141)
   - RI-007: earliest_schema_v1_82_not_v1_126 (ранняя v1.56, не v1.126)

3. **Создать Meta_H2** (мета-гипотеза для ручного включения в промт v5.1):
   - Файл: `/hypotheses/accepted/Meta_H2_prompt_v5.1_revision.md`
   - 5 точечных исправлений промта v5.0 → v5.1
   - 3 дополнительных улучшения (включая AI-49 для H1)

4. **Обновить riss.json**:
   - RI-004, RI-006, RI-007 → status='addressed_via_meta_h2'
   - RI-005 → additional_reference на Meta_H2
   - Все 4 записи получат status='resolved' ПОСЛЕ ручного применения промта v5.1

5. **Обновить hypotheses/INDEX.md** (Meta_H2 listed, meta=true)

6. **Обновить execution_trace.json** (new session steps)

7. **Сохранить диалог** (3 файла в dialog/2026-10-19/)

8. **git commit + push** в GitHub
