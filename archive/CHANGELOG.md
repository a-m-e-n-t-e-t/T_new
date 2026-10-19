# Archive — CHANGELOG

## [v1.0-a] — 2026-10-19T12:30:00Z

### Добавлено
- `archive/current/archive.json` — версия 1.0-a
- `archive/v1.0-a/archive.json` — версионная копия
- **6 моделей** с web-верификацией:
  - `T-800` (category=humanoid, confidence=0.95, 3 sources, identity_preservation=PASSED)
  - `T-1000` (category=humanoid, confidence=0.55, low_confidence, 3 unverified fields with reason — ARCHIVE-11(c))
  - `T-1` (category=early_ground_unit, confidence=0.6, low_confidence)
  - `HK-Aerial` (category=aerial_hk, confidence=0.75, verified_partial)
  - `HK-Tank` (category=ground_hk, confidence=0.7, verified_partial)
  - `T-X` (category=hybrid, confidence=0.7, verified_partial, relations: hybrid_of T-900, hybrid_of T-1000)
  - `Rev-9` (category=alternative_manufacturer, manufacturer=Legion, confidence=0.7, verified_partial)

### Coverage
- Models count: 6 / 51 minimum (11.8%)
- HK-series coverage: 2 / 12 (16.7%)
- Categories covered: 6 / 9 (humanoid, early_ground_unit, aerial_hk, ground_hk, hybrid, alternative_manufacturer)

### Архитектура архива (по field_contract model_record)
Каждая модель содержит:
- `id`, `name`, `category`, `manufacturer`, `first_appearance` — обязательные идентификационные поля
- `endoskeleton` — материал/конструкция/скорость
- `power_source` — каноническое описание + modern_analogue
- `actuators`, `sensors`, `cpu` — компоненты с modern_analogue
- `covering`, `armament` — покрытие и оружие
- `relations[]` — отношения эволюции (SCHEMA-14: 6 типов)
- `modern_analogues[]` — современные аналоги 2025-2026+
- `identity_preservation_check` — SCHEMA-12 результат
- `confidence` — итоговая уверенность
- `sources[]` — источники с authority_tier
- `unverified_fields[]` — для low_confidence моделей (ARCHIVE-11(c) compliance)

### Compliance
- ✅ ARCHIVE-7: только web-верифицированные факты
- ✅ ARCHIVE-9: максимально подробная информация
- ✅ ARCHIVE-10: JSON формат
- ✅ ARCHIVE-11: минимум пустых полей (9 unverified с причиной — satisfies (c))
- ✅ SCHEMA-24: low_confidence модели отделены от фактов в статье

### План следующей итерации
- v1.0-b: T-70, T-600, T-700, T-710, T-720, T-799, T-808, T-810 (8 моделей)
- Ожидаемое покрытие после v1.0-b: 14/51 (27.5%)
