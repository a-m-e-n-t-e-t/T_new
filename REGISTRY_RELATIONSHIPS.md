# Skynet Archive — Registry Relationships Map

**Версия:** v1.15 (schema v1.9.0)
**Дата:** 2026-10-21
**Цель:** Полная карта FK-ссылок между всеми реестрами архива

## 📊 Обзор реестров (24 total)

| Реестр | Записей | Тип | Назначение |
|---|---|---|---|
| **models** | 162 | Catalog | Все Skynet модели (T-800, HK-Aerial, GRACE-L, и т.д.) |
| **reg_sub_layout** | 167 | Per-model | По одной записи на модель с subsystem_layout[] |
| **reg_components** | 181 | Catalog | Каталог уникальных компонентов |
| **reg_materials** | 98 | Catalog | Каталог материалов |
| **reg_technologies** | 160 | Catalog | Каталог технологий |
| **reg_ali** | 14 | Auxiliary | Orphan model resolutions (aliases/variants/weapon systems) |
| **reg_ext** | 316 | Auxiliary | External sources + tan_to_fk backup |
| **reg_rti** | 423 | Auxiliary | Removed Issues per model (RISS) |
| **reg_vrd** | 30 | Auxiliary | Verification verdicts per model |
| **reg_cfb** | 158 | Auxiliary | Common field blocks per model |
| **reg_dgp** | 174 | Auxiliary | Degradation profiles per model |
| **reg_vrf** | 3 | Auxiliary | Verification summary |
| **reg_err** | 12 | Auxiliary | Documented errors (E1-E12 + historical) |
| **reg_mta, reg_ver, reg_mlg, reg_num, reg_typ** | 0 | Auxiliary | Empty registries (defined in schema) |
| **subsystems** | 12 | Reference | Subsystem types (chassis/armor/cpu/etc.) |
| **sources** | 107 | Reference | Source URLs and authority tiers |
| **model_relations** | 71 | Reference | Cross-model relations (successor/variation/hybrid) |
| **tech_analogues** | 158 | **DEPRECATED** | Old per-model tech analogues — superseded by FK chain |
| **sao_iterations** | 51 | Audit | SAO iteration history |
| **errors** | 12 | Audit | Same as reg_err (duplicate registry) |

---

## 🗺️ Mermaid-диаграмма связей

```mermaid
graph TD
    %% Main FK chain (Variant C normalization)
    Models[models<br/>162 records<br/>T-800/HK-Aerial/GRACE-L] -->|model_id 1:1| SubLayout[reg_sub_layout<br/>167 records<br/>per-model layout]
    SubLayout -->|contains embedded| SubsystemLayout[subsystem_layout<br/>9-10 subsystems per model]
    SubsystemLayout -->|contains embedded| Components[components[]<br/>1-31 per subsystem<br/>component_id FK]
    Components -->|component_id N:1| RegComponents[reg_components<br/>181 records<br/>unique catalog]
    RegComponents -->|material_id N:1| RegMaterials[reg_materials<br/>98 records]
    RegComponents -->|technology_id N:1| RegTechnologies[reg_technologies<br/>160 records]
    
    %% Migration artifacts (embedded in sub_layout)
    SubLayout -.->|matched_technologies_from_tan[]| RegTechnologies
    SubLayout -.->|matched_materials_from_tan[]| RegMaterials
    SubLayout -.->|descriptive_notes[]| Notes[canon-to-modern<br/>descriptive notes]
    
    %% Orphan resolutions
    RegAli[reg_ali<br/>14 orphan resolutions] -->|canonical_model_id| Models
    RegAli -->|weapon_tech_id| RegTechnologies
    
    %% Auxiliary per-model tables
    RegRti[reg_rti<br/>423 removed issues] -->|model_id| Models
    RegVrd[reg_vrd<br/>30 verdicts] -->|model_id| Models
    RegExt[reg_ext<br/>316 sources/backup] -->|model_id| Models
    RegCfb[reg_cfb<br/>158 field blocks] -->|model_id| Models
    RegDgp[reg_dgp<br/>174 degradation] -->|model_id| Models
    
    %% Deprecated
    TechAnalogues[tech_analogues<br/>158 DEPRECATED<br/>preserved for audit] -.->|model_id| Models
    TechAnalogues -.->|backup in| RegExt
    
    %% Style
    classDef catalog fill:#e1f5e1,stroke:#2d7d2d,stroke-width:2px
    classDef perModel fill:#fff4e1,stroke:#cc8400,stroke-width:2px
    classDef auxiliary fill:#e1f0ff,stroke:#0066cc,stroke-width:1px
    classDef deprecated fill:#ffe1e1,stroke:#cc0000,stroke-width:1px,stroke-dasharray:5
    
    class Models,RegComponents,RegMaterials,RegTechnologies catalog
    class SubLayout,SubsystemLayout,Components perModel
    class RegAli,RegRti,RegVrd,RegExt,RegCfb,RegDgp auxiliary
    class TechAnalogues deprecated
```

---

## 🔗 Основной FK-путь (Variant C normalization)

```
models[T-800]
    │
    │ model_id FK (1:1)
    ↓
reg_sub_layout[lay_T-800]
    │
    │ .subsystem_layout[] (embedded array, 10 elements for T-800)
    ↓
subsystem_layout[0] = {subsystem: "chassis", mass_kg: 33.3, ...}
    │
    │ .components[] (embedded array, 11 components for chassis)
    ↓
components[0] = {component_id: "comp021", name: "spine", count: 7, scale_factor: 1.0}
    │
    │ component_id FK (N:1 — many models can use same component)
    ↓
reg_components[comp021] = {
    name: "spine",
    subsystem_type: "chassis",
    default_dims_mm: "Ø40×30mm vertebrae",
    default_mass_kg_each: 0.5,
    material_id: "mat029",      ← FK to reg_materials
    technology_id: None,        ← chassis components don't have tech
    reality_status: "MODERN_ANALOGUE",
    usage_status: "in_use",
    parameters_complete: true,
    fk_complete: false          ← no technology_id (chassis anatomical)
}
    │
    │ material_id FK (N:1)
    ↓
reg_materials[mat029] = {
    name: "Ti-6Al-4V+3%Ta",
    category: "titanium_alloy",
    density_kg_m3: 4430,
    vickers_gpa: 350,
    melting_point_c: 1660,
    reality_status: "REAL"
}
```

---

## 📋 Реальные примеры FK-цепочек из архива

### Пример 1: T-800 → chassis → spine → Ti-6Al-4V+3%Ta

| Level | Реестр | Запись | Поле |
|---|---|---|---|
| 1 | models | `T-800` | id |
| 2 | reg_sub_layout | `lay_T-800` | model_id="T-800" |
| 3 | subsystem_layout[0] | chassis subsystem | subsystem="chassis" |
| 4 | components[0] | spine component | component_id="comp021" |
| 5 | reg_components | comp021 spine | material_id="mat029" |
| 6 | reg_materials | mat029 | name="Ti-6Al-4V+3%Ta" |

### Пример 2: T-800 → cpu → akida2_neural → Akida AKD1000 → BrainChip

| Level | Реестр | Запись | Поле |
|---|---|---|---|
| 1 | models | `T-800` | id |
| 2 | reg_sub_layout | `lay_T-800` | model_id="T-800" |
| 3 | subsystem_layout[N] | cpu subsystem | subsystem="cpu" |
| 4 | components[0] | akida2_neural component | component_id="comp042" |
| 5 | reg_components | comp042 akida2_neural | technology_id="tec001" |
| 6 | reg_technologies | tec001 | name="Akida AKD1000 (BrainChip)" |

### Пример 3: T-800 → armament → primary (M-25 plasma rifle)

| Level | Реестр | Запись | Поле |
|---|---|---|---|
| 1 | models | `T-800` | id |
| 2 | reg_sub_layout | `lay_T-800` | model_id="T-800" |
| 3 | subsystem_layout[N] | armament subsystem | subsystem="armament" |
| 4 | components[0] | primary component | component_id="comp175" (после миграции) |
| 5 | reg_components | comp175 primary_m25_plasma | technology_id="tec027" |
| 6 | reg_technologies | tec027 | name="M-25 Plasma Rifle (Westinghouse 40W)" |

### Пример 4: GRACE-L → grace_specific → 64 GRACE-native components

GRACE-L имеет уникальный subsystem `grace_specific` с 64 GRACE-native компонентами:
- comp111 subdermal_armor_layer_aramid_mxene
- comp112 graphene_lipid_matrix
- comp113 parylene_c_coating
- comp114 neurointerface_6g_module
- comp115 brainco_1024ch_array
- ... (59 more GRACE-specific components)

### Пример 5: HK-Воздушный → actuators → comp071 (hydraulic_cylinder_aerial)

Авиационный HK (HK-Воздушный / HK-Aerial) использует hydraulic_cylinder_aerial (comp071) — добавлен в actuators subsystem, count=4, scale_factor=2.0 (aerial scale).

---

## 🔄 Auxiliary FK paths (8 paths from per-model tables)

Все эти таблицы имеют `model_id` FK к `models`:

| Реестр | FK path | Records | Назначение |
|---|---|---|---|
| `reg_ali` | `.canonical_model_id → models.id`<br>`.weapon_tech_id → reg_technologies.id` | 14 | Orphan resolutions: alias/variant/character/weapon |
| `reg_rti` | `.model_id → models.id` | 423 | Removed Issues per model (RISS) — перечисляет unverified fields |
| `reg_vrd` | `.model_id → models.id` | 30 | Verification verdicts per model |
| `reg_ext` | `.model_id → models.id` | 316 | External sources (158 original + 158 tan backup) |
| `reg_cfb` | `.model_id → models.id` | 158 | Common field blocks (material_ids, tech_ids per model) |
| `reg_dgp` | `.model_id → models.id` | 174 | Degradation profiles per model |
| `reg_vrf` | — no model_id FK | 3 | Verification summary (aggregate) |
| `reg_err` | — no model_id FK | 12 | Documented errors (E1-E12) |

---

## 🚫 DEPRECATED реестр: tech_analogues

`tech_analogues` (158 records) — **DEPRECATED**, но **сохранён для аудита**.

Старый подход (string-based):
```
tech_analogues[T-800].endoskeleton = "Hyper-alloy (canonical) → modern: Ti-6Al-4V + 3% Ta"
tech_analogues[T-800].cpu = "GR801 + Akida 2.0 (T-800 platform)"
tech_analogues[T-800].armament = "M-25 plasma rifle"
```

Новый подход (FK chain via Variant C):
```
reg_sub_layout[lay_T-800].subsystem_layout[chassis].components[0].component_id = "comp021"
reg_sub_layout[lay_T-800].subsystem_layout[cpu].components[0].component_id = "comp042"
reg_sub_layout[lay_T-800].subsystem_layout[armament].components[0].component_id = "comp175"
```

Backup данных `tech_analogues` сохранён в `reg_ext` (records 159-316) — всего 158 backup records, каждый содержит все 7 полей endoskeleton/power_source/armor/cpu/actuators/sensors/armament.

Migration artifacts (сохранены в sub_layout для audit):
- `matched_technologies_from_tan[]` — 3176 tech references across models
- `matched_materials_from_tan[]` — 1827 material references across models
- `descriptive_notes[]` — 86 canon-to-modern transition notes in chassis/armor

---

## 📊 Statistics — FK coverage

| Метрика | Значение |
|---|---|
| Component references in sub_layout.components[] | **4188** |
| Unique component_ids referenced | **181/181 (100%)** |
| Components with material_id FK | 2130 references (многие компоненты ссылаются на 1 material) |
| Components with technology_id FK | 1713 references |
| Matched_technologies_from_tan[] total | 3176 |
| Matched_materials_from_tan[] total | 1827 |
| Unique materials referenced via FK | **27/98 (27.6%)** |
| Unique technologies referenced via FK | **30/160 (18.8%)** |
| Descriptive notes (canon→modern) | 86 entries |

---

## 🎯 Как использовать эту карту

### Чтобы найти материалы/технологии для конкретной модели:

1. Возьми `model_id` (например, `T-800`)
2. Найди запись в `reg_sub_layout` где `model_id="T-800"` → `lay_T-800`
3. Итерируйся по `subsystem_layout[]` (10 подсистем)
4. Для каждой подсистемы итерируйся по `components[]`
5. Для каждого component_id найди запись в `reg_components`
6. Используй `material_id` → `reg_materials` для материала
7. Используй `technology_id` → `reg_technologies` для технологии

### Чтобы найти все модели, использующие конкретный компонент:

1. Возьми `component_id` (например, `comp021` — spine)
2. Итерируйся по всем `reg_sub_layout` записям
3. Для каждой — проверь все `subsystem_layout[].components[]`
4. Если `component_id == comp021` — добавь `model_id` в результат

### Чтобы найти orphan model (не в reg_sub_layout):

1. Возьми `model_id` (например, `HK-Aerial`)
2. Проверь `reg_ali` registry — есть ли там `orphan_model_id = "HK-Aerial"`
3. Если да — посмотри `canonical_model_id` (например, `HK-Воздушный`)
4. Или `weapon_tech_id` для weapon systems

---

## 🔧 Schema v1.9.0 — все 6 новых реестров формализованы

| Реестр | Добавлен в schema | Records | Описание |
|---|---|---|---|
| reg_components | v1.9.0 | 181 | Catalog of unique components with material_id+technology_id FK |
| reg_sub_layout | v1.9.0 | 167 | Per-model layouts with subsystem_layout[] |
| reg_ali | v1.9.0 | 14 | Orphan model resolutions (alias/variant/character/weapon) |
| reg_dgp | v1.9.0 | 174 | Degradation profiles per model |
| reg_err | v1.9.0 | 12 | Documented errors registry |
| reg_vrf | v1.9.0 | 3 | Verification summary |

Все 6 реестров были добавлены в архив в процессе tan_to_fk миграции, но НЕ были формализованы в schema v1.8.0. Schema v1.9.0 (созданная в коммите `7fc6d85`) теперь формально определяет все 6 реестров с их полями и FK ссылками.

---

**Связанные документы:**
- `/home/z/my-project/repo_structure/schema/v1.9.0.json.txt` — полная формальная схема
- `/home/z/my-project/repo_structure/archive/current/archive.json` — фактические данные
- `/home/z/my-project/scripts/tan_migration_log.json` — audit trail миграции
- `/home/z/my-project/scripts/audit_synchronization.py` — проверка целостности
