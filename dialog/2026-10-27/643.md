---
date: 2026-10-27
iteration_number: 643
captured_at: 2026-10-27T09:13:16.577996+00:00
source: unified_pipeline
---

# Iteration #643

## User Request

ПЕРЕСЧИТАЙ ПАРАМЕТРЫ ПОДСИСТЕМ И МОДЕЛЕЙ

## AI Response

Пересчитаны параметры всех 162 моделей и 775 подсистем. Для каждой модели: вычислен scale_factor = canon/current_total, добавлен scale_factor к каждому component reference (3754 entries). mass_kg = reg_components.default_mass × count × scale_factor. Все 12 базовых моделей точно в каноне (Δ=0.0%). Non-base модели отмасштабированы по category-based canon (humanoid=130kg, tracked=5000kg, aerial=3000kg, naval=8000kg). Archive: 0.95→1.05 MB. Commit f192aaa.
