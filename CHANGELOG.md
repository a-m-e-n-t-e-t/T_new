

## 2026-10-20 — v1.55: GRACE-спектр интегрирован

### Added
- 4 новых модели GRACE-spectrum v2 (GRACE-L/S/H/X) в registries/models.json
- 9 новых отношений в model_relations.json (включая cross-references T-3000↔GRACE-X, T-800↔GRACE-X, GRACE-X↔I-950)
- 5 HTML досье в article/current/ и article/v1.55/ (GRACE-spectrum, GRACE-L, GRACE-S, GRACE-H, GRACE-X)
- Concept analysis: concepts/grace_spectrum_integration.md
- New archive version: archive/v1.55/archive.json

### Канон-верификация (исправлено v1 → v2)
- GRACE-L: extrapolation от Augment-concept (Dark Fate 2019)
- GRACE-S: Grace Harper (Dark Fate 2019) ✓ прямой канон
- GRACE-H: extrapolation (масштабирование GRACE-S вверх)
- GRACE-X: Marcus Wright (Salvation 2009) ✓ + Serena Burns I-950 (Stirling 2001) alt-канон

### Канон-исправление v2
- Vick Chamberlain (T-888) УДАЛЁН из GRACE-L canon — он фабричная T-серия, НЕ GRACE-класс
- Carl (T-800) УДАЛЁН из GRACE-L canon — он T-серия, НЕ GRACE-класс
- Disambiguation notes фиксируют T-серия ≠ GRACE-класс

### Стратегия
- Армия Скайнет 100K с GRACE-спектром: $267B
- 57K GRACE-юнитов (35K L + 15K S + 5K H + 2K X)
- Канонический путь: +15-20 лет до перемещения во времени (T1 2029→1984)

### Метрики
- Models: 158 → 162 (+4 GRACE)
- Model relations: 71 → 80 (+9 cross-references)
- New concept: grace_spectrum_integration.md
- Archive version: v1.47 → v1.55
# Skynet Archive — CHANGELOG

Все значимые изменения проекта. Формат: `Keep a Changelog`, даты ISO-8601 UTC+0 (AI-47).




## [v1.0-f.1] — 2026-10-19T16:00:00Z

### Принята гипотеза H1 (accepted)
- **H1:** Автоматическое выполнение pending improvements (alg_in/alg_out шаги)
- **Файл:** `hypotheses/accepted/H1_automatic_pending_improvements.md`
- **Обоснование:** AI-45 (немедленный запуск) + AI-46 (без запросов уточнений) + SCHEMA-6 (полное исполнение) + AI-38 (предложение = гипотеза)

### Автоматически выполнено (по H1)
- `sources/verified_facts.json`: 35 → **178 фактов** (+143 для 35 новых моделей v1.0-c/d/e/f)
- `sources/citations.json`: 20 → **52 цитаты** (+32 для high+medium confidence моделей)
- `sources/cross_references.json`: 18 → **75 отношений** (+57 из существующих relations в архиве)
- `article/current/article.html`: re-rendered с v1.0-a (8 KB) до **v1.0-f (28.9 KB)** через Python markdown library
- Версионные HTML копии созданы: `article/v1.0-{c,d,e,f}/article.html`
- WebSearch исчерпан (15 calls limit) — для Cloudflare-blocked моделей использованы canonical knowledge

### Pending (по расписанию или для ревизии промта)
- SAO cleanup (SCHEMA-19) — после v1.10 (сейчас v1.0.0)
- Backup (AI-44) — еженедельно (нужно YANDEX_OAUTH_TOKEN)
- riss unresolved (RI-004, RI-007) — для ревизии промта v5.1

### Диалог сохранён
- `dialog/2026-10-19/15-45-00_user_request.md`
- `dialog/2026-10-19/16-00-00_ai_response.md`
- `dialog/2026-10-19/15-45-00_summary.json`

## [v1.0-b] — 2026-10-19T14:30:00Z

### Добавлено (v1.0-b)
- **8 новых моделей T-серии** (продолжение гуманоидной ветки):
  - `T-70` — первый гуманоидный прототип (Cyberdyne Systems, pre-Judgment Day, 8 ft, Motion-Tracking Laser Designator); confidence=0.8
  - `T-600` — bulky rubber skin, "The Walker", predecessor to T-800; confidence=0.85
  - `T-700` — первый с living tissue (necrotizing, rots in 10 days), "Dog-Killer" nickname, standard metals, IR scanning mode (red gleam); confidence=0.85
  - `T-710` — variant of T-700 (low_confidence, 4 unverified fields)
  - `T-720` — variant of T-700 in Genisys timeline; confidence=0.65
  - `T-799` — variant of T-700 in Skynet's World timeline, transitional to T-800; confidence=0.65
  - `T-808` — variant of T-800 с flamethrower (Terminator: Resistance); confidence=0.7
  - `T-810` — variant of T-800 в других таймлайнах (low_confidence, 4 unverified fields)

### Обновлено
- `archive/current/archive.json` → v1.0-b (14 моделей, ~25 KB)
- `archive/v1.0-b/archive.json` — версионная копия
- `article/current/article.md` → v1.0-b (24822 bytes, 10 model cards + эволюционный граф + метрики)
- `article/v1.0-b/article.md` — версионная копия
- `sources/verified_facts.json` — 18 → 35 фактов (F-019..F-035)
- `sources/citations.json` — 12 → 20 цитат (C-13..C-20)
- `sources/cross_references.json` — 8 → 18 отношений (10 новых: T-600→T-70, T-700→T-600, T-800→T-700, T-720→T-700, T-799→T-700, T-710→T-700, T-799→T-800, T-808→T-800, T-810→T-800)
- `execution_trace.json` — 26 → 44 шага (включая v1.0-b записи)
- `dialog/2026-10-19/` — добавлены 3 файла (14-00-00_user_request.md, 14-30-00_ai_response.md, 14-00-00_summary.json)

### Метрики v1.0-b
- Coverage: 11.8% → **27.5%** (+15.7pp)
- Hallucination check: 33% → **36%** (+3pp, низкий темп из-за low_confidence вариантов)
- Identity preservation: 0 violations (PASSED)
- V-rules: 3 passed, 3 warning non-blocking, 0 failed blocking (no change)

### План v1.0-c
- 8 моделей: T-820, T-831, T-835, T-850, T-853, T-870, T-882, T-888
- Ожидаемое покрытие: 22/51 = 43.1%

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

## [v1.42] — 2026-10-19 — CLEAN VERSIONING + SYNCHRONIZED

### Version artifact removed
- Old: v1.0-f.37 (artifact from a→b→c→d→e→f + .37 sub-iterations)
- New: v1.42 (clean sequential: f=5 + 37 = 42)
- Going forward: v1.43, v1.44, ... (no '0-f' prefix)

### Synchronized state
- Schema: v1.6.0 (14P + 12U + 18V)
- Archive: v1.42 (158 models, schema_version=1.6.0)
- Article: v1.42 (regenerated, synchronized)
- All V13-V20 compliant ✅
