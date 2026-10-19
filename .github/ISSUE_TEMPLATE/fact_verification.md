---
name: Fact Verification
about: Предложить новый факт для верификации и включения в архив
title: "[FACT] "
labels: ["fact-verification"]
assignees: []
---

## Модель

{ID модели из реестра, например T-800, HK-Aerial, Rev-9}

## Предлагаемый факт

{Текст факта для проверки и включения в /sources/verified_facts.json}

## Источник

- **URL:** {source_url}
- **Tier (1-5):** {canonical/academic/fan_wiki/news_review/forum}
- **Дата доступа:** YYYY-MM-DD

## Дополнительные источники (для confidence ≥ 0.8 требуется ≥2)

1. {source_url_2 — tier, date}
2. {source_url_3 — tier, date, опционально}

## Категория факта

- [ ] endoskeleton (материал, конструкция)
- [ ] power_source (батареи, питание)
- [ ] actuators (servos, motors)
- [ ] sensors (LiDAR, камеры, etc.)
- [ ] cpu (процессор, режимы)
- [ ] armament (оружие)
- [ ] covering (покрытие)
- [ ] relations (отношения с другими моделями)
- [ ] modern_analogue (современный аналог 2025-2026+)

## Confidence (предлагаемый)

- [ ] High (≥0.8) — ≥2 источника
- [ ] Medium (0.5-0.8) — 1 источник, needs verification
- [ ] Low (<0.5) — unverified, hypothesis

## Проверка идентичности (SCHEMA-12)

{Не нарушает ли факт идентичность модели? Не делает ли её ближе к другой канонической модели?}

## Связанные riss записи (если есть)

- RI-XXX: {краткое описание расхождения}

## Действия после принятия

- [ ] Добавить в `/sources/verified_facts.json` с новым ID F-XXX
- [ ] Обновить `archive/current/archive.json` (соответствующая модель)
- [ ] Перегенерировать `article/current/article.md` (если fact high_confidence)
- [ ] Если confidence ≥0.8 — V_SOURCES_MIN2 проверка
