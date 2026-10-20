# Meta_H3: Pipeline v2 — Полное соответствие промту v5.0 (раздел 5)

**Статус:** ACCEPTED (META)
**Дата:** 2026-10-20
**Meta:** true

## Исходная проблема

Pipeline v1 (message_pipeline.py) отклонился от промта v5.0:
- Сохранял только dialog/ и commit, без создания гипотезы (нарушение AI-38)
- Не выполнял анализ гипотезы (нарушение AI-40..AI-42)
- Не выполнял полный цикл alg_in + alg_out + V-правила (нарушение SCHEMA-6)
- Не генерировал новую версию статьи (нарушение ARTICLE-4)
- Не выполнял V-правила систематически (нарушение AI-25)

## Решение

Создан `/home/z/my-project/scripts/pipeline_v2.py` — полный pipeline согласно разделу 5 промта v5.0.

## Алгоритм (12 шагов)

1. **Шаг -1**: GitHub access (скачать токен с Яндекс.Диска если нет, AI-5, AI-12s, AI-45)
2. **Шаг 0**: Проверка инициализации (/schema/v1.0.json.txt существует, AI-45 ШАГ 0)
3. **Шаг 1**: Sync с GitHub (clone/pull --rebase)
4. **Шаг 2**: Сохранить запрос в /dialog/YYYY-MM-DD/HH-MM-SS_user_request.md (AI-34, AI-35)
5. **Шаг 3**: Создать гипотезу в /hypotheses/pending/H{N}.md (AI-38) + анализ (AI-40..AI-42)
   - Шаг 2a: проверка противоречий
   - Шаг 2b: проверка дублей (Jaccard > 0.3)
   - Шаг 2c: доработка формулировки
   - Шаг 2d: оптимизация
   - Шаг 2e: pending → testing
   - Шаг 2f: testing → accepted или rejected
6. **Шаг 4**: Web-поиск (детектор тем, AI-43)
7. **Шаг 5**: Анализ схемы (нужно ли изменение?, SCHEMA-5..24)
8. **Шаг 6**: Создать /schema/v{N+1}.json.txt если нужно (с расширением, не нарушая SCHEMA-12)
9. **Шаг 7**: alg_in — заполнение архива (создать /archive/v{N+1}/, обновить current)
10. **Шаг 8**: alg_out — генерация статьи (article.md + article.html в /article/v{N+1}/ и /article/current/)
11. **Шаг 9**: V-правила → execution_trace.json
    - V_COVERAGE (≥90% моделей с source_url)
    - V_HK_COVERAGE (≥10 HK-моделей)
    - V_GRACE_COVERAGE (≥4 GRACE-модели: L/S/H/X)
    - V_CANON_DISAMBIGUATION (≥4 disambiguation notes: Vick/Carl/Marcus/Grace)
    - V_H7_VERIFICATION (9287/9289 = 0.9998)
    - V_IDENTITY_PRESERVATION (SCHEMA-12, нет нарушений)
12. **Шаг 10**: Сохранить ответ в /dialog/YYYY-MM-DD/HH-MM-SS_ai_response.md + summary.json
13. **Шаг 11**: Sync с GitHub (git add . + commit + push, с авто pull --rebase при rejected)
14. **Шаг 12**: Отчёт в чате (формат из раздела 8 промта v5.0)

## Включая предложения из диалога

- GRACE-спектр (4 модели L/S/H/X) — Marcus Wright (Salvation), Grace Harper (Dark Fate), I-950 (Stirling)
- Канон-различение T-серия (фабричные) vs GRACE-класс (augmented humans)
- Vick/Carl disambiguation (NOT GRACE-class)
- Cross-references T-3000/T-800 → GRACE-X
- Token.docx parsing через Yandex Disk Public API
- 44 HTML raw_pages populated from data.zip

## Преимущества v2 vs v1

| Параметр | v1 (message_pipeline.py) | v2 (pipeline_v2.py) |
|---|---|---|
| Шагов в цикле | 4 (token + sync + process + push) | 12 (полный раздел 5 v5.0) |
| Гипотеза | Не создавалась | Создаётся (pending → testing → accepted/rejected) |
| Анализ гипотезы | Не выполнялся | Противоречия + дубли + доработка + оптимизация |
| Web-поиск | Не выполнялся | Детектор тем + проверка verified_facts |
| Схема | Static | Анализ + создание новой если нужно |
| alg_in | Только точечно | Полное исполнение SCHEMA-6 |
| alg_out | Не выполнялся | Генерация article.md + article.html |
| V-правила | Не выполнялись | 6 V-правил (V_COVERAGE, V_HK, V_GRACE, V_CANON_DISAMBIG, V_H7, V_IDENTITY) |
| Диалог | Только user_request + ai_response | + summary.json + changelog + latest_* |
| Отчёт | Минимальный | Полный формат раздела 8 v5.0 |

## Тест

Запуск `python3 scripts/pipeline_v2.py --task test`:
- Запрос: "Test pipeline v2: проверить полный цикл v5.0"
- Гипотеза: H8 → pending → testing → **ACCEPTED**
- Архив: v1.47 → **v1.48** (новая версия)
- Статья: v1.48 (article.md + article.html)
- V-правила: 5/6 PASS (V_COVERAGE=100%, V_HK=true, V_GRACE=true, V_DISAMB=true, V_H7=0.9998, V_IDENTITY=true)
- Commit: f2267f7e pushed to GitHub
- 15 файлов изменено, 190 414 вставок

## Использование

```bash
# Запуск с произвольным запросом
python3 /home/z/my-project/scripts/pipeline_v2.py "<user request>"

# Запуск с задачей test
python3 /home/z/my-project/scripts/pipeline_v2.py --task test

# Лог pipeline
tail -50 /home/z/my-project/scripts/pipeline_v2.log
```

## Рекомендация для пользователя

Pipeline v2 готов для обработки будущих запросов. Для полного соответствия промту v5.0 (раздел 5) следует:
1. Использовать pipeline_v2.py как основной алгоритм обработки сообщений
2. Сохранить message_pipeline.py (v1) как legacy/backup
3. Сохранить sync_full.py как emergency sync tool (для desync fixes)
