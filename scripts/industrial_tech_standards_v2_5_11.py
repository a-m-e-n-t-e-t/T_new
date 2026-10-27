#!/usr/bin/env python3
"""
Industrial tech standards v2.5.11:
  original_technology_ids = INDUSTRIAL PRODUCTION technologies (commercial/industry standard)
  improved_technology_ids = BEST POSSIBLE technologies (next-gen / cutting-edge / Skynet upgrade)

Источники для определения industrial vs best:
- Wikipedia: GPHS-RTG (NASA), Festo DMSP/MAS, Akida AKD1000 (BrainChip)
- Commercial: Dillon Aero M134, BAE Systems IFF, FLIR Lepton, u-blox, Honeywell PCTFE
- Industrial: Inconel Stirling (NASA ASC), 3D LiDAR (Velodyne), MEMS microphones (Knowles)
"""
import json
import os
import shutil
from datetime import datetime, timezone

TZ = timezone.utc
ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'


def load_archive():
    with open(ARCHIVE_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_archive(archive, version_tag='v2.5.11'):
    backup = ARCHIVE_PATH + '.bak.industrial_tech_v2_5_11'
    shutil.copy2(ARCHIVE_PATH, backup)
    print(f'  ✓ Backup: {backup}')
    with open(ARCHIVE_PATH, 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)
    print(f'  ✓ Saved: {ARCHIVE_PATH}')
    vdir = f'/home/z/my-project/repo_structure/archive/{version_tag}'
    os.makedirs(vdir, exist_ok=True)
    with open(f'{vdir}/archive.json', 'w', encoding='utf-8') as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)
    print(f'  ✓ Versioned: {vdir}/archive.json')


# Industrial vs best-possible tech per component type
# original = industrial production (commercial product)
# improved = best possible (next-gen / Skynet upgrade)
TECH_STANDARDS = {
    # === McKibben PAM (10 muscle components comp061-070) ===
    'thighs': {
        'original': ['tec005'],  # McKibben PAM hydraulic (Festo industrial)
        'improved': ['tec004', 'tec020'],  # HALVE ETH 2024, TCP-PEEK-CF Flex
        'source': 'Festo DMSP/MAS industrial PAM; ETH Zurich HALVE 2024 research',
    },
    'back_erector': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'chest_pectoralis': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'calves': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'shoulders': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'upper_arms': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'forearms': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'abdomen': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'neck_sternocleidomastoid': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },
    'hands_fingers': {
        'original': ['tec005'],
        'improved': ['tec004', 'tec020'],
        'source': 'Festo industrial PAM; HALVE 2024',
    },

    # === CPU/SoC ===
    'akida2_neural': {
        'original': ['tec001'],  # Akida AKD1000 (BrainChip, real commercial)
        'improved': ['tec041', 'tec002'],  # Akida 2 (next-gen), GR801 (rad-hard RISC-V)
        'source': 'BrainChip Akida AKD1000 commercial; Akida 2 next-gen',
    },
    'arm_cortex': {
        'original': ['tec042'],  # ARM Cortex-A78AE (commercial)
        'improved': ['tec002'],  # GR801 SoC (rad-hard)
        'source': 'ARM Cortex-A78AE commercial; Frontgrade Gaisler rad-hard',
    },
    'gr801_control': {
        'original': ['tec002'],  # GR801 (commercial rad-hard)
        'improved': ['tec041'],  # Akida 2 (next-gen)
        'source': 'Frontgrade Gaisler rad-hard RISC-V',
    },
    'sot_mram_memory': {
        'original': ['tec013'],  # SOT-MRAM Everspin (commercial)
        'improved': ['tec043'],  # TMR Flip-Flops (advanced)
        'source': 'Everspin SOT-MRAM commercial; TMR Flip-Flops advanced',
    },
    'tmr_flip_flops': {
        'original': ['tec043'],  # TMR Flip-Flops (industrial avionics)
        'improved': ['tec014'],  # TMR 2/3 DO-254 (aerospace certified)
        'source': 'Industrial TMR; DO-254 aerospace certified',
    },

    # === Stirling / Converter ===
    'fpse_stirling': {
        'original': ['tec044'],  # NASA ASC-e (real space mission Stirling)
        'improved': ['tec003'],  # ASC-e/SRSC (next-gen)
        'source': 'NASA ASC-e industrial; SRSC next-gen',
    },
    'nh3_sofc': {
        'original': ['tec009'],  # Ceres Power SOFC (commercial)
        'improved': ['tec045'],  # NH3 SOFC Lyten (next-gen NH3 fuel)
        'source': 'Ceres Power commercial SOFC; Lyten NH3 next-gen',
    },
    'teg_secondary': {
        'original': ['tec047'],  # Sr-90 TEG (industrial)
        'improved': ['tec048'],  # TPV (advanced thermophotovoltaic)
        'source': 'Sr-90 TEG industrial; TPV advanced',
    },

    # === Power generation ===
    'rtg_capsule': {
        'original': ['tec046'],  # Am-241 RTG (industrial)
        'improved': ['tec048'],  # TPV (best possible)
        'source': 'Am-241 RTG industrial; TPV advanced',
    },
    'nextgen_rtg': {
        'original': ['tec046'],
        'improved': ['tec048', 'tec003'],
        'source': 'Next-gen RTG with Stirling converter',
    },
    'rtg_casing': {
        'original': ['tec029'],  # COPV (industrial composite pressure vessel)
        'improved': [],
        'source': 'Aerospace COPV industrial',
    },
    'heat_radiator': {
        'original': ['tec039'],  # Aluminum fin radiator (industrial)
        'improved': ['tec037', 'tec023'],  # Cu heat pipe + Graphene supercap
        'source': 'Industrial Al fin radiator; advanced heat pipe',
    },

    # === Cooling ===
    'radiator': {
        'original': ['tec039', 'tec037'],  # Al fin + Cu heat pipe
        'improved': ['tec023'],
        'source': 'Industrial Al fin + Cu heat pipe; graphene enhanced',
    },
    'radiator_front': {
        'original': ['tec039'],
        'improved': ['tec023'],
        'source': 'Industrial Al fin front',
    },
    'fan_helmet': {
        'original': ['tec036'],  # Maxon EC brushless fan (commercial)
        'improved': [],
        'source': 'Maxon EC brushless industrial fan',
    },
    'heat_pipes': {
        'original': ['tec037'],  # Cu heat pipe (industrial)
        'improved': ['tec023'],
        'source': 'Industrial copper heat pipe; graphene enhanced',
    },
    'pcm_block': {
        'original': ['tec038'],  # PCM RT35 Paraffin (industrial Rubitherm)
        'improved': [],
        'source': 'Rubitherm RT35 industrial PCM',
    },
    'thermal_paste': {
        'original': ['tec040'],  # Arctic Silver (commercial)
        'improved': [],
        'source': 'Arctic Silver commercial thermal paste',
    },

    # === Buffer / Energy storage ===
    'm_rgo_supercaps': {
        'original': ['tec010'],  # M-rGO Supercapacitor (Monash 2025)
        'improved': ['tec022', 'tec023'],  # Al-graphene + Graphene supercap
        'source': 'M-rGO industrial supercap; Al-graphene 250k cycles',
    },
    'solid_state_battery': {
        'original': ['tec010'],
        'improved': ['tec022', 'tec023'],
        'source': 'Industrial solid-state battery; Al-graphene 2026',
    },

    # === Hydraulic actuators ===
    'hydraulic_pump': {
        'original': ['tec025'],  # Industrial hydraulic pump (Bosch)
        'improved': [],
        'source': 'Bosch industrial hydraulic pump',
    },
    'hydraulic_reservoir': {
        'original': ['tec029'],  # COPV pressure vessel
        'improved': [],
        'source': 'Industrial COPV reservoir',
    },
    'hydraulic_valves': {
        'original': [],
        'improved': [],
        'source': 'Industrial hydraulic valves (Bosch)',
    },
    'hydraulic_manifold': {
        'original': [],
        'improved': [],
        'source': 'Industrial hydraulic manifold',
    },
    'hydraulic_cylinder_aerial': {
        'original': ['tec005'],  # McKibben hydraulic
        'improved': ['tec004'],
        'source': 'Industrial hydraulic cylinder; HALVE',
    },
    'brushless_motor_lift_fan': {
        'original': ['tec036'],  # Maxon EC brushless
        'improved': [],
        'source': 'Maxon industrial BLDC',
    },
    'servo_control_surface': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Industrial servo (Hitec)',
    },
    'track_drive_motor_heavy': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Industrial track drive motor',
    },
    'turret_rotation_ring': {
        'original': [],
        'improved': [],
        'source': 'Industrial turret ring (Abrams)',
    },
    'arm_cylinder_heavy': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial hydraulic cylinder; HALVE',
    },
    'leg_cylinder_massive': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial hydraulic cylinder',
    },
    'plasma_cannon_actuator': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial actuator',
    },
    'leg_cylinder_quadruped': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial quadruped hydraulic',
    },
    'claw_cylinder': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial claw cylinder',
    },
    'wheel_hub_motor': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Industrial hub motor (Protean)',
    },
    'joint_cylinder_serpentine': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial serpentine cylinder',
    },
    'jaw_actuator': {
        'original': ['tec005'],
        'improved': ['tec004'],
        'source': 'Industrial jaw actuator',
    },
    'propulsion_pump_large': {
        'original': [],
        'improved': [],
        'source': 'Industrial marine propulsion pump',
    },

    # === SMA / TCP / HALVE / TSA ===
    'sma_nitinol': {
        'original': ['tec020'],  # TCP-PEEK-CF Flex Bearings (industrial)
        'improved': ['tec004'],  # HALVE ETH 2024
        'source': 'Industrial Nitinol SMA (Memry); HALVE ETH 2024 advanced',
    },
    'tcp_peek': {
        'original': ['tec020'],
        'improved': ['tec004'],
        'source': 'Industrial TCP-PEEK-CF; HALVE',
    },
    'tsa_bldc_peek': {
        'original': ['tec020'],
        'improved': ['tec004'],
        'source': 'Industrial TSA; HALVE',
    },
    'halve_knee': {
        'original': ['tec004'],  # HALVE ETH 2024 (this IS the cutting edge)
        'improved': [],
        'source': 'ETH Zurich 2024 HALVE',
    },
    'halve_ankle': {
        'original': ['tec004'],
        'improved': [],
        'source': 'ETH Zurich 2024 HALVE',
    },
    'halve_wrist': {
        'original': ['tec004'],
        'improved': [],
        'source': 'ETH Zurich 2024 HALVE',
    },
    'halve_shoulder': {
        'original': ['tec004'],
        'improved': [],
        'source': 'ETH Zurich 2024 HALVE',
    },
    'halve_hip': {
        'original': ['tec004'],
        'improved': [],
        'source': 'ETH Zurich 2024 HALVE',
    },

    # === Sensors ===
    'imu': {
        'original': ['tec049'],  # BNO085 IMU (Hillcrest Commercial)
        'improved': [],
        'source': 'Hillcrest BNO085 commercial IMU',
    },
    'gps_antenna': {
        'original': ['tec032'],  # u-blox NEO-M9N (commercial)
        'improved': [],
        'source': 'u-blox NEO-M9N commercial GPS',
    },
    'ir_cameras': {
        'original': ['tec050'],  # FLIR Lepton 3.5 (commercial)
        'improved': [],
        'source': 'FLIR Lepton 3.5 commercial',
    },
    'lidar': {
        'original': ['tec051'],  # Velodyne Puck (industrial LiDAR)
        'improved': ['tec030'],  # 3D LiDAR 905nm 200m (advanced)
        'source': 'Velodyne Puck industrial LiDAR; advanced 3D LiDAR',
    },
    'microphones': {
        'original': ['tec052'],  # MEMS Microphone (Knowles commercial)
        'improved': [],
        'source': 'Knowles MEMS microphone commercial',
    },
    'proximity_palms': {
        'original': ['tec053'],  # Capacitive Proximity (commercial)
        'improved': [],
        'source': 'Capacitive proximity sensor commercial',
    },
    'ultrasonic_mics': {
        'original': ['tec054'],  # Maxbotix Ultrasonic (commercial)
        'improved': [],
        'source': 'Maxbotix ultrasonic commercial',
    },

    # === Communication ===
    'gps_module': {
        'original': ['tec032'],
        'improved': [],
        'source': 'u-blox NEO-M9N commercial',
    },
    'iff_transponder': {
        'original': ['tec033'],  # AN/APX-119 (BAE military)
        'improved': [],
        'source': 'BAE Systems AN/APX-119 military IFF',
    },
    'iridium_sat': {
        'original': ['tec034'],  # Iridium SBD 9602 (commercial satellite)
        'improved': [],
        'source': 'Iridium SBD 9602 commercial satellite',
    },
    'xbee_zigbee': {
        'original': ['tec035'],  # Digi XBee S2C (commercial)
        'improved': ['tec015'],  # Si-фотоника 200 Gbit/s (advanced)
        'source': 'Digi XBee commercial; Si-photonics advanced',
    },
    'antenna_array': {
        'original': ['tec031'],  # AESA Radar (industrial)
        'improved': ['tec015'],
        'source': 'AESA radar industrial; Si-photonics',
    },

    # === Weapons ===
    'primary': {
        'original': ['tec026'],  # M134 Minigun (Dillon Aero)
        'improved': ['tec027', 'tec028'],  # M-25 Plasma + ФЛ-4H DEW
        'source': 'Dillon Aero M134 industrial; Westinghouse M-25 plasma + ФЛ-4H laser',
    },
    'secondary': {
        'original': ['tec026'],
        'improved': ['tec027'],
        'source': 'Dillon Aero industrial; plasma upgrade',
    },
    'melee': {
        'original': [],
        'improved': [],
        'source': 'Industrial combat knife (no tech id)',
    },
    'ni63_betavoltaic': {
        'original': ['tec007'],  # Ni-63 Betavoltaic 4H-SiC (Widetronix)
        'improved': ['tec016'],  # 4H-SiC Betavoltaic (advanced)
        'source': 'Widetronix Ni-63 betavoltaic commercial; 4H-SiC advanced',
    },
    'micro_servo_aerostat': {
        'original': ['tec036'],  # Maxon EC brushless
        'improved': [],
        'source': 'Hitec industrial micro servo',
    },
    'micro_brushless_aerostat': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Maxon industrial micro BLDC',
    },
    'ducted_fan_motor': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Industrial ducted fan (Hobbyking)',
    },
    'turret_servo_weapon': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Industrial turret servo',
    },
    'trigger_actuator': {
        'original': ['tec036'],
        'improved': [],
        'source': 'Industrial trigger solenoid',
    },
    'primary_m25_plasma': {
        'original': ['tec027'],  # M-25 Plasma Rifle (Westinghouse)
        'improved': ['tec028'],  # ФЛ-4H 3-channel DEW (Alice's upgrade)
        'source': 'Westinghouse M-25 industrial plasma; ФЛ-4H DEW advanced',
    },

    # === Vehicle components ===
    'track_suspension': {
        'original': ['tec025'],  # Rolls-Royce LiftSystem (industrial)
        'improved': [],
        'source': 'Rolls-Royce industrial track suspension',
    },
    'turret': {
        'original': [],
        'improved': [],
        'source': 'Industrial RHA turret',
    },
    'fuselage': {
        'original': [],
        'improved': [],
        'source': 'Industrial aircraft fuselage',
    },
    'wings': {
        'original': [],
        'improved': [],
        'source': 'Industrial aircraft wings',
    },
    'tail_boom': {
        'original': [],
        'improved': [],
        'source': 'Industrial helicopter tail',
    },

    # === Bone implants / structural ===
    'femur': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant (no specific tech, material-based)',
    },
    'humerus': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'tibia': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'radius_ulna': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'ribcage': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'spinal_rod': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'spine': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'pelvis': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'skull': {
        'original': [],
        'improved': [],
        'source': 'Ti-6Al-4V implant',
    },
    'ball_socket': {
        'original': ['tec020'],  # TCP-PEEK-CF Flex Bearings
        'improved': [],
        'source': 'Industrial hip joint flex bearings',
    },
    'knee_joint': {
        'original': ['tec020'],
        'improved': [],
        'source': 'Industrial knee prosthesis',
    },
    'frame': {
        'original': [],
        'improved': [],
        'source': 'Industrial structural frame',
    },
    'hull': {
        'original': [],
        'improved': [],
        'source': 'Industrial ship hull',
    },
    'tank_hull': {
        'original': ['tec017'],  # W-Ni-Fe γ-screen (radiation shield industrial)
        'improved': [],
        'source': 'Industrial RHA + Chobham',
    },
    'riveted_frame': {
        'original': [],
        'improved': [],
        'source': 'Industrial riveted frame',
    },

    # === Armor ===
    'back': {  # comp004 armor
        'original': ['tec017'],  # W-Ni-Fe γ-screen (armor industrial)
        'improved': [],
        'source': 'NIJ Standard-0101.06 body armor',
    },
    'chest': {  # comp005 armor
        'original': ['tec017'],
        'improved': [],
        'source': 'NIJ Standard-0101.06 body armor',
    },
    'limbs': {  # comp006 armor
        'original': ['tec017'],
        'improved': [],
        'source': 'NIJ limb armor',
    },

    # === Skin covering ===
    'face_skin': {
        'original': [],
        'improved': [],
        'source': 'Smooth-On Ecoflex industrial FX silicone',
    },
    'foot_soles': {
        'original': [],
        'improved': [],
        'source': 'Industrial footwear silicone',
    },
    'limbs_skin': {
        'original': [],
        'improved': [],
        'source': 'Industrial prosthetic skin',
    },
    'palms': {
        'original': [],
        'improved': [],
        'source': 'Industrial silicone palm',
    },
    'scalp': {
        'original': [],
        'improved': [],
        'source': 'Industrial silicone scalp',
    },

    # === Fasteners / Misc ===
    'fastener': {
        'original': [],
        'improved': [],
        'source': 'ISO 4014 industrial fasteners',
    },
    'weld_seal': {
        'original': ['tec019'],  # PCTFE Seals (industrial)
        'improved': [],
        'source': 'Honeywell PCTFE industrial seals',
    },
    'bolt': {
        'original': [],
        'improved': [],
        'source': 'ISO 4014 industrial bolts',
    },
    'perimeter_fastener': {
        'original': [],
        'improved': [],
        'source': 'Industrial perimeter fastener',
    },
    'damper': {
        'original': [],
        'improved': [],
        'source': 'Industrial damper',
    },
    'ammo': {
        'original': [],
        'improved': [],
        'source': 'NATO 5.56 industrial ammo',
    },
    'loading_drive': {
        'original': [],
        'improved': [],
        'source': 'Industrial loading drive',
    },
    'enclosure': {
        'original': [],
        'improved': [],
        'source': 'Industrial IP67 enclosure',
    },
    'optics': {
        'original': [],
        'improved': [],
        'source': 'SCHOTT industrial optics',
    },
    'junction_box': {
        'original': [],
        'improved': [],
        'source': 'Industrial junction box',
    },
    'cable_gland': {
        'original': ['tec019'],  # PCTFE
        'improved': [],
        'source': 'Lapp industrial cable gland',
    },
    'pump': {
        'original': [],
        'improved': [],
        'source': 'Industrial pump',
    },
    'coolant_tube': {
        'original': ['tec019'],
        'improved': [],
        'source': 'Industrial coolant tube',
    },
    'coolant_fluid': {
        'original': [],
        'improved': [],
        'source': '3M Novec industrial coolant',
    },
    'adhesive': {
        'original': [],
        'improved': [],
        'source': 'Loctite industrial adhesive',
    },
    'mounting_bracket': {
        'original': [],
        'improved': [],
        'source': 'Industrial mounting bracket',
    },
    'bearing': {
        'original': [],
        'improved': [],
        'source': 'Sandvik WC-Co industrial bearing',
    },
    'controller': {
        'original': [],
        'improved': [],
        'source': 'Industrial PCB controller',
    },
    'pcb_carrier': {
        'original': [],
        'improved': [],
        'source': 'Industrial PCB carrier',
    },
    'heatsink': {
        'original': ['tec037'],
        'improved': ['tec023'],
        'source': 'Industrial Cu heat sink; graphene',
    },
    'signal_connector': {
        'original': [],
        'improved': [],
        'source': 'MIL-DTL-38999 industrial connector',
    },
    'power_connector': {
        'original': [],
        'improved': [],
        'source': 'Industrial power connector',
    },
    'calibration_mass': {
        'original': [],
        'improved': [],
        'source': 'Industrial calibration mass',
    },

    # === Interconnect ===
    'power_bus_bar': {
        'original': [],
        'improved': ['tec015'],  # Si-photonics for high-speed bus
        'source': 'Industrial Cu bus bar; Si-photonics advanced',
    },
    'hydraulic_hose': {
        'original': ['tec019'],
        'improved': [],
        'source': 'Parker industrial hydraulic hose',
    },
    'data_connectors': {
        'original': [],
        'improved': ['tec015'],
        'source': 'MIL-DTL-38999 industrial; Si-photonics advanced',
    },
    'wiring_harness': {
        'original': [],
        'improved': ['tec015'],
        'source': 'Industrial wiring harness; Si-photonics',
    },
    'rf_cable': {
        'original': [],
        'improved': ['tec015'],
        'source': 'Industrial RF cable; Si-photonics',
    },
    'module_enclosure': {
        'original': [],
        'improved': [],
        'source': 'Industrial IP67 enclosure',
    },
    'signal_cable': {
        'original': [],
        'improved': ['tec015'],
        'source': 'Industrial signal cable; Si-photonics',
    },
}


def get_tech_standards(component_name):
    """Find industrial + best tech standards for a component by its name."""
    name_lower = component_name.lower()
    sorted_patterns = sorted(TECH_STANDARDS.keys(), key=len, reverse=True)
    for pattern in sorted_patterns:
        if pattern in name_lower:
            return TECH_STANDARDS[pattern]
    return None


def fix_components_with_tech_standards(archive):
    """Update original_technology_ids + improved_technology_ids."""
    print('=== Updating components with industrial/best tech standards ===')
    comps = archive['registries']['reg_components']['records']

    updated = 0
    unmatched = []
    for c in comps:
        name = c.get('name', '')
        standards = get_tech_standards(name)
        if not standards:
            unmatched.append((c.get('id'), name))
            continue

        # Preserve v2.5.10 values
        pre_v2_5_11_original = c.get('original_technology_ids', [])
        pre_v2_5_11_improved = c.get('improved_technology_ids', [])

        # Apply tech standards
        c['original_technology_ids'] = standards['original']
        c['improved_technology_ids'] = standards['improved']
        c['pre_v2_5_11_original_tech'] = pre_v2_5_11_original
        c['pre_v2_5_11_improved_tech'] = pre_v2_5_11_improved
        c['tech_source_v2_5_11'] = standards['source']
        c['fix_v2_5_11_applied'] = True
        c['fix_v2_5_11_logic'] = (
            'original_technology_ids = INDUSTRIAL PRODUCTION technologies '
            '(commercial products used in industry); '
            'improved_technology_ids = BEST POSSIBLE (next-gen / Skynet upgrades)'
        )
        updated += 1

    print(f'  ✓ Updated {updated} components with industrial/best tech standards')
    print(f'  ⚠ Unmatched (no tech rule): {len(unmatched)}')
    if unmatched[:5]:
        print(f'    Examples: {unmatched[:5]}')
    return updated, unmatched


def main():
    print('=' * 80)
    print('INDUSTRIAL/BEST TECH STANDARDS v2.5.11')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()
    print('Logic:')
    print('  original_technology_ids = INDUSTRIAL PRODUCTION technologies')
    print('    (commercial products used in industry for this component type)')
    print('  improved_technology_ids = BEST POSSIBLE technologies')
    print('    (next-gen / cutting-edge / Skynet upgrades)')
    print()
    print('Sources:')
    print('  - Festo DMSP/MAS (industrial McKibben PAM)')
    print('  - BrainChip Akida AKD1000 (commercial neuromorphic)')
    print('  - NASA ASC-e Stirling (industrial space missions)')
    print('  - Ceres Power SOFC (commercial fuel cell)')
    print('  - FLIR Lepton 3.5 (commercial thermal camera)')
    print('  - u-blox NEO-M9N (commercial GPS)')
    print('  - Velodyne Puck (industrial LiDAR)')
    print('  - Dillon Aero M134 (commercial minigun)')
    print('  - BAE Systems AN/APX-119 (military IFF)')
    print('  - Iridium SBD 9602 (commercial satellite)')
    print()

    archive = load_archive()
    updated, unmatched = fix_components_with_tech_standards(archive)

    print()
    save_archive(archive, 'v2.5.11')

    # Show samples
    print()
    print('=== EXAMPLES ===')
    comps = archive['registries']['reg_components']['records']
    for cid in ['comp061', 'comp042', 'comp047', 'comp051', 'comp100']:
        c = next((c for c in comps if c.get('id') == cid), None)
        if c:
            print(f'\n{cid} ({c.get("name","?")}):')
            print(f'  tech_source: {c.get("tech_source_v2_5_11","?")}')
            print(f'  original (industrial): {c.get("original_technology_ids",[])}')
            print(f'  improved (best): {c.get("improved_technology_ids",[])}')


if __name__ == '__main__':
    main()
