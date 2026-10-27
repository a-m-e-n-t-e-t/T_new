---
date: 2026-10-27
iteration_number: 637
captured_at: 2026-10-27T08:17:26.034175+00:00
source: unified_pipeline
---

# Iteration #637

## User Request

name, manufacturer, first_appearance — identity (23 KB) verification_status — 3 unique, enum (5 KB) Остальные 8 subsystem полей (actuators, cpu, power_source, etc.) — как отдельное текстовое поле каноничный в каждой подсистеме у каждой модели - описывает только подсистему в фантастике

## AI Response

Выполнено v2.5.18: 8 subsystem полей из models объединены в ОДНО текстовое поле 'canon' внутри каждого subsystem_layout item в reg_sub_layout. Каноничный текст описывает только подсистему в фантастической вселенной. 162 reg_sub_layout records обновлены, 399 subsystem_layout items получили canon поле. Также добавлены identity поля (model_name, manufacturer, first_appearance, verification_status). Текст обрезан до 500 символов. Теперь models можно удалить — все нужные данные в reg_sub_layout. Commit 7800a08.
