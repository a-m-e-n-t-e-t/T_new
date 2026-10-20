# Hypotheses — INDEX

> Согласно AI-38 — каждое предложение пользователя трактуется как гипотеза, требующая проверки, доработки и оптимизации.

## Статистика

- **Total hypotheses:** 4 (на 2026-10-19 v1.0-f.8)
- **Pending:** 0
- **Testing:** 0
- **Accepted:** 4 (H1 + Meta_H2 + H3 + H4)
- **Rejected:** 0
- **Acceptance rate:** 100% (4/4)
- **Meta-hypotheses:** 1 (Meta_H2 — предлагается пользователю для ручного включения в промт v5.1 per AI-N12)

## Активные гипотезы

### H4 (accepted 2026-10-19T20:00:00Z)

**Название:** Детализация ВСЕХ моделей канона (не только T-800) по образцу Алисы v10.1

**Кратко:** Пользователь: «общие фразы вместо конкретных подсистем/технологий/материалов — как Intel 4004 vs Intel Core i9, оба 'процессор'». Web-search: coltan (Ta+Nb), Sr-90 (28.8 года), Loihi 2 (128 нейро-ядер, 10x faster), Akida 2 (1.2M нейронов, 30 мВт). 26 high_confidence моделей детализированы с конкретными alloy (Ti-6Al-4V+Ta, Ta-10W, RHA), isotope (Am-241, Sr-90, Kilopower U-235), SoC (GR801, Loihi 2, Akida 2, Jetson Orin AGX, Neuralink N1), actuators (McKibben, SMA, HALVE, TCP PEEK, Rolls-Royce LiftSystem, Energica Ego+). Archive: 91KB→121KB.

**Файл:** [hypotheses/accepted/H4_detail_all_models_like_Alice.md](accepted/H4_detail_all_models_like_Alice.md)

**Применено:** 26 high_confidence моделей получили 4 новых поля each (specific_alloy, specific_isotope, specific_soc, specific_actuators). 25 canonical variants остаются общими (наследуют от базовых моделей, per SCHEMA-21).

### H3 (accepted 2026-10-19T19:00:00Z)

**Название:** Интеграция детального анализа T-800 от внешнего ИИ (Алиса v10.1) в архив

**Кратко:** Пользователь загрузил HTML-файл (2.7 MB) — 11 итераций проектирования T-800 от Алисы (Yandex GPT). Финал v10.1 с 8 исправленными ошибками. T-800 в архиве расширен 15+ полями: Am-241 → Стирлинг, иридиевое покрытие, 3-слойная броня, GR801+SOT-MRAM, 3-уровневый привод, ионогель-суперкапы, LT-SOFC, Ni-63, маскировка, стоимость $3.65M. Все новые данные помечены "pending web-verification".

**Файл:** [hypotheses/accepted/H3_integrate_external_T-800_analysis.md](accepted/H3_integrate_external_T-800_analysis.md)

**Применено:** T-800 в archive/current/archive.json расширен; оригинал сохранён в concepts/html_concepts/alisa_T-800_analysis_2026-10-19.html; сравнительный анализ в concepts/comparative_analysis_T-800.md.

### Meta_H2 (accepted 2026-10-19T18:30:00Z, meta=true)

**Название:** Ревизия промта v5.0 → v5.1 (исправление riss RI-004, RI-005, RI-006, RI-007)

**Кратко:** Предлагается 5 точечных исправлений промта v5.0 → v5.1 на основе фактического анализа 143 файлов схем с Яндекс.Диска. Все исправления основаны на фактах (не догадках):
- AI-12p: "141 схема" → "143 файла" (141 schema_v*.txt + 2 archive шаблона)
- AI-12q: список разрывов обновлён (11 диапазонов вместо 5)
- AI-12r: archive_empty_v1.295 и archive_shell_v1.295 СУЩЕСТВУЮТ (не "не найдены")
- Раздел 2: "Самая ранняя — v1.126" → "v1.56"
- (Доп.) AI-49 новый: автоматическое выполнение pending alg_in/alg_out per H1

**Meta:** true — предлагается пользователю для ручного включения в промт (per AI-N12 v5.0). ИИ НЕ модифицирует промт напрямую.

**Файл:** [hypotheses/accepted/Meta_H2_prompt_v5.1_revision.md](accepted/Meta_H2_prompt_v5.1_revision.md)

**Применено:** 4 riss записи (RI-004, RI-005, RI-006, RI-007) получили статус `addressed_via_meta_h2` (после ручного применения промта v5.1 — получат статус `resolved`).

### H1 (accepted 2026-10-19T15:50:00Z)
**Название:** Автоматическое выполнение pending improvements (без запроса подтверждения)

**Кратко:** alg_in/alg_out шаги (verified_facts, citations, cross_refs, article.html re-render) должны выполняться автоматически в той же итерации. Scheduled tasks (SAO, backup) и riss для ревизии промта — НЕ автоматические.

**Файл:** [hypotheses/accepted/H1_automatic_pending_improvements.md](accepted/H1_automatic_pending_improvements.md)

**Применено:** v1.0-f.1 (auto-executed verified_facts +143, citations +32, cross_refs +57, article.html v1.0-f)

## Цикл обработки гипотезы (AI-39)

```
Получение предложения → Анализ → Проверка → Доработка → Оптимизация → Решение
   (pending)            (analysis) (testing)  (refine)    (optimize)   (accepted/rejected)
```

## Шаблон файла гипотезы (AI-S17)

```
/hypotheses/{status}/H{N}_{short_name}.md

# H{N}: {Краткое название}

## Исходная формулировка
{Текст предложения от пользователя}

## Анализ
{Проверка на противоречия с AI-1..48, SCHEMA-1..24, ARCHIVE-1..11, ARTICLE-1..6}

## Доработка
{Минимальная формулировка, без дублей}

## Оптимизация
{EXTEND/SIMPLIFY/DELETE/MERGE/ADD — выбор по SCHEMA-17}

## Решение
{accepted | rejected}
{Обоснование}
```

## Активные гипотезы

На текущий момент (v1.0-a) нет активных гипотез. Ожидание предложений от пользователя.

## Принципы принятия (AI-40, AI-41, AI-42)

1. **Проверка на противоречия** с существующими требованиями (AI-40)
2. **Проверка на избыточность** — дублирование существующих требований (AI-41)
3. **Оптимизация до внедрения** — минимальная формулировка, без дублей, без противоречий (AI-42)

## Связь с Meta-гипотезами (AI-N12)

Если пользователь многократно предлагает похожие гипотезы, ИИ может предложить обобщение (мета-гипотезу) и сохранить в `/hypotheses/accepted/Meta_H{N}.md` (с пометкой `meta=true`). Мета-гипотеза предлагается пользователю для ручного включения в промт — ИИ не модифицирует промт напрямую.


## Recovery (2026-10-20)

Ретроактивно созданные гипотезы для предыдущих запросов (через pipeline v2 recovery script):

| N | Status | Topic | Decision |
|---|---|---|---|
| H9 | accepted | Motoko/GitS hybrid analysis + 3 стратегии снабжения живой тк... | ACCEPTED |
| H10 | accepted | GRACE-класс ≠ T-800 (фабричные машины) | ACCEPTED |
| H11 | accepted | Создать полное инженерное досье на GRACE-спектр | ACCEPTED |
| H12 | accepted | Канон-исправление Vick/Carl + интеграция GRACE-моделей | ACCEPTED |
| H13 | accepted | Выполнить все следующие шаги (commit, merge, iterate, cross-... | ACCEPTED |
| H14 | accepted | Алгоритм обработки сообщений пользователя (4 шага: GitHub ac... | ACCEPTED |
| H15 | accepted | Исправление рассинхронизации GitHub и диалога + пустая папка... | ACCEPTED |
| H16 | accepted | Перечитать первый промт v5.0, восстановить соответствие, соз... | ACCEPTED |

*Recovery timestamp: 2026-10-20T03:41:00.815931+00:00*
| H17 | accepted | Motoko/GitS hybrid analysis + 3 стратегии снабжения живой тк... | ACCEPTED |
| H18 | accepted | GRACE-класс ≠ T-800 (фабричные машины) | ACCEPTED |
| H19 | accepted | Создать полное инженерное досье на GRACE-спектр | ACCEPTED |
| H20 | accepted | Канон-исправление Vick/Carl + интеграция GRACE-моделей | ACCEPTED |
| H21 | accepted | Выполнить все следующие шаги (commit, merge, iterate, cross-... | ACCEPTED |
| H22 | accepted | Алгоритм обработки сообщений пользователя (4 шага: GitHub ac... | ACCEPTED |
| H23 | accepted | Исправление рассинхронизации GitHub и диалога + пустая папка... | ACCEPTED |
| H24 | accepted | Перечитать первый промт v5.0, восстановить соответствие, соз... | ACCEPTED |

*Recovery timestamp: 2026-10-20T03:41:10.374404+00:00*
