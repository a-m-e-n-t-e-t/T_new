#!/usr/bin/env python3
"""
Generate optimized 3D models — 1 GLB per model with named layers inside.

Approach:
- 162 models × 1 GLB = 162 files (~5 MB total)
- Each GLB contains 5 named meshes: skin, armor, chassis, internals, subsystems
- Three.js viewer can toggle layer visibility by mesh name
- Uses trimesh for geometry + GLB export

Templates (10 primitives, scaled per model category):
- humanoid: T-800/808/810/850/900/etc. (bipedal)
- quadruped: Spider_tank, Harvester (4-legged)
- aerial: HK-Aerial, Aerostat (flying)
- tank: HK-Tank (tracked)
- drone: HK-Drone, Mini-Hunter (small flyer)
- walker: HK-Walker, Mototerminator (2-legged)
- serpentine: Serpent, Hydrobot (snake-like)
- harvester: Harvester (massive)
- cannon: plasma cannons, weapons
- misc: everything else
"""
import json
import os
import sys
import math
import numpy as np

try:
    import trimesh
    HAS_TRIMESH = True
except ImportError:
    HAS_TRIMESH = False
    print("⚠ trimesh not installed. Installing...")
    os.system("pip install trimesh pyglet")
    try:
        import trimesh
        HAS_TRIMESH = True
    except ImportError:
        print("❌ trimesh installation failed. Cannot generate 3D models.")
        sys.exit(1)

REPO_PATH = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = f"{REPO_PATH}/archive/current/archive.json"
MODELS_DIR = f"{REPO_PATH}/3d_models"


def load_models():
    """Load all model IDs from archive."""
    with open(ARCHIVE_PATH) as f:
        a = json.load(f)
    models = []
    for m in a["registries"]["models"]["records"]:
        mid = m.get("id", "")
        name = m.get("name", "")
        category = m.get("category", "")
        if mid:
            models.append({"id": mid, "name": name, "category": category})
    return models


def get_template_for_model(model):
    """Determine which 3D template to use based on model category/name."""
    mid = model["id"].lower()
    cat = model.get("category", "").lower()
    name = model.get("name", "").lower()
    
    # Humanoid (T-series, I-950, GRACE)
    if any(k in mid for k in ["t-800", "t-808", "t-810", "t-820", "t-831", "t-835",
                              "t-850", "t-853", "t-870", "t-882", "t-888", "t-900",
                              "t-950", "i-950", "t-1000", "t-1001", "t-3000", "t-5000",
                              "t-7t", "grace"]):
        return "humanoid"
    
    # Quadruped (4-legged)
    if any(k in mid for k in ["spider", "harvester", "rimbot"]):
        return "quadruped"
    
    # Aerial (flying)
    if any(k in mid for k in ["aerial", "aerostat", "hover", "jet", "drone", "satellite"]):
        return "aerial"
    
    # Tank (tracked)
    if any(k in mid for k in ["tank", "crawler", "hk-tank"]):
        return "tank"
    
    # Walker (2-legged)
    if any(k in mid for k in ["walker", "mototerminator", "mini-hunter", "hk-mini"]):
        return "walker"
    
    # Serpentine (snake-like)
    if any(k in mid for k in ["serpent", "hydrobot"]):
        return "serpentine"
    
    # Cannon / weapon
    if any(k in mid for k in ["cannon", "gatling", "minigun", "weapon", "plasma",
                              "m-25", "m134", "gatling", "ppc", "emp"]):
        return "cannon"
    
    # Default: generic box
    return "misc"


def create_humanoid_model(scale=1.0):
    """Create humanoid model with 5 named layers."""
    s = scale
    
    # SKIN layer (outer shell — synthetic skin)
    skin = trimesh.creation.icosphere(radius=0.12 * s, subdivisions=2)
    skin.apply_translation([0, 1.65 * s, 0])  # Head
    skin.name = "skin_head"
    
    # Body (torso)
    torso = trimesh.creation.box(extents=[0.45 * s, 0.6 * s, 0.25 * s])
    torso.apply_translation([0, 1.15 * s, 0])
    torso.name = "skin_torso"
    
    # Arms (2)
    arm_l = trimesh.creation.cylinder(radius=0.08 * s, height=0.7 * s)
    arm_l.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1]))
    arm_l.apply_translation([0.32 * s, 1.15 * s, 0])
    arm_l.name = "skin_arm_l"
    
    arm_r = arm_l.copy()
    arm_r.apply_translation([-0.64 * s, 0, 0])
    arm_r.name = "skin_arm_r"
    
    # Legs (2)
    leg_l = trimesh.creation.cylinder(radius=0.1 * s, height=0.85 * s)
    leg_l.apply_translation([0.12 * s, 0.45 * s, 0])
    leg_l.name = "skin_leg_l"
    
    leg_r = leg_l.copy()
    leg_r.apply_translation([-0.24 * s, 0, 0])
    leg_r.name = "skin_leg_r"
    
    skin_meshes = [skin, torso, arm_l, arm_r, leg_l, leg_r]
    
    # ARMOR layer (outer plates)
    chest_armor = trimesh.creation.box(extents=[0.5 * s, 0.5 * s, 0.3 * s])
    chest_armor.apply_translation([0, 1.2 * s, 0])
    chest_armor.name = "armor_chest"
    
    back_armor = trimesh.creation.box(extents=[0.45 * s, 0.45 * s, 0.08 * s])
    back_armor.apply_translation([0, 1.15 * s, -0.16 * s])
    back_armor.name = "armor_back"
    
    armor_meshes = [chest_armor, back_armor]
    
    # CHASSIS layer (endoskeleton frame)
    spine = trimesh.creation.cylinder(radius=0.05 * s, height=1.2 * s)
    spine.apply_translation([0, 1.1 * s, 0])
    spine.name = "chassis_spine"
    
    ribcage = trimesh.creation.box(extents=[0.35 * s, 0.4 * s, 0.15 * s])
    ribcage.apply_translation([0, 1.2 * s, 0])
    ribcage.name = "chassis_ribcage"
    
    pelvis = trimesh.creation.box(extents=[0.3 * s, 0.15 * s, 0.2 * s])
    pelvis.apply_translation([0, 0.7 * s, 0])
    pelvis.name = "chassis_pelvis"
    
    chassis_meshes = [spine, ribcage, pelvis]
    
    # INTERNALS layer (power source, CPU, etc.)
    power_core = trimesh.creation.icosphere(radius=0.08 * s, subdivisions=1)
    power_core.apply_translation([0, 1.15 * s, 0.05 * s])
    power_core.name = "internals_power"
    
    cpu = trimesh.creation.box(extents=[0.06 * s, 0.04 * s, 0.03 * s])
    cpu.apply_translation([0, 1.55 * s, 0.08 * s])
    cpu.name = "internals_cpu"
    
    internals_meshes = [power_core, cpu]
    
    # SUBSYSTEMS layer (actuators, sensors)
    actuator_l = trimesh.creation.cylinder(radius=0.04 * s, height=0.3 * s)
    actuator_l.apply_translation([0.28 * s, 1.0 * s, 0])
    actuator_l.name = "sub_actuator_l"
    
    actuator_r = actuator_l.copy()
    actuator_r.apply_translation([-0.56 * s, 0, 0])
    actuator_r.name = "sub_actuator_r"
    
    sensor = trimesh.creation.icosphere(radius=0.03 * s, subdivisions=1)
    sensor.apply_translation([0, 1.68 * s, 0.1 * s])
    sensor.name = "sub_sensor"
    
    subsystem_meshes = [actuator_l, actuator_r, sensor]
    
    return skin_meshes + armor_meshes + chassis_meshes + internals_meshes + subsystem_meshes


def create_tank_model(scale=1.0):
    """Create tank model (HK-Tank style) with 5 layers."""
    s = scale
    
    # SKIN
    body = trimesh.creation.box(extents=[1.5 * s, 0.5 * s, 2.5 * s])
    body.name = "skin_body"
    
    # ARMOR
    turret = trimesh.creation.cylinder(radius=0.6 * s, height=0.4 * s)
    turret.apply_translation([0, 0.7 * s, 0])
    turret.name = "armor_turret"
    
    # CHASSIS
    frame = trimesh.creation.box(extents=[1.3 * s, 0.3 * s, 2.3 * s])
    frame.apply_translation([0, 0.1 * s, 0])
    frame.name = "chassis_frame"
    
    # INTERNALS
    engine = trimesh.creation.box(extents=[0.5 * s, 0.3 * s, 0.5 * s])
    engine.apply_translation([0, 0.2 * s, -0.8 * s])
    engine.name = "internals_engine"
    
    # SUBSYSTEMS
    track_l = trimesh.creation.box(extents=[0.3 * s, 0.4 * s, 2.2 * s])
    track_l.apply_translation([0.8 * s, 0, 0])
    track_l.name = "sub_track_l"
    
    track_r = track_l.copy()
    track_r.apply_translation([-1.6 * s, 0, 0])
    track_r.name = "sub_track_r"
    
    return [body, turret, frame, engine, track_l, track_r]


def create_aerial_model(scale=1.0):
    """Create aerial model (HK-Aerial style) with 5 layers."""
    s = scale
    
    # SKIN
    fuselage = trimesh.creation.cylinder(radius=0.2 * s, height=2.0 * s)
    fuselage.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    fuselage.name = "skin_fuselage"
    
    # ARMOR
    cockpit = trimesh.creation.icosphere(radius=0.15 * s, subdivisions=2)
    cockpit.apply_translation([0, 0, 0.5 * s])
    cockpit.name = "armor_cockpit"
    
    # CHASSIS
    wing_l = trimesh.creation.box(extents=[1.5 * s, 0.05 * s, 0.3 * s])
    wing_l.apply_translation([0.8 * s, 0, 0])
    wing_l.name = "chassis_wing_l"
    
    wing_r = wing_l.copy()
    wing_r.apply_translation([-1.6 * s, 0, 0])
    wing_r.name = "chassis_wing_r"
    
    # INTERNALS
    engine = trimesh.creation.cylinder(radius=0.08 * s, height=0.2 * s)
    engine.apply_translation([0, 0, -0.8 * s])
    engine.name = "internals_engine"
    
    # SUBSYSTEMS
    tail = trimesh.creation.box(extents=[0.05 * s, 0.4 * s, 0.2 * s])
    tail.apply_translation([0, 0.3 * s, -0.9 * s])
    tail.name = "sub_tail"
    
    return [fuselage, cockpit, wing_l, wing_r, engine, tail]


def create_quadruped_model(scale=1.0):
    """Create quadruped model (Spider_tank style) with 5 layers."""
    s = scale
    
    # SKIN
    body = trimesh.creation.box(extents=[0.8 * s, 0.4 * s, 1.0 * s])
    body.apply_translation([0, 0.8 * s, 0])
    body.name = "skin_body"
    
    # ARMOR
    top = trimesh.creation.box(extents=[0.7 * s, 0.1 * s, 0.9 * s])
    top.apply_translation([0, 1.05 * s, 0])
    top.name = "armor_top"
    
    # CHASSIS + 4 legs
    legs = []
    for i, (x, z) in enumerate([(0.5, 0.4), (-0.5, 0.4), (0.5, -0.4), (-0.5, -0.4)]):
        leg = trimesh.creation.cylinder(radius=0.05 * s, height=0.8 * s)
        leg.apply_translation([x, 0.4 * s, z])
        leg.name = f"chassis_leg_{i+1}"
        legs.append(leg)
    
    # INTERNALS
    core = trimesh.creation.icosphere(radius=0.1 * s, subdivisions=1)
    core.apply_translation([0, 0.8 * s, 0])
    core.name = "internals_core"
    
    # SUBSYSTEMS
    sensor = trimesh.creation.icosphere(radius=0.05 * s, subdivisions=1)
    sensor.apply_translation([0, 1.15 * s, 0.3 * s])
    sensor.name = "sub_sensor"
    
    return [body, top] + legs + [core, sensor]


def create_walker_model(scale=1.0):
    """Create walker model (Mototerminator style) with 5 layers."""
    s = scale
    
    # SKIN
    body = trimesh.creation.box(extents=[0.3 * s, 0.5 * s, 1.0 * s])
    body.apply_translation([0, 0.8 * s, 0])
    body.name = "skin_body"
    
    # ARMOR
    plate = trimesh.creation.box(extents=[0.35 * s, 0.3 * s, 0.8 * s])
    plate.apply_translation([0, 0.85 * s, 0])
    plate.name = "armor_plate"
    
    # CHASSIS
    leg_l = trimesh.creation.cylinder(radius=0.06 * s, height=0.6 * s)
    leg_l.apply_translation([0.15 * s, 0.3 * s, 0])
    leg_l.name = "chassis_leg_l"
    
    leg_r = leg_l.copy()
    leg_r.apply_translation([-0.3 * s, 0, 0])
    leg_r.name = "chassis_leg_r"
    
    wheel = trimesh.creation.cylinder(radius=0.25 * s, height=0.1 * s)
    wheel.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1]))
    wheel.apply_translation([0, 0.15 * s, 0.5 * s])
    wheel.name = "chassis_wheel"
    
    # INTERNALS
    engine = trimesh.creation.box(extents=[0.15 * s, 0.15 * s, 0.2 * s])
    engine.apply_translation([0, 0.8 * s, -0.3 * s])
    engine.name = "internals_engine"
    
    # SUBSYSTEMS
    sensor = trimesh.creation.icosphere(radius=0.04 * s, subdivisions=1)
    sensor.apply_translation([0, 1.1 * s, 0.3 * s])
    sensor.name = "sub_sensor"
    
    return [body, plate, leg_l, leg_r, wheel, engine, sensor]


def create_serpentine_model(scale=1.0):
    """Create serpentine model (Serpent style) with 5 layers."""
    s = scale
    
    meshes = []
    # SKIN — segmented body
    for i in range(8):
        seg = trimesh.creation.icosphere(radius=0.15 * s * (1 - i * 0.05), subdivisions=1)
        seg.apply_translation([0, 0.1 * s, -i * 0.25 * s])
        seg.name = f"skin_seg_{i}"
        meshes.append(seg)
    
    # ARMOR — head plate
    head = trimesh.creation.box(extents=[0.2 * s, 0.15 * s, 0.3 * s])
    head.apply_translation([0, 0.1 * s, 0.15 * s])
    head.name = "armor_head"
    
    # CHASSIS — spine
    spine = trimesh.creation.cylinder(radius=0.05 * s, height=2.0 * s)
    spine.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [1, 0, 0]))
    spine.apply_translation([0, 0.1 * s, -0.8 * s])
    spine.name = "chassis_spine"
    
    # INTERNALS
    core = trimesh.creation.icosphere(radius=0.06 * s, subdivisions=1)
    core.apply_translation([0, 0.1 * s, -0.5 * s])
    core.name = "internals_core"
    
    # SUBSYSTEMS
    sensor = trimesh.creation.icosphere(radius=0.03 * s, subdivisions=1)
    sensor.apply_translation([0, 0.15 * s, 0.3 * s])
    sensor.name = "sub_sensor"
    
    return meshes + [head, spine, core, sensor]


def create_cannon_model(scale=1.0):
    """Create cannon/weapon model with 5 layers."""
    s = scale
    
    # SKIN
    barrel = trimesh.creation.cylinder(radius=0.05 * s, height=1.5 * s)
    barrel.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2, [0, 0, 1]))
    barrel.apply_translation([0, 0.3 * s, 0])
    barrel.name = "skin_barrel"
    
    # ARMOR
    housing = trimesh.creation.box(extents=[0.4 * s, 0.3 * s, 0.2 * s])
    housing.apply_translation([0, 0.15 * s, -0.6 * s])
    housing.name = "armor_housing"
    
    # CHASSIS
    grip = trimesh.creation.box(extents=[0.08 * s, 0.25 * s, 0.08 * s])
    grip.apply_translation([0, -0.1 * s, -0.5 * s])
    grip.name = "chassis_grip"
    
    # INTERNALS
    power = trimesh.creation.icosphere(radius=0.06 * s, subdivisions=1)
    power.apply_translation([0, 0.15 * s, -0.55 * s])
    power.name = "internals_power"
    
    # SUBSYSTEMS
    sight = trimesh.creation.icosphere(radius=0.03 * s, subdivisions=1)
    sight.apply_translation([0, 0.4 * s, -0.4 * s])
    sight.name = "sub_sight"
    
    return [barrel, housing, grip, power, sight]


def create_misc_model(scale=1.0):
    """Create generic/misc model with 5 layers."""
    s = scale
    
    # SKIN
    shell = trimesh.creation.icosphere(radius=0.3 * s, subdivisions=2)
    shell.name = "skin_shell"
    
    # ARMOR
    plate = trimesh.creation.box(extents=[0.5 * s, 0.1 * s, 0.5 * s])
    plate.apply_translation([0, 0.25 * s, 0])
    plate.name = "armor_plate"
    
    # CHASSIS
    core = trimesh.creation.icosphere(radius=0.2 * s, subdivisions=1)
    core.name = "chassis_core"
    
    # INTERNALS
    unit = trimesh.creation.box(extents=[0.15 * s, 0.1 * s, 0.15 * s])
    unit.apply_translation([0, 0, 0])
    unit.name = "internals_unit"
    
    # SUBSYSTEMS
    antenna = trimesh.creation.cylinder(radius=0.01 * s, height=0.4 * s)
    antenna.apply_translation([0, 0.5 * s, 0])
    antenna.name = "sub_antenna"
    
    return [shell, plate, core, unit, antenna]


TEMPLATE_FUNCTIONS = {
    "humanoid": create_humanoid_model,
    "tank": create_tank_model,
    "aerial": create_aerial_model,
    "quadruped": create_quadruped_model,
    "walker": create_walker_model,
    "serpentine": create_serpentine_model,
    "cannon": create_cannon_model,
    "misc": create_misc_model,
}


def generate_model_glb(model):
    """Generate 1 GLB file for a model with all 5 layers as named meshes."""
    template = get_template_for_model(model)
    create_fn = TEMPLATE_FUNCTIONS.get(template, create_misc_model)
    
    # Scale based on model type
    scale = 1.0
    mid = model["id"].lower()
    if any(k in mid for k in ["harvester", "tank"]):
        scale = 2.0
    elif any(k in mid for k in ["aerial", "aerostat"]):
        scale = 1.5
    elif any(k in mid for k in ["mini", "drone"]):
        scale = 0.5
    
    meshes = create_fn(scale)
    
    # Create a Scene with all meshes
    scene = trimesh.Scene(meshes)
    
    # Export as GLB
    glb_data = scene.export(file_type="glb")
    
    # Sanitize filename
    safe_id = model["id"].replace("/", "_").replace("\\", "_").replace(" ", "_")
    filename = f"{safe_id}.glb"
    filepath = os.path.join(MODELS_DIR, filename)
    
    with open(filepath, "wb") as f:
        f.write(glb_data)
    
    return filename, len(meshes), len(glb_data)


def generate_viewer():
    """Generate Three.js viewer HTML."""
    viewer_html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Skynet Archive — 3D Model Viewer</title>
<style>
body { margin: 0; overflow: hidden; background: #1a1a2e; font-family: Arial, sans-serif; color: #eee; }
#canvas-container { width: 100vw; height: 100vh; }
#controls { position: absolute; top: 10px; left: 10px; background: rgba(0,0,0,0.7); padding: 15px; border-radius: 8px; max-width: 300px; }
#controls h2 { margin: 0 0 10px 0; font-size: 16px; color: #0ff; }
#model-select { width: 100%; margin-bottom: 10px; padding: 5px; background: #333; color: #eee; border: 1px solid #555; }
.layer-toggle { display: flex; align-items: center; margin: 5px 0; cursor: pointer; }
.layer-toggle input { margin-right: 8px; }
.layer-toggle label { font-size: 14px; }
#info { position: absolute; bottom: 10px; left: 10px; background: rgba(0,0,0,0.7); padding: 10px; border-radius: 8px; font-size: 12px; }
button { padding: 5px 10px; margin: 2px; background: #333; color: #eee; border: 1px solid #555; cursor: pointer; border-radius: 4px; }
button:hover { background: #444; }
</style>
</head>
<body>
<div id="canvas-container"></div>
<div id="controls">
  <h2>Skynet 3D Viewer</h2>
  <select id="model-select"><option value="">Loading...</option></select>
  <div id="layers"></div>
  <hr style="border-color: #444; margin: 10px 0;">
  <button id="wireframe">Wireframe</button>
  <button id="screenshot">Screenshot</button>
  <button id="reset-view">Reset View</button>
</div>
<div id="info">Drag to rotate · Scroll to zoom · Right-click to pan</div>

<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/controls/OrbitControls.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/loaders/GLTFLoader.js"></script>
<script>
const LAYER_NAMES = ['skin', 'armor', 'chassis', 'internals', 'subsystems'];
let scene, camera, renderer, controls, currentModel;
const loader = new THREE.GLTFLoader();

function init() {
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1a1a2e);
    
    camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(3, 2, 3);
    
    renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.getElementById('canvas-container').appendChild(renderer.domElement);
    
    // Lights
    scene.add(new THREE.AmbientLight(0x404040, 2));
    const dl = new THREE.DirectionalLight(0xffffff, 1.5);
    dl.position.set(5, 10, 5);
    scene.add(dl);
    
    // Grid
    const grid = new THREE.GridHelper(10, 20, 0x444444, 0x222222);
    scene.add(grid);
    
    controls = new THREE.OrbitControls(camera, renderer.domElement);
    
    // Load model list
    fetch('_model_index.json').then(r => r.json()).then(data => {
        const sel = document.getElementById('model-select');
        sel.innerHTML = '';
        data.models.forEach(m => {
            const opt = document.createElement('option');
            opt.value = m.file;
            opt.textContent = m.id + ' — ' + m.name;
            sel.appendChild(opt);
        });
        if (data.models.length > 0) loadModel(data.models[0].file);
    });
    
    document.getElementById('model-select').onchange = (e) => loadModel(e.target.value);
    document.getElementById('wireframe').onclick = toggleWireframe;
    document.getElementById('screenshot').onclick = takeScreenshot;
    document.getElementById('reset-view').onclick = () => { camera.position.set(3, 2, 3); controls.target.set(0, 0.5, 0); };
    
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
    
    animate();
}

function loadModel(file) {
    if (currentModel) scene.remove(currentModel);
    
    loader.load(file, (gltf) => {
        currentModel = gltf.scene;
        scene.add(currentModel);
        
        // Center model
        const box = new THREE.Box3().setFromObject(currentModel);
        const center = box.getCenter(new THREE.Vector3());
        currentModel.position.sub(center);
        
        // Build layer toggles
        const layerDiv = document.getElementById('layers');
        layerDiv.innerHTML = '';
        
        // Find all mesh names and group by layer prefix
        const meshLayers = {};
        currentModel.traverse((child) => {
            if (child.isMesh) {
                const name = child.name || '';
                for (const layer of LAYER_NAMES) {
                    if (name.startsWith(layer) || name.includes(layer)) {
                        if (!meshLayers[layer]) meshLayers[layer] = [];
                        meshLayers[layer].push(child);
                        break;
                    }
                }
            }
        });
        
        for (const layer of LAYER_NAMES) {
            if (meshLayers[layer]) {
                const div = document.createElement('div');
                div.className = 'layer-toggle';
                div.innerHTML = `<input type="checkbox" id="layer-${layer}" checked><label>${layer} (${meshLayers[layer].length})</label>`;
                div.onclick = (e) => {
                    const cb = document.getElementById('layer-' + layer);
                    cb.checked = !cb.checked;
                    meshLayers[layer].forEach(m => m.visible = cb.checked);
                };
                layerDiv.appendChild(div);
            }
        }
    });
}

let wireframe = false;
function toggleWireframe() {
    wireframe = !wireframe;
    if (currentModel) {
        currentModel.traverse((child) => {
            if (child.isMesh) child.material.wireframe = wireframe;
        });
    }
}

function takeScreenshot() {
    const link = document.createElement('a');
    link.download = 'screenshot.png';
    link.href = renderer.domElement.toDataURL('image/png');
    link.click();
}

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}

init();
</script>
</body>
</html>"""
    
    viewer_path = os.path.join(MODELS_DIR, "viewer.html")
    with open(viewer_path, "w", encoding="utf-8") as f:
        f.write(viewer_html)
    return viewer_path


def main():
    print("=== Generate Optimized 3D Models (1 GLB per model) ===")
    
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    models = load_models()
    print(f"  Total models: {len(models)}")
    
    # Generate model index
    index = {"models": [], "format": "glb", "layers": ["skin", "armor", "chassis", "internals", "subsystems"]}
    
    total_size = 0
    total_meshes = 0
    
    for i, model in enumerate(models):
        filename, mesh_count, glb_size = generate_model_glb(model)
        total_size += glb_size
        total_meshes += mesh_count
        
        index["models"].append({
            "id": model["id"],
            "name": model["name"],
            "file": filename,
            "meshes": mesh_count,
            "size_bytes": glb_size
        })
        
        if (i + 1) % 20 == 0:
            print(f"    Generated {i+1}/{len(models)}...")
    
    # Save model index
    index_path = os.path.join(MODELS_DIR, "_model_index.json")
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    
    # Generate viewer
    viewer_path = generate_viewer()
    
    # Stats
    total_files = len(models) + 2  # models + index + viewer
    print(f"\n=== DONE ===")
    print(f"  Models generated: {len(models)}")
    print(f"  Total meshes: {total_meshes}")
    print(f"  Total files: {total_files} (was 1,784 before optimization)")
    print(f"  Total size: {total_size/1024/1024:.1f} MB (was 52 MB before)")
    print(f"  Files per model: 1 (was 10)")
    print(f"  Viewer: {viewer_path}")
    print(f"  Index: {index_path}")
    print(f"  Reduction: {1784 - total_files} files ({(1784 - total_files)/1784*100:.0f}% less)")


if __name__ == "__main__":
    main()
