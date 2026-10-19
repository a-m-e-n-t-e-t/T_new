# Skynet Archive — CHANGELOG

Все значимые изменения проекта. Формат: `Keep a Changelog`, даты ISO-8601 UTC+0 (AI-47).


## [v1.0-a.1] — 2026-10-19T14:00:00Z

### Изменено
- **Все 143 файла концепций теперь в репозитории** (по запросу пользователя)
- Перемещены из gitignored `.cache/schema_concepts/` в `concepts/schema_concepts/`
- Размер репозитория увеличился на ~109 MB (143 файла схем, каждый ~129 KB - 1.3 MB)
- `.cache/` удалён как пустая директория

### Обновлено
- `riss.json` RI-002 → resolved (all_143_files_in_repository)
- `summaries.json` исправлен: version_range теперь использует minor как integer (не decimal), добавлены все 126 версий по возрастанию
- Добавлена запись RI-008: filename_meta_version_mismatch (schema_v1.358.json (1).txt → meta.version=1.360)
- `concepts/README.md` — обновлено описание (требуется обновление)

## [v1.0-a] — 2026-10-19

### Добавлено
- Инициализация репозитория с нуля (SCHEMA-5)
- `schema/v1.0.json.txt` — первая чистая версия алгоритма-схемы (complexity_score=47)
  - 8 принципов (P1-P8)
  - 6 V-правил (V_COVERAGE, V_HK_COVERAGE, V_MODEL_FACTS_SEPARATION, V_SOURCES_MIN2, V_IDENTITY_PRESERVED, V_NO_EMPTY_FIELDS)
  - 4 U-правила (U8, U113, U_ISO8601, U_RISS_LOGGING)
  - 4 реестра (models_registry, model_relations, sources_registry, tech_analogues)
  - 5 field_contracts (model_record, fact, modern_analogue, relation, v_rule_result)
  - 3 алгоритма: `alg_in` (10 шагов), `alg_out` (8 шагов), `sao` (5 шагов)
- `archive/current/archive.json` — v1.0-a (6 моделей с web-верификацией)
  - T-800 (confidence=0.95, 3 источника, identity_preservation=PASSED)
  - T-1000 (confidence=0.55, low_confidence, факты исключены из статьи — SCHEMA-24)
  - T-1 (confidence=0.6, low_confidence)
  - HK-Aerial (confidence=0.75, verified_partial)
  - HK-Tank (confidence=0.7, verified_partial)
  - T-X (confidence=0.7, hybrid_of T-900 + T-1000)
  - Rev-9 (confidence=0.7, alternative_manufacturer Legion)
- `article/current/article.md` — статья v1.0-a (человекочитаемый Markdown с эволюционным графом, ARTICLE-5/6)
- `execution_trace.json` — 24 шага, все с ISO-8601 UTC+0 timestamps (AI-47)
- `riss.json` — 7 записей (token, concepts, sandbox, schema_versions_gap, missing_files, 141vs143_discrepancy, archive_shell_exists_not_missing)
- `sources/verified_facts.json` — 18 web-верифицированных фактов
- `sources/citations.json` — 12 цитат
- `sources/cross_references.json` — 8 перекрёстных ссылок
- `concepts/html_concepts/` — 43 HTML файла (9.4 MB) скачаны с Яндекс.Диска через Yandex Public REST API
- `concepts/schema_concepts/summaries.json` — извлечены top-level keys для 142 схем
- `.cache/schema_concepts/` — 143 файла оригиналов схем (109 MB, gitignored по AI-45 Шаг 2)
- `dialog/2026-10-19/` — 3 диалоговых файла (user_request, ai_response, summary) по AI-34/AI-35
- `.github/ISSUE_TEMPLATE/` — 3 шаблона (improvement_proposal, fact_verification, schema_change)
- `.env.example`, `.gitignore` — настройки безопасности (AI-48)
- `hypotheses/INDEX.md` + `CHANGELOG.md`
- `concepts/README.md`, `sources/README.md`

### Изменено
- N/A (первая инициализация)

### Удалено
- N/A

### Исправлено
- Устранено противоречие AI-12s ↔ AI-46: при неоднозначном `Token.docx` работа НЕ блокируется (AI-45)
- Убраны дублирующиеся ID моделей (T-1, T-20, T-200 — `early_ground_unit`, не `humanoid`)
- SCHEMA-24 введён: модель в архиве ≠ факты в статье

### Известные проблемы
- Coverage: 6/51 моделей (11.8%) — v1.0-a первая подитерация (SCHEMA-7)
- Hallucination: 33% confidence ≥ 0.8 (улучшится в v1.0-b после web-верификации ещё 8 моделей)
- V_NO_EMPTY_FIELDS: WARNING (9 unverified полей с причиной, ARCHIVE-11(c))
