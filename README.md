# Skynet Archive Manager v5.0

> Автономный AI-управляемый репозиторий канонических моделей машин Скайнет (Terminator franchise) и их современных функциональных аналогов на 2025-2026+.

[![Status](https://img.shields.io/badge/status-active-green)]()
[![Schema](https://img.shields.io/badge/schema-v1.0-blue)]()
[![Coverage](https://img.shields.io/badge/models-14%2F51-yellow)]()
[![Compliance](https://img.shields.io/badge/compliance-100%25-brightgreen)]()

## Миссия

Создать наиболее близкие функционально (или более совершенные) аналоги моделей машин Скайнет, используя современные технологии 2025-2026+. Канон включает:
- **37 гуманоидных T-серии** (T-1, T-70, T-600...T-5000, I-950)
- **12 не-гуманоидных HK-серии** (HK-Aerial, HK-Tank, HK-Drone, Hydrobot, Serpent, Spider tank, Mototerminator, Harvester, Aerostat, Mini-Hunter, Rimbot, T-7T)
- **2 Rev-серии от Legion** (Rev-7, Rev-9)
- **+ расширяемо** web-верифицируемыми моделями

**Минимум канона: ≥51 модель** (по AI-46 / SCHEMA-22).

## Критерии близости (с приоритетами)

| # | Критерий | Приоритет |
|---|----------|-----------|
| 1 | Функциональное подобие | 🥇 Наивысший |
| 2 | Технологическое подобие | 🥈 Высокий |
| 3 | Превосходство (там, где modern > canon) | 🥉 Средний |
| 4 | Внешнее/визуальное подобие | Опциональный |

## Структура репозитория

```
.
├── schema/                          # Алгоритм-схема (исполняемая инструкция)
│   ├── v1.0.json.txt                # Текущая версия (создана с нуля, SCHEMA-5)
│   └── CHANGELOG.md
├── archive/                         # Архив = исполнение алгоритма
│   ├── current/archive.json         # Текущая версия (v1.0-a)
│   ├── v1.0-a/archive.json          # Первая подитерация
│   └── CHANGELOG.md
├── article/                         # Статья = рендеринг архива
│   ├── current/article.md           # Текущая версия
│   ├── v1.0-a/article.md            # Первая подитерация
│   └── CHANGELOG.md
├── sources/                         # Web-источник истины
│   ├── verified_facts.json          # Факты с source_url, accessed_date, confidence
│   ├── raw_pages/                   # Сырые HTML (evidence)
│   ├── citations.json
│   ├── cross_references.json
│   └── README.md
├── dialog/                          # Сохранённый диалог (AI-34)
│   ├── YYYY-MM-DD/
│   │   ├── HH-MM-SS_user_request.md
│   │   ├── HH-MM-SS_ai_response.md
│   │   └── HH-MM-SS_summary.json
│   └── CHANGELOG.md
├── hypotheses/                     # Предложения пользователя (AI-38)
│   ├── {pending,testing,accepted,rejected}/
│   ├── INDEX.md
│   └── CHANGELOG.md
├── concepts/                        # Концепции с Яндекс.Диска (РЕФЕРЕНС, НЕ ИСТИНА)
│   ├── html_concepts/               # 43 HTML файлов (9.4 MB)
│   ├── schema_concepts/             # summaries.json (65 KB) — оригиналы в .cache/
│   └── README.md
├── improvements/{pending,applied,rejected}/
├── execution_trace.json             # Трассировка (ISO-8601 UTC+0, AI-47)
├── riss.json                        # Reality Issues (расхождения файл↔web)
├── .github/ISSUE_TEMPLATE/          # 3 шаблона
├── .gitignore
├── .env.example                     # Шаблон секретов (без значений)
├── README.md
└── CHANGELOG.md
```

## Принципы (SCHEMA-1 — SCHEMA-24, AI-1 — AI-48)

- **SCHEMA FIRST**: схема (алгоритм) → архив (исполнение) → статья (рендеринг)
- **Web-верификация обязательна** (AI-12j); ≥2 источника для confidence ≥ 0.8 (AI-27)
- **Identity Preservation** (SCHEMA-12): улучшения не разрушают канонический профиль
- **Models Full Coverage** (SCHEMA-20): цикл для КАЖДОЙ модели без пропусков
- **Запрет запросов уточнений** (AI-46): все параметры по умолчанию
- **Протокол запуска** (AI-45): работа начинается НЕМЕДЛЕННО при любом запросе
- **ISO-8601 UTC+0 timestamps** (AI-47)
- **Резервное копирование еженедельно** (AI-44) — на Яндекс.Диск если есть OAuth, иначе локально

## Современные технологии-аналоги (2025-2026+)

- **Hardware:** Boston Dynamics Atlas Electric (1.9m, 90kg, 56 DoF, 4h battery, IP67), Tesla Optimus Gen 3, Figure 03, Unitree H1, MIT Cheetah
- **Батареи:** Lyten Li-S (600 Wh/kg), QuantumScape solid-state (800-1000 Wh/L)
- **Электроника:** SiC MOSFET, CNT-FET, memristor RRAM, photonic computing, hermetic packaging
- **Сенсоры:** LiDAR, RGB-D, event cameras, neuromorphic (BrainChip Akida), tactile skin
- **AI:** foundation models + edge AI, liquid neural networks (MIT CSAIL)

## Концепции (Яндекс.Диск) — РЕФЕРЕНС, НЕ ИСТИНА

Согласно AI-12i — файлы потенциально содержат ошибки, устаревшие данные. Используются только как идеи/вдохновение для создания схемы v1.0 с нуля (SCHEMA-5).

- `Token.docx`: https://disk.yandex.ru/i/3RiKQucdvHI2Sg — PAT успешно извлечён 2026-10-19 (93 символа, github_pat_, mode 600)
- HTML концепции: https://disk.yandex.ru/d/th0ZyhVrMWYGvA — **43 файла, 9.4 MB**, все скачаны
- Схемы концепции: https://disk.yandex.ru/d/h0Too2jkenZ0bw — **143 файла, 109 MB** (оригиналы в `.cache/schema_concepts/`, в репозитории только `summaries.json`)

## Текущая итерация

- **v1.0-b** (2026-10-19): 14 моделей (добавлены T-70, T-600, T-700, T-710, T-720, T-799, T-808, T-810), coverage 27.5%, complexity_score=47 (без изменений схемы)
- **Прогресс:** v1.0-a (6) → v1.0-b (14) → v1.0-c (22, план) → ... → v1.0-f (51, цель)
- **Полная эволюционная цепочка T-серии:** T-70 (proto) → T-600 (rubber skin) → T-700 (living tissue, necrotizing) → T-800 (hyper-alloy + constant HUD)
- **riss entries**: 8 (RI-008 добавлен: filename_meta_version_mismatch)
- **Источники:** 35 верифицированных фактов, 20 цитат, 18 перекрёстных ссылок

## Лицензия

PRIVATE — доступ только у `a-m-e-n-t-e-t`. Согласно AI-1 (PRIVATE весь цикл), AI-2 (GitHub Pages OFF), AI-3 (без публичных форков/релизов).

---

*Skynet Archive Manager v5.0 — выполнено по протоколу AI-45 (немедленный запуск) и AI-46 (без запросов уточнений).*
