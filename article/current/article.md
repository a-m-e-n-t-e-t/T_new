# Skynet Archive — Инженерное досье v2.12

**Дата генерации:** 2026-10-26  
**Версия архива:** v2.12  
**Schema:** 2.0.2 (21 реестр)  
**Pipeline:** v3.1 (pipeline.py + pipeline_engine.py)

---

## 1. Обзор архива

Skynet Archive — это структурированная база данных, описывающая 167 моделей из вселенной Terminator с инженерной точки зрения. Архив построен на основе канона (фильмы, игры, wiki) и веб-верифицированных данных о реальных технологиях.

### Метрики

| Метрика | Значение |
|---|---|
| Реестров | 21 |
| Моделей | 167 |
| Компонентов в каталоге | 336 |
| Материалов | 137 |
| Технологий | 205 |
| Типов подсистем | 13 |
| Экземпляров подсистем (per-model) | 1,550 |
| Вариантов качественных компонентов | 6,450 |
| Всего ссылок на компоненты | 13,775 |
| Pipeline скриптов | 102 |

---

## 2. Иерархия данных

Архив использует 3-уровневую иерархию:

```
models (167)
  → subsystem_refs → subsystems[] (1,550 per-model instances)
    → quantitative_components → reg_components[] (336 catalog)
    → qualitative_components → reg_sub_layout[] (6,450 variants)
      → reg_components[] (FK lookup)
```

### Принцип нормализации
- **reg_subsystem_types** — лёгкий справочник (13 типов: id, name, lifetime, manufacturing)
- **subsystems[]** — per-model экземпляры (каждая модель имеет свой набор)
- **reg_components[]** — каталог уникальных компонентов (336 типов)
- **reg_sub_layout[]** — per-(model, component) варианты масштабирования
- **materials[]** — каталог материалов (137 записей с плотностью)
- **technologies[]** — каталог технологий (205 записей)

---

## 3. Модели по категориям

| Категория | Кол-во | Описание |
|---|---|---|
| гуманоидный | 51 | T-800, T-1000, T-600, T-700, T-850, Rev-9, T-X |
| прочее | 44 | Оружия (M-25, R95, V96), спец. единицы (ARTIE, Seeker) |
| наземный_HK | 34 | HK-Tank, Harvester, Spider_tank, Mototerminator |
| воздушный_HK | 17 | HK-Aerial, Aerostat, Mini-Hunter, FK, HK-Jet |
| ранняя_наземная_единица | 7 | T-1, T-20, T-90, T-200, T-300, T-400, T-500 |
| трансформированный | 6 | T-3000, T-5000, GRACE-L/S/H/X |
| водный_HK | 4 | Hydrobot, Serpent, HK-Hydrofoil, Sea_Scorpion |
| альтернативный_производитель | 3 | Rev-9, Rev-7, John_Henry |
| гибрид | 1 | T-X (Terminatrix) |

### Массы моделей (примеры)

| Модель | Категория | Масса | Компонентов | Подсистем |
|---|---|---|---|---|
| T-800 | гуманоидный | 126.4 кг | 435 | 12 |
| T-1000 | гуманоидный | 126.4 кг | 435 | 12 |
| HK-Tank | наземный_HK | 80,108 кг | 401 | 11 |
| T-1 | ранняя_наземная | 1,616 кг | 251 | 11 |
| M-25 (плазма-винтовка) | прочее | 11.4 кг | 1 | 1 |

---

## 4. Подсистемы (13 типов)

| ID | Подсистема | Категория | Экз. | Комп. | Срок жизни |
|---|---|---|---|---|---|
| sub001 | Endoskeleton (Каркас) | structural | 129 | 40 | 120+ лет |
| sub002 | Power Source RTG | power | 129 | 18 | 88 лет (Pu-238) |
| sub003 | Armor (Броня) | protection | 129 | 11 | 100+ лет |
| sub004 | CPU/SoC | computing | 129 | 13 | 30+ лет |
| sub005 | Actuators (Приводы) | motion | 129 | 82 | 14-30 лет |
| sub006 | Sensors (Сенсоры) | perception | 129 | 23 | 30+ лет |
| sub007 | Weapons (Оружие) | armament | 167 | 30 | 50+ лет |
| sub008 | Buffer (Накопитель) | storage | 167 | 6 | 10-30 лет |
| sub009 | Cooling (Охлаждение) | thermal | 129 | 13 | 14-30 лет |
| sub010 | Synthetic Skin | covering | 55 | 8 | 20-50+ лет |
| sub011 | Electronics | control | 129 | 15 | 50+ лет |
| sub012 | Radiation Shielding | protection | 0 | 0 | 100+ лет |
| sub013 | Interconnect | interconnect | 129 | 9 | 30+ лет |

### Компоненты Buffer (sub008)

| Компонент | Масса | Назначение |
|---|---|---|
| m_rgo_supercaps (comp048) | 4× 0.4 = 1.6 кг | M-rGO суперконденсаторы, 500Wh пик |
| m_rgo_supercapacitor_500wh (comp149) | 1.0 кг | GRACE-версия суперкапов |
| solid_state_battery (comp3002) | 2.5 кг | Li-metal LLZO 500Wh резерв |
| dc_dc_converter (comp3003) | 0.8 кг | 600V↔48V/12V, КПД 98% |
| power_management_ic (comp3004) | 0.05 кг | Контроллер заряда/разряда |
| energy_bus_bar (comp3005) | 0.5 кг | Cu шина 600V DC, 200A |
| **Итого** | **6.45 кг** | |

---

## 5. Масштабирование качественных компонентов

Качественные компоненты (анатомические части: skull, femur, tibia, и т.д.) масштабируются per-model через **reg_sub_layout**:

```
variant.scale_factor = 0.733  (для T-1000, меньше чем T-800)
variant.count_override = 14   (T-800: 14 joints вместо default 12)
variant.derived_mass_kg = 1.539  (вычислено: default_mass × count × sf)
variant.derived_dims_mm = "Ø40×30mm → Ø37×28mm (scaled ×0.73)"
```

### Статистика масштабирования

| Метрика | Значение |
|---|---|
| Всего вариантов | 6,450 |
| С масштабированием (sf ≠ 1.0) | 967 (15%) |
| Без масштабирования (sf = 1.0) | 5,483 (85%) |
| С count_override | 397 (6.2%) |
| derived_mass_kg вычислен | 6,321/6,450 (98%) |
| derived_dims_mm заполнен | 6,450/6,450 (100%) |
| FK валидны (variant_ref → reg_sub_layout) | 6,450/6,450 (100%) |

### Пример: ball_socket_joints (comp009) по моделям

| Модель | scale_factor | count | derived_mass_kg |
|---|---|---|---|
| T-800 (baseline) | 1.0 | 14 | 2.100 кг |
| T-1000 (компактнее) | 0.733 | 14 | 1.539 кг |
| T-70 (крупнее) | 1.279 | 14 | 2.687 кг |

---

## 6. Иерархия: модели → подсистемы → компоненты

### Новый формат (per-model instances)

```
models[T-800]
  .subsystem_refs = [
    {subsystem_instance_id: "sub_T-800_001", count: 1, role: "chassis"},
    {subsystem_instance_id: "sub_T-800_002", count: 1, role: "power_source"},
    ...
    {subsystem_instance_id: "sub_T-800_008", count: 1, role: "buffer"},
  ]
  
subsystems[sub_T-800_001]
  .identity = {id, model_id: "T-800", subsystem_type_id: "sub001"}
  .quantitative_components = [
    {component_id: "comp014", count: 1, mass_kg_total: 1.5},
    {component_id: "comp016", count: 1, mass_kg_total: 2.0},
    {component_id: "comp210", count: 48, mass_kg_total: 0.96},
  ]
  .qualitative_components = [
    {component_id: "comp009", count: 14, variant_ref: "var_T-800_001_comp009"},
    {component_id: "comp010", count: 2, variant_ref: "var_T-800_001_comp010"},
  ]
  
reg_sub_layout[var_T-800_001_comp009]
  .identity = {model_id: "T-800", subsystem_type_id: "sub001", component_id: "comp009"}
  .variant = {scale_factor: 1.0, count_actual: 14, derived_mass_kg: 2.1}
```

### Тип справочника (reg_subsystem_types)

```json
{
  "identity": {"id": "sub001", "name": "Endoskeleton", "category": "structural"},
  "reference": {
    "lifetime_years": "120+ (Ti-6Al-4V structural)",
    "manufacturing_process": "Ta-10W SLM (T-900-class)"
  },
  "note": "..."
}
```

---

## 7. Компоненты для non-humanoid категорий

Архив содержит **category-specific** компоненты для non-humanoid моделей:

| Категория | Компонентов | Примеры |
|---|---|---|
| наземный_HK | 21 | tank_hull (25т), turret (15т), track_links (160×50кг), gas_turbine_engine (1.5т), main_gun_150mm (3т) |
| воздушный_HK | 17 | fuselage (2т), wings, jet_engine (2×1т), control_surfaces, landing_gear, autocannon |
| водный_HK | 11 | ship_hull (20т), marine_diesel (2×5т), marine_propellers, sonar_array, naval_gun (5т) |
| ранняя_наземная | 12 | early_tank_hull (300кг), early_diesel_engine, early_track_links, optical_periscope |

---

## 8. Материалы

137 материалов с плотностями, верифицированными через вебпоиск:

| Материал | Плотность (кг/м³) | Источник |
|---|---|---|
| Ti-6Al-4V | 4,430 | Wikipedia |
| RHA steel | 7,850 | Wikipedia |
| Chobham composite | 7,700 | Engineering ref |
| Depleted uranium mesh | 19,050 | Wikipedia: Depleted uranium |
| ERA explosive (Comp B) | 1,650 | Wikipedia: Composition B |
| Al 7075-T6 | 2,700 | Wikipedia |
| DH36 marine steel | 7,850 | ASTM |
| Inconel 718 | 8,220 | Special Metals |
| GaN (Gallium nitride) | 6,150 | Wikipedia |
| CMSX-4 (Ni superalloy) | 8,700 | Cannon Muskegon |

---

## 9. Технологии

205 технологий с описаниями и first_seen_in:

| Технология | Категория | First seen |
|---|---|---|
| gas_turbine_engine | propulsion | HK-Tank |
| turbofan_jet_engine | propulsion | HK-Воздушный |
| chobham_armor | armor | HK-Tank |
| AESA radar | sensors | HK-Воздушный |
| sonar_array | sensors | Hydrobot |
| Am-241 RTG | power | T-800 |
| McKibben PAM manufacturing | motion | T-800 |
| VHP Ti-MMC | armor | T-800 |
| SOT-MRAM | computing | T-800 |
| TMR flip-flops | computing | T-800 |

---

## 10. FK целостность

| FK | Валидных | Broken |
|---|---|---|
| model.subsystem_refs → subsystems[] | 1,550 | 0 |
| subsystems[].subsystem_type_id → reg_subsystem_types[] | 1,550 | 0 |
| subsystems[].quantitative_components[].component_id → reg_components[] | 7,325 | 0 |
| subsystems[].qualitative_components[].variant_ref → reg_sub_layout[] | 6,450 | 0 |
| reg_sub_layout[].component_id → reg_components[] | 6,450 | 0 |
| reg_components[].material_ids → materials[] | 336 refs | 0 |

**Все FK проверки: 0 broken** ✅

---

## 11. Вывод

Архив Skynet Archive v2.12 — это полностью нормализованная база данных с:
- **21 реестром** (схема синхронизирована)
- **167 моделей** (9 категорий)
- **1,550 per-model экземпляров** подсистем
- **336 компонентов** в каталоге (включая category-specific для non-humanoid)
- **6,450 вариантов масштабирования** (15% с фактическим масштабированием)
- **137 материалов** и **205 технологий** (все с веб-верифицированными данными)
- **0 broken FK** (все ссылки валидны)
- **Pipeline v3.1** (pipeline.py — оркестратор + pipeline_engine.py — 11-фазный engine)

Архив доступен на GitHub: https://github.com/a-m-e-n-t-e-t/T
