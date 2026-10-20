# IMP-1: Канон-исправление Vick/Carl attribution

**Статус:** APPLIED
**Дата:** 2026-10-20

## Проблема (v1)
Vick Chamberlain (T-888) и Carl (T-800) ошибочно причислены к GRACE-L canon в v1 досье.

## Исправление (v2)
- Vick = T-888 фабричная машина с выращенной живой тканевой оболочкой
- Carl = T-800 фабричная машина, жил как человек 20+ лет
- Оба — НЕ GRACE-class (не аугментированные люди)
- GRACE-L теперь помечен как extrapolation от Augment-concept (Dark Fate)

## Внедрено
- 4 disambiguation notes в archive.json
- Отношения `NOT_canon_for` (GRACE-L → T-888_VICK)
- Отношения `behavioral_analog_not_canon` (T-888 → GRACE-L)
- Удалены канон-источники для GRACE-L
