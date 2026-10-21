# Skynet Archive — Статья v1.15

**Дата генерации:** 2026-10-21
**Версия архива:** v1.15
**Schema:** 1.9.0 (read at runtime by pipeline v3.0)
**Pipeline:** v3.0 (schema-driven)

## Текущий запрос
```
проверь (проверь кажется опять произошла рассинхронизация схемы-скрипта-архива-статьи)
```

## Решение гипотезы: ACCEPTED

## Метрики
- Schema: 1.9.0 (read at runtime)
- Archive: v1.15
- Principles: 25
- V-rules: 28 (dynamic)
- Field contracts: 30 (27 + 3 new: usage_status, parameters_complete, fk_complete)
- Registries: 24 (9 schema v1.8.0 + 6 new in v1.9.0 + 9 base = 24)

## Реестры (24 total)

### Основные реестры
| Реестр | Записей | Описание |
|---|---|---|
| models | 162 | Все модели (T-800 family, HK-Aerial/Tank, GRACE-L/S/H/X, и т.д.) |
| materials | 98 | Каталог материалов (Ti-6Al-4V, B4C, UHMWPE, и т.д.) |
| technologies | 160 | Каталог технологий (Akida 2, GR801, VxWorks, и т.д.) |
| subsystems | 12 | Подсистемы (chassis, armor, cpu, actuators, sensors, и т.д.) |
| reg_components | 181 | Каталог уникальных компонентов (Variant C normalization) |
| reg_sub_layout | 167 | По одной записи на модель с subsystem_layout[] |

### Migration/audit реестры
| Реестр | Записей | Описание |
|---|---|---|
| reg_ext | 316 | External sources (158 original + 158 tan backup) |
| reg_ali | 14 | Orphan model resolutions (alias/variant/character/weapon/standalone) |
| reg_rti | 423 | Removed issues per model (RISS) |
| reg_vrd | 30 | Verification verdicts per model |
| reg_cfb | 158 | Common field blocks per model |
| reg_dgp | 174 | Degradation profiles per model |
| reg_vrf | 3 | Verification summary |
| reg_err | 12 | Documented errors (E1-E12 + historical) |
| tech_analogues | 158 | DEPRECATED — preserved for audit (superseded by Variant C FK chain) |

## Schema v1.9.0 — что нового

### Добавлено 6 новых реестров
1. **reg_components** — каталог 174+7=181 уникальных компонентов с FK ссылками
2. **reg_sub_layout** — по одной записи на модель (167) с subsystem_layout[]
3. **reg_ali** — 14 orphan model resolutions (alias/variant/character/weapon/standalone)
4. **reg_dgp** — 174 degradation profiles per model
5. **reg_err** — 12 documented errors
6. **reg_vrf** — 3 verification summary entries

### Добавлено 3 новых field contracts
1. **usage_status** (enum: in_use | not_integrated | deprecated) — для reg_components, reg_materials, reg_technologies
2. **parameters_complete** (bool) — для reg_components (intrinsic fields only)
3. **fk_complete** (bool) — для reg_components (FK references tracking)

## Статистика использования

### usage_status (lifecycle tracking)
| Реестр | in_use | not_integrated |
|---|---|---|
| reg_components | 181/181 (100.0%) | 0/181 |
| reg_materials | 68/98 (69.4%) | 30/98 |
| reg_technologies | 130/160 (81.3%) | 30/160 |

### parameters_complete + fk_complete (reg_components)
- parameters_complete=True: 181/181 (100.0%) — все intrinsic поля заполнены
- parameters_complete=False: 0/181
- fk_complete=True: 37/181 (20.4%) — все FK ссылки заполнены
- fk_complete=False: 144/181

## Migration summary — tan_to_fk v1.9.0

### Что мигрировано
- tech_analogues (158 records) → Variant C FK chain
- 1068/1106 = 96.6% записей закрыто
- 38/1106 = 3.4% pending permanent manual review (composite descriptions)
- 0 data loss — все original tan values сохранены в:
  - reg_ext (records 159-316) — backup
  - matched_technologies_from_tan[] + matched_materials_from_tan[] — FK references
  - descriptive_notes[] — canon→modern transitions (chassis/armor)
  - migration_log.json — full audit trail

### Новые reg_components (7 specialized weapon components)
- comp175-181: primary_m25_plasma, primary_m25_plasma_plus_fl4h, primary_m25_plus_skynet_cannon,
  primary_m134_minigun, primary_self_is_ppc, primary_twin_plasma_cannons, primary_arm_gatling

### Новые reg_technologies (15 new, tec146-tec160)
- tec146 Turboshaft Engine (Rolls-Royce Model 250)
- tec147 Tracked Drivetrain
- tec148 Multi-Leg Walking Mechanism (Boston Dynamics)
- tec149 Hovercraft Drive
- tec150 Gas-Operated Cycling (firearms action)
- tec151 EMP Coil Emitter [SPECULATIVE]
- tec152 Subdermal Blade [CANON]
- tec153 EMP Implant [SPECULATIVE]
- tec154 Turret Rotation Mechanism (NHA-10 spec)
- tec155 Rocket Launcher Elevation/Traverse (APKWS)
- tec156 FN F2000 (5.56mm NATO bullpup)
- tec157 Arm-Mounted Dual Gatling (T-X canon)
- tec158 Spider-Bomb [CANON]
- tec159 Seeker Drone [CANON]
- tec160 Basic Dispenser Control (industrial PLC)

## Финальное состояние
- ✅ 100% parameters_complete (181/181 components)
- ✅ 100% in_use (181/181 components — orphan components integrated into models)
- ✅ 96.6% tan_to_fk migration complete
- ✅ 14 orphan models resolved (reg_ali registry)
- ✅ 167 sub_layouts (162 original + 5 orphan resolutions)
- ✅ Schema v1.9.0 формализует все изменения
- ✅ Archive v1.15 — синхронизирован со схемой
- ✅ Article regenerated — отражает актуальное состояние
