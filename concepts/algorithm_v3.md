# Algorithm v3.1 — Pipeline обработки сообщений пользователя

**Version:** 3.1 (renamed scripts)
**Last updated:** 2026-10-24
**Source of truth:** `scripts/pipeline.py` (главный оркестратор) + `scripts/pipeline_engine.py` (engine)

## Назначение

Алгоритм описывает полный цикл обработки одного сообщения пользователя — от получения запроса
до обновления GitHub репозитория. **Одна команда для запуска всего** — без ручного вызова
промежуточных скриптов.

## Что изменилось в v3.1 (от v3.0)

1. **Переименования скриптов:**
   - `process_message.py` → `pipeline.py` (теперь ОСНОВНОЙ вход)
   - `pipeline.py` (бывший pipeline_v3.py) → `pipeline_engine.py` (engine)
   - `v2/pipeline_v3.py` → удалён (дубликат pipeline_engine.py)

2. **Полный режим — по умолчанию:**
   - БЫЛО: `process_message.py --full` (флаг опциональный)
   - СТАЛО: `pipeline.py` (по умолчанию full; `--lite` для capture-only)

3. **Counter-based формат во ВСЕХ фазах:**
   - pipeline_engine.py Phase 1: `dialog/{date}/{NNN}.md` (было timestamp)
   - pipeline_engine.py Phase 10: обновляет тот же `NNN.md` (было отдельный `_ai_response.md`)
   - Резюме: `NNN_summary.json` (было `{timestamp}_summary.json`)

## Архитектура (v3.1)

```
USER MESSAGE → pipeline.py (главный оркестратор)
                    │
                    ├── Фаза 0: autosync_helper.py --status
                    │   └── Проверка drift (между latest_iteration и файлами)
                    │
                    ├── Фаза 1: capture_dialog_iteration.py --user --response
                    │   └── Запись итерации в dialog/{date}/{NNN}.md (counter-based)
                    │       + current/latest.md
                    │       + current/session_context.json
                    │
                    ├── Фаза 2: git add dialog/ && git commit && git push
                    │   └── Синхронизация capture с github.com/a-m-e-n-t-e-t/T.git
                    │
                    ├── Фаза 3: pipeline_engine.py "<user_text>" (ПО УМОЛЧАНИЮ ON)
                    │   └── Полный 11-фазный pipeline:
                    │       ├── Phase 0: GitHub sync (token, clone/pull)
                    │       ├── Phase 1: User proposal → hypothesis (AI-38)
                    │       │   └── Запись user_request в NNN.md (counter)
                    │       ├── Phase 2: Анализ гипотезы (AI-40..42)
                    │       ├── Phase 3: Web-поиск (источник истины)
                    │       ├── Phase 4: Schema → v{N+1} FIRST (если изменение нужно)
                    │       ├── Phase 5: Pipeline читает schema (source of truth at runtime)
                    │       ├── Phase 6: alg_in → заполнение архива
                    │       ├── Phase 7: Archive snapshot (v{N+1}/archive.json)
                    │       ├── Phase 8: V-rules (DYNAMIC from schema.verification_execution_map)
                    │       ├── Phase 9: alg_out → генерация статьи
                    │       ├── Phase 10: Dialog update + commit + push + README auto-update
                    │       │   └── AI Response записывается В ТОТ ЖЕ NNN.md (не новый файл!)
                    │       └── Phase 11: Отчёт в чате (раздел 8 v5.0)
                    │
                    └── Фаза 4: worklog.md update
                        └── Запись о выполненной итерации
```

## Использование (v3.1)

### Стандартный запуск (ПО УМОЛЧАНИЮ — полный режим)
```bash
python3 scripts/pipeline.py --user "запрос пользователя" --response "ответ ИИ"
```
Выполняет ВСЕ фазы 0-4 + полный pipeline engine (Phase 0-11).

### Лёгкий режим (только capture + git sync)
```bash
python3 scripts/pipeline.py --user "..." --response "..." --lite
```
Пропускает pipeline engine.

### Pre-response check (в НАЧАЛЕ ответа ИИ)
```bash
python3 scripts/pipeline.py --pre
```
Только drift check.

### Только статус
```bash
python3 scripts/pipeline.py --status
```

## Проверка перекрытия скриптов (overlap analysis)

### Какие файлы пишет каждый скрипт:

| Скрипт | Что пишет | Конфликт? |
|--------|-----------|-----------|
| `autosync_helper.py` | (только читает) | НЕТ |
| `capture_dialog_iteration.py` | `dialog/{date}/{NNN}.md`, `current/latest.md`, `current/session_context.json` | НЕТ (только capture) |
| `pipeline_engine.py` Phase 1 | `dialog/{date}/{NNN}.md` (то же имя!) | **ВОЗМОЖЕН** — см. ниже |
| `pipeline_engine.py` Phase 6 | `archive/v{N+1}/archive.json`, `archive/current/archive.json` | НЕТ (только archive) |
| `pipeline_engine.py` Phase 9 | `article/v{N+1}/article.md`, `article/current/article.md` | НЕТ (только article) |
| `pipeline_engine.py` Phase 10 | `dialog/{date}/{NNN}.md` (то же имя!), `current/latest.md`, `current/session_context.json`, `current/latest_summary.json` | **ВОЗМОЖЕН** — см. ниже |
| `git` | `.git/` | НЕТ |

### Разрешение конфликта между capture_dialog_iteration.py и pipeline_engine.py:

**Конфликт:** Оба пишут в `dialog/{date}/{NNN}.md` и `current/latest.md`.

**Решение (v3.1):**
- **Phase 1 оркестратора:** `capture_dialog_iteration.py` создаёт `{NNN}.md` с user_request + placeholder "(pending — will be filled by Phase 10)"
- **Phase 3 оркестратора:** `pipeline_engine.py` Phase 1 НЕ создаёт новый файл, а использует существующий `{NNN}.md` (поиск следующего NNN пропускается, если файл уже существует)
- **Phase 10 pipeline_engine.py:** обновляет существующий `{NNN}.md` — заменяет placeholder на реальный AI Response

**Результат:** Один файл `{NNN}.md` создаётся capture_dialog_iteration.py, обновляется pipeline_engine.py. Дублирования нет.

### Изменения на GitHub (по скриптам):

| Скрипт | Что коммитит | Когда |
|--------|--------------|-------|
| `pipeline.py` (orchestrator) | `dialog/` изменения (capture) | После Phase 2 |
| `pipeline_engine.py` | `archive/v{N+1}/`, `article/v{N+1}/`, `dialog/{date}/{NNN}.md` (update), `hypotheses/accepted/H{N}.md`, `schema/v{N}.json.txt` (if changed), `README.md` (auto-update), `CHANGELOG.md` | После Phase 10 |
| **ИТОГО:** 2 коммита на одну итерацию (capture + full pipeline) | | |

## Связи скриптов (v3.1)

### Главные скрипты
| Скрипт | Роль | Вызывает |
|--------|------|----------|
| `pipeline.py` | Главный оркестратор | `autosync_helper.py`, `capture_dialog_iteration.py`, `pipeline_engine.py` (по умолчанию), `git` |
| `autosync_helper.py` | Drift check | (только чтение) |
| `capture_dialog_iteration.py` | Capture итерации | `dialog/{date}/{NNN}.md`, `current/latest.md`, `current/session_context.json` |
| `pipeline_engine.py` | Engine полного pipeline | `git`, `urllib` (web), schema, archive, article, hypotheses, README |

### Legacy (не использовать)
| Скрипт | Статус |
|--------|--------|
| `v1/message_pipeline.py` | LEGACY v1 (4 шага) |
| `v2/pipeline_v2.py` | DEPRECATED v2 (12+1 шагов) |
| `v2/pipeline_v3.py` | УДАЛЁН (слит с pipeline_engine.py) |

## Контракт процесса (v3.1)

### Идемпотентность
- Повторный запуск `pipeline.py` с тем же `--user`/`--response` создаст ДУБЛИКАТ итерации
- Для предотвращения: пользователь должен передать уникальный `--user` каждый раз

### Атомарность
- Phase 1 (capture) → файл создан, но не на GitHub
- Phase 2 (git push capture) → итерация на GitHub
- Phase 3 (pipeline_engine) → archive/article/hypothesis обновлены
- Если Phase 3 упала: capture уже на GitHub, archive не обновлён
- Восстановление: перезапустить `pipeline_engine.py "<user_text>"` отдельно

### Прозрачность
- Каждый шаг логируется с timestamp UTC
- Worklog обновляется в Phase 4
- autosync_helper показывает drift

### Режимы запуска
1. **Full mode** (ПО УМОЛЧАНИЮ): Phase 0 + 1 + 2 + 3 (pipeline_engine) + 4
2. **Lite mode** (`--lite`): Phase 0 + 1 + 2 + 4 (без pipeline_engine)
3. **Status mode** (`--status`): только Phase 0
4. **Pre-response mode** (`--pre`): только Phase 0 (drift check)

## Связи с папками репозитория

```
/home/z/my-project/repo_structure/
├── scripts/
│   ├── pipeline.py                ← MAIN ENTRY POINT (orchestrator)
│   ├── pipeline_engine.py         ← ENGINE (полный 11-фазный pipeline)
│   ├── autosync_helper.py         ← DRIFT CHECK
│   ├── capture_dialog_iteration.py ← ITERATION CAPTURE
│   └── [другие вспомогательные скрипты]
├── dialog/
│   ├── {date}/{NNN}.md            ← ИТЕРАЦИИ (counter-based)
│   ├── current/latest.md          ← ПОСЛЕДНЯЯ ИТЕРАЦИЯ
│   ├── current/session_context.json ← СОСТОЯНИЕ СЧЁТЧИКА
│   └── CHANGELOG.md
├── principles/
├── concepts/
│   └── algorithm_v3.md            ← ЭТОТ ФАЙЛ (v3.1)
├── schema/
│   └── v2.0.2.json.txt            ← SCHEMA (source of truth)
├── archive/
│   └── current/archive.json       ← ДАННЫЕ (обновляется Phase 6)
├── article/
│   └── current/article.md         ← СТАТЬЯ (обновляется Phase 9)
└── worklog.md (in /home/z/my-project/)
```

## История версий

- **v1** (2026-10-19): `message_pipeline.py` — legacy (4 шага, deprecated)
- **v2** (2026-10-20): `pipeline_v2.py` — 12+1 шагов (deprecated)
- **v3.0** (2026-10-22): `pipeline_v3.py` + `process_message.py` orchestrator (schema-driven, 11 фаз)
- **v3.1** (2026-10-24): переименование — `pipeline.py` (orchestrator) + `pipeline_engine.py` (engine), full mode по умолчанию, counter-based во всех фазах
