# Skynet Archive — Статья v1.22

**Дата генерации:** 2026-10-21
**Версия архива:** v1.22
**Schema:** 1.9.0 (read at runtime by pipeline v3.0)

## Текущий запрос
```
можно ли их хранить в архиве и интегрировать в статью
```

## Решение: ACCEPTED — 3D models stored in repo + integrated in article

## Метрики
- Schema: 1.9.0
- Archive: v1.22
- Registries: 24
- Models: 162
- Materials: 118
- Technologies: 169
- Components: 182 (100% in_use)
- 3D Models: 162 (5 layers × 2 formats = 1,784 files, 52 MB)

## 🎥 3D Models — Integrated in Archive

### Files stored in repo

```
3d_models/
├── viewer.html                — Three.js web-viewer (25 KB)
├── _model_index.json          — index of all 162 models
├── T-800_combined.glb         — combined 5-layer model
├── T-800_1_skin.glb/stl       — Layer 1: External shell
├── T-800_2_armor.glb/stl      — Layer 2: Armor (Ti-MMC+B4C+UHMWPE)
├── T-800_3_chassis.glb/stl    — Layer 3: Endoskeleton (Ti-6Al-4V)
├── T-800_4_internals.glb/stl  — Layer 4: Power source + CPU
├── T-800_5_subsystems.glb/stl — Layer 5: Actuators + sensors
├── ... (× 162 models = 1,784 files, 52 MB)
```

### 5 Layers per model

| Layer | Name | Description | Color |
|---|---|---|---|
| 1 | Skin | External shell — artificial skin / hull | Skin tone |
| 2 | Armor | Ti-MMC 5mm + B4C 3mm + UHMWPE 4mm = 12mm | Dark gray |
| 3 | Chassis | Ti-6Al-4V endoskeleton (spine+skull+pelvis+limbs) | Titanium silver |
| 4 | Internals | RTG + Stirling v3 + TEG + TPV + SOFC + Ni-63 | Blue |
| 5 | Subsystems | McKibben PAM + LiDAR + IR cameras + antenna | Green |

### 10 Category Templates

| Template | Models | Shape |
|---|---|---|
| humanoid | 40 | T-800 family — bipedal with endoskeleton |
| aerial_hk | 17 | Fuselage + wings + tail + engines |
| ground_hk | 32 | Hull + turret + gun + tracks |
| aquatic_hk | 4 | Submarine hull + conning tower |
| early_ground | 7 | Body + turret + 4 wheels |
| transformed | 6 | Hybrid humanoid/vehicle |
| alternative | 3 | Custom humanoid variants |
| hybrid | 1 | T-X — humanoid + tracked |
| grace | 4 | GRACE-L/S/H/X — biotech |
| other | 43+5 | Generic + orphan variants |

### Web-Viewer

**File:** `3d_models/viewer.html`

Features:
- Model selector (162 models, searchable)
- Layer toggle (5 checkboxes)
- OrbitControls (rotate, zoom, pan)
- Wireframe mode
- Reset view
- Screenshot export (PNG)
- Model info (name, category, mass, scale)
- Stats (FPS, triangles, layers)

### How to use

```bash
cd repo_structure
python3 -m http.server 8000
# Open: http://localhost:8000/3d_models/viewer.html
```

Or open article.html and click "Открыть 3D Viewer" button.

## v3 Stirling Upgrade (42 models)

All 42 models with fpse_stirling now use comp182 fpse_stirling_v3_upgraded:
- Hot head: 650°C → 850°C (MarM-247 + SiC ceramic heater)
- Carnot: 64% → 70.4%
- Real efficiency: 30% → 35.5%
- Service life: 14 → 25-30 years
- Start cycles: 10,000 → 100,000

## Alice Improvements (80 applied)

- Version history v1-v25 (12 T-800 family models)
- 12 cross-model improvements (T-800 baseline)
- 22+ assembly bottlenecks + 2 critical errors
- 5 thermal stealth improvements
- 6 optical system upgrades
- 3 new materials (PEM, Al-air, TiFe)
- 2 new technologies (PEM fuel cell, Al-air fuel cell)

## Финальное состояние
- ✅ 100% parameters_complete (181/181)
- ✅ 100% in_use (181/181)
- ✅ 96.6% tan_to_fk migration complete
- ✅ Schema v1.9.0 + Archive v1.22
- ✅ 3D Models: 162 models × 5 layers = 1,784 files (52 MB)
- ✅ Web-Viewer: Three.js with layer switching
