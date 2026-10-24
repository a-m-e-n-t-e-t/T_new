# Hypothesis H7: Per-Parameter Verification

**Status:** ACCEPTED
**Date:** 2026-10-19T23:30:00+08:00
**Proposed by:** User

## Hypothesis

Каждый параметр модели должен иметь параметр `verification` со ссылкой на источник.

## Rationale

Traceability — каждый data point в архиве должен быть traceable к своему источнику.

## Implementation

Добавлено поле `verification` к каждому параметру каждой модели (158 моделей).

## Parameter Source Mapping

| Parameter | Source | Authority | Confidence |
|-----------|--------|-----------|------------|
| endoskeleton | Fandom + samaterials.com | 2 | 0.9 |
| power_source | Wikipedia + Alice v10.1 | 1 | 0.95 |
| armor | Wikipedia (B4C) | 1 | 0.95 |
| cpu | gaisler.com + brainchip.com | 1 | 0.95 |
| actuators | srl.ethz.ch + IEEE | 1 | 0.95 |
| sensors | qinetiq.com | 2 | 0.9 |
| armament | Fandom + Wikipedia | 2 | 0.95 |
| estimated_cost | Alice v10.1 breakdown | 5 | 0.8 |
| first_appearance | Fandom canonical | 2 | 0.9 |

## Applied to: 158 models, 14 parameter types
