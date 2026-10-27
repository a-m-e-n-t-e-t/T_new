# Sources — Web-источник истины

> Согласно AI-12j — обязательная web-верификация. Web-источник — истина (AI-12k). Файлы-концепции — НЕ источник данных.

## Структура

```
sources/
├── verified_facts.json   # Web-верифицированные факты (claim, source_url, accessed_date, confidence, authority_tier)
├── citations.json         # Прямые цитаты из источников (для аудита)
├── cross_references.json  # Перекрёстные ссылки между моделями (relations)
├── raw_pages/             # Сырые HTML страницы (evidence, AI-29)
│   └── README.md
└── README.md (этот файл)
```

## Иерархия источников (AI-43)

При конфликте источников побеждает источник более высокого приоритета:

| Tier | Название | Примеры |
|------|----------|---------|
| 1 | canonical | James Cameron, Skydance Media, franchise owners |
| 2 | academic | Peer-reviewed журналы, конференции, Wikipedia |
| 3 | fan_wiki | terminator.fandom.com (с историей правок) |
| 4 | news_review | Киноновости, технические обзоры |
| 5 | forum | Reddit, Quora, форумы (низший приоритет) |

## Правила (AI-26 — AI-29)

- **AI-26:** Каждый факт имеет `source_url`, `accessed_date`, `confidence`
- **AI-27:** Для `confidence ≥ 0.8` — минимум **2 независимых источника**
- **AI-28:** Факты без источника → `unverified` → **НЕ включаются в статью**
- **AI-29:** Сырые HTML сохраняются в `/sources/raw_pages/` (evidence)

## Текущее состояние (v1.0-a)

- 18 верифицированных фактов
- 12 цитат (прямые выдержки)
- 8 перекрёстных ссылок (relations между моделями)
- Все факты с confidence ≥ 0.8 имеют ≥2 источника (AI-27 compliant)
