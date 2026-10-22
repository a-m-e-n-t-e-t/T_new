# Algorithm v3 — Pipeline обработки сообщений пользователя

**Version:** 3.0
**Last updated:** 2026-10-22
**Source of truth:** `scripts/process_message.py` (главный оркестратор) + `scripts/v2/pipeline_v3.py` (полный цикл)

## Назначение

Алгоритм описывает полный цикл обработки одного сообщения пользователя — от получения запроса до обновления GitHub репозитория. Главная цель — **одна команда для запуска всего**, без ручного вызова промежуточных скриптов.

## Архитектура

```
USER MESSAGE → process_message.py (главный оркестратор)
                    │
                    ├── Фаза 0: autosync_helper.py --status
                    │   └── Проверка drift между latest_iteration и реальными файлами
                    │
                    ├── Фаза 1: capture_dialog_iteration.py
                    │   └── Запись итерации в dialog/{date}/{NNN}.md
                    │       + Обновление current/latest.md
                    │       + Обновление current/session_context.json
                    │
                    ├── Фаза 2: git add dialog/ && git commit && git push origin main
                    │   └── Синхронизация с github.com/a-m-e-n-t-e-t/T.git
                    │
                    ├── Фаза 3: (опционально, если --full)
                    │   └── pipeline_v3.py "<user_text>"
                    │       ├── Фаза 0: GitHub sync (token, clone/pull)
                    │       ├── Фаза 1: Предложение → гипотеза (AI-38)
                    │       ├── Фаза 2: Анализ гипотезы (AI-40..42)
                    │       ├── Фаза 3: Web-поиск (источник истины)
                    │       ├── Фаза 4: Schema → v{N+1} FIRST
                    │       ├── Фаза 5: Pipeline читает schema (source of truth)
                    │       ├── Фаза 6: alg_in → заполнение архива
                    │       ├── Фаза 7: Archive (данные)
                    │       ├── Фаза 8: V-rules (DYNAMIC from schema)
                    │       ├── Фаза 9: alg_out → генерация статьи
                    │       ├── Фаза 10: Диалог + commit + push + README
                    │       └── Фаза 11: Отчёт в чате
                    │
                    └── Фаза 4: worklog.md update
                        └── Запись о выполненной итерации
```

## Использование

### Pre-response check (запускать В НАЧАЛЕ каждого ответа ИИ)
```bash
python3 scripts/process_message.py --pre
```
Проверяет drift между `dialog/*.md` файлами и `current/session_context.json`.
Если контекст опережает файлы (reverse drift) — значит, предыдущая итерация не была
записана в конце ответа. Логика восстановления недостающих — в разработке.

### Capture + sync (запускать В КОНЦЕ каждого ответа ИИ)
```bash
python3 scripts/process_message.py \
    --user "текст запроса пользователя" \
    --response "текст ответа ИИ"
```

### Полный цикл с pipeline v3 (capture + commit + push + полный 11-фазный pipeline)
```bash
python3 scripts/process_message.py \
    --user "..." \
    --response "..." \
    --full
```

### Только статус (без записи)
```bash
python3 scripts/process_message.py --status
```

## Протокол для ИИ агента (NEW 2026-10-22)

Каждый ответ ИИ должен следовать протоколу:

1. **НАЧАЛО ответа** — запустить pre-check:
   ```bash
   python3 scripts/process_message.py --pre
   ```
   Это проверит, не была ли пропущена прошлая итерация.

2. **ТЕЛО ответа** — собственно обработка запроса пользователя.

3. **КОНЕЦ ответа** — записать итерацию:
   ```bash
   python3 scripts/process_message.py \
       --user "..." \
       --response "..."
   ```
   Это автоматически:
   - Запишет итерацию в `dialog/{date}/{NNN}.md`
   - Обновит `current/latest.md` и `current/session_context.json`
   - Сделает `git add/commit/push` в GitHub

Это эмулирует hook «после ответа ИИ» без встроенной поддержки платформы.

## Связи скриптов

### Главные скрипты
| Скрипт | Роль | Вызывает |
|--------|------|----------|
| `process_message.py` | Главный оркестратор | `autosync_helper.py`, `capture_dialog_iteration.py`, `pipeline_v3.py` (опц.), `git` |
| `autosync_helper.py` | Проверка drift | `dialog/*.md`, `current/session_context.json` |
| `capture_dialog_iteration.py` | Запись итерации | `dialog/{date}/{NNN}.md`, `current/latest.md`, `current/session_context.json` |
| `pipeline_v3.py` | Полный 11-фазный цикл | `git`, `urllib`, web, schema, archive, article |

### Вспомогательные скрипты (для разовых задач)
| Скрипт | Назначение |
|--------|------------|
| `check_dialog_duplicates.py` | Проверка дублей по UUID и content_hash |
| `sync_dialog_from_worklog.py` | Реконструкция из worklog.md |
| `sync_real_conversation.py` | Синхронизация из HTML-чата |
| `migrate_dialog_to_counter.py` | Миграция на counter-based формат |
| `optimize_dialog_storage.py` | Оптимизация хранения |
| `update_principles.py` | Обновление principles/ |

### Версии pipeline
| Версия | Файл | Статус |
|--------|------|--------|
| v1 | `scripts/v1/message_pipeline.py` (986 строк) | LEGACY |
| v2 | `scripts/v2/pipeline_v2.py` (1687 строк) | DEPRECATED |
| v3 | `scripts/v2/pipeline_v3.py` (937 строк) | **CURRENT** (schema-driven) |

## Контракт процесса

### Идемпотентность
- Повторный запуск `process_message.py` с тем же `--user`/`--response` создаст ДУБЛИКАТ итерации
- Для предотвращения: пользователь должен передать уникальный `--user` текст каждый раз

### Атомарность
- Если Phase 1 (capture) прошла успешно, но Phase 2 (git) упала — итерация в файле, но не на GitHub
- Восстановление: `git add dialog/ && git commit && git push`

### Прозрачность
- Каждый шаг логируется с timestamp UTC
- Worklog обновляется в Phase 4
- autosync_helper показывает drift

### Режимы запуска
1. **Normal mode** (по умолчанию): Phase 0 + 1 + 2 + 4 (без pipeline v3)
2. **Full mode** (`--full`): Phase 0 + 1 + 2 + 3 + 4 (с pipeline v3)
3. **Status mode** (`--status`): только Phase 0

## Связи с папками репозитория

```
/home/z/my-project/repo_structure/
├── scripts/
│   ├── process_message.py          ← MAIN ENTRY POINT
│   ├── autosync_helper.py          ← DRIFT CHECK
│   ├── capture_dialog_iteration.py ← ITERATION CAPTURE
│   ├── check_dialog_duplicates.py  ← DEDUP CHECK
│   └── v2/pipeline_v3.py           ← FULL PIPELINE (v3)
├── dialog/
│   ├── {date}/{NNN}.md             ← ХРАНИЛИЩЕ ИТЕРАЦИЙ
│   ├── current/latest.md           ← ПОСЛЕДНЯЯ ИТЕРАЦИЯ
│   ├── current/session_context.json ← СОСТОЯНИЕ СЧЁТЧИКА
│   └── CHANGELOG.md                ← ИСТОРИЯ ИЗМЕНЕНИЙ
├── principles/
│   └── current/principles.md       ← ПРИНЦИПЫ (40 принципов)
├── concepts/
│   ├── algorithm_v3.md            ← ЭТОТ ФАЙЛ
│   └── prompt_v5.0.md             ← IMMUTABLE INITIAL CONCEPT
├── schema/
│   └── v1.0.json.txt              ← SCHEMA (SOURCE OF TRUTH для v3)
├── archive/
│   └── current/archive.json       ← ДАННЫЕ (обновляется pipeline_v3 Phase 6)
├── article/
│   └── current/article.md         ← СТАТЬЯ (обновляется pipeline_v3 Phase 9)
├── worklog.md (in /home/z/my-project/) ← ОБЩИЙ ЛОГ
└── REPOSITORY_RELATIONSHIPS.md    ← СВЯЗИ ПАПОК (обновляется отдельно)
```

## Будущие улучшения

1. **Авто-вызов после каждого ответа** — требуется hook в платформе Z.ai (пока недоступно)
2. **Cron job** — запуск `autosync_helper --check` каждые 5 минут для обнаружения drift
3. **Webhook** — на push события GitHub для авто-обновления worklog
4. **MCP integration** — Model Context Protocol для связи с IDE

## История версий

- **v1** (2026-10-19): `message_pipeline.py` — legacy pipeline (986 строк, deprecated)
- **v2** (2026-10-20): `pipeline_v2.py` — 12+1 шагов v5.0 (1687 строк, deprecated)
- **v3** (2026-10-22): `pipeline_v3.py` — schema-driven, 11 фаз (937 строк, CURRENT)
- **process_message.py** (2026-10-22): thin wrapper/orchestrator — единая точка входа
