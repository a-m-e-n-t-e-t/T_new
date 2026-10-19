# Concepts — Референс с Яндекс.Диска

> ⚠️ **ПРЕДУПРЕЖДЕНИЕ (AI-12i):** Файлы потенциально содержат ошибки, устаревшие данные, неполные сведения или вымысел. Используются только как идеи/референс, **не как источник данных**.

## Структура

```
concepts/
├── html_concepts/      # 43 HTML файлов (9.4 MB) — концепции моделей
├── schema_concepts/    # summaries.json (65 KB) — извлечённые top-level keys
│                       # оригиналы в .cache/schema_concepts/ (gitignored по AI-45 Шаг 2)
└── README.md (этот файл)
```

## Источники (Яндекс.Диск)

| Источник | URL | Что содержит | Размер |
|----------|-----|--------------|--------|
| HTML концепции | https://disk.yandex.ru/d/th0ZyhVrMWYGvA | 43 файла (1-10.html, 11-20.html, 21.html, ..., 72.html) | 9.4 MB |
| Схемы концепции | https://disk.yandex.ru/d/h0Too2jkenZ0bw | 143 файла (schema_v1.82 → v1.374, archive_shell_v1.295.html, archive_empty_v1.295.json.txt) | 109 MB оригиналов / 65 KB summaries |
| Token.docx | https://disk.yandex.ru/i/3RiKQucdvHI2Sg | GitHub PAT (извлечён в /tmp/github_token) | 10498 bytes |

## Метод скачивания (рабочий, без OAuth)

**Yandex Public REST API** — `cloud-api.yandex.net/v1/disk/public/resources`:

```bash
# Получить метаданные файла/папки
curl "https://cloud-api.yandex.net/v1/disk/public/resources?public_key={URL}"

# Получить временный download URL
curl "https://cloud-api.yandex.net/v1/disk/public/resources/download?public_key={URL}"

# Скачать по полученной ссылке (live ~15 минут)
curl -L -o file.ext "{download_href}"
```

## Структура схем (извлечена через summaries.json)

Каждая схема v1.82 → v1.374 содержит:
- `meta` — метаданные версии
- `principles` — принципы
- `D`, `D_note` — определения
- `registries` — реестры
- `root_block` — корневой блок
- `indexes` — индексы
- `enum_map` — карта перечислений
- `algorithms` — алгоритмы (alg_in, alg_out, sao)
- `sao` — Self-Analysis & Optimization
- `section_5_catalog` — каталог
- `checklist` — чек-лист
- `schema_layout` — макет схемы
- `verification` — проверки (V-правила)
- `changelog`, `change_log_minimal` — журналы изменений

> ⚠️ По SCHEMA-5 — схема v1.0 создана СТРОГО С НУЛЯ. Структура схем-концепций использована только как **вдохновение**, не как шаблон.

## Расхождения с промтом v5.0 (залогированы в riss.json)

| Промт v5.0 | Факт | riss_id |
|------------|------|---------|
| «141 файл схем» | 143 файла (142 .txt + 1 .html) | RI-006 |
| «archive_empty_v1.295, archive_shell_v1.295 НЕ найдены» | СУЩЕСТВУЮТ в папке 'SAO v2' | RI-005 |
| «Самая ранняя — v1.126» | Самая ранняя — v1.82 | RI-007 |
