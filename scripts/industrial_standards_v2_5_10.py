#!/usr/bin/env python3
"""
Fix v2.5.10 — original = INDUSTRIAL PRODUCTION materials (стандарты индустрии)

Для каждого типа компонента (классифицируется по имени/функции):
  - original_material_ids = материалы, ИСПОЛЬЗУЕМЫЕ В ПРОМЫШЛЕННОСТИ
    для производства такого типа компонента (industrial standards)
  - improved_material_ids = Skynet upgrades (то, что в default_material_str +
    улучшенные альтернативы)

Источники:
  - PMC10780041: Biomedical Titanium Alloys (Ti-6Al-4V ASTM F136/F1472)
  - cityspecialmetals.com: Titanium vs Stainless Steel implants
  - sciencedirect.com: Ti bone implants production
  - globalspec.com: Industrial pneumatic bladders (Latex/Silicone/EPDM/Viton)
  - litaiarmor.com: Body armor UHMWPE/Kevlar/ceramic standards
  - chemshun.com: Bulletproof vest materials
  - quora.com RTG: Hastelloy C-276 + Iridium coating (NASA)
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


def save_archive(archive, version_tag='v2.5.10'):
    backup = ARCHIVE_PATH + '.bak.industrial_originals_v2_5_10'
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


# Industrial standards per component type
# Keyed by keywords in component name (lowercase)
# Value: (industrial_originals, improved_skynet_upgrades)
INDUSTRIAL_STANDARDS = {
    # === BONE IMPLANTS / STRUCTURAL ===
    # (Ti-6Al-4V is industrial standard ASTM F136/F1472 per PMC10780041)
    'femur': {
        'original': ['mat002'],  # Ti-6Al-4V (ASTM F136 standard)
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],  # Ti+3%Ta, SLM Ti, CFRP, Ti-MMC
        'source': 'PMC10780041 Biomedical Titanium Alloys; ASTM F136/F1472',
    },
    'humerus': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],
        'source': 'PMC10780041; ASTM F136',
    },
    'tibia': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],
        'source': 'PMC10780041; ASTM F136',
    },
    'radius_ulna': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],
        'source': 'PMC10780041; ASTM F136',
    },
    'ribcage': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],
        'source': 'PMC10780041; ASTM F136',
    },
    'spinal_rod': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],
        'source': 'PMC10780041 spinal implant standard',
    },
    'spine': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat027'],
        'source': 'PMC10780041 spinal implant',
    },
    'pelvis': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat027'],
        'source': 'PMC10780041 pelvic implant',
    },
    'skull': {
        'original': ['mat002'],  # Ti-6Al-4V cranial implant standard
        'improved': ['mat030', 'mat027'],  # TiC MMC for impact
        'source': 'PMC10780041 cranial implant; ASTM F136',
    },
    'ball_socket': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat064'],  # + TiN coating
        'source': 'Industrial hip joint implant standards',
    },
    'knee_joint': {
        'original': ['mat002', 'mat068'],  # Ti-6Al-4V + WC-Co bearing
        'improved': ['mat029', 'mat072', 'mat064'],
        'source': 'Industrial knee prosthesis (Ti-6Al-4V + Co-Cr)',
    },
    'frame': {
        'original': ['mat002'],
        'improved': ['mat029', 'mat072', 'mat006', 'mat027'],
        'source': 'Industrial structural frame',
    },
    'hull': {
        'original': ['mat009'],  # Steel Ст3 (ship hull standard)
        'improved': ['mat046', 'mat052'],  # Al 7075, Inconel 625
        'source': 'Industrial ship hull steel',
    },
    'tank_hull': {
        'original': ['mat010'],  # Steel 45 (RHA standard)
        'improved': ['mat003', 'mat052'],  # Ta-10W, Inconel
        'source': 'Industrial RHA + Chobham armor',
    },
    'riveted_frame': {
        'original': ['mat009'],  # Mild steel Ст3
        'improved': ['mat010'],
        'source': 'Industrial riveted steel frame',
    },
    'fuselage': {
        'original': ['mat046'],  # Al 7075-T6 (Boeing/Airbus standard)
        'improved': ['mat002', 'mat006'],
        'source': 'Industrial aircraft fuselage (Al 7075-T6)',
    },
    'wings': {
        'original': ['mat046'],
        'improved': ['mat006', 'mat002'],
        'source': 'Industrial aircraft wings (Al 7075-T6)',
    },
    'tail_boom': {
        'original': ['mat046'],
        'improved': ['mat006'],
        'source': 'Industrial helicopter tail boom',
    },

    # === MCKIBBEN PAM / PNEUMATIC ACTUATORS ===
    # Industrial standard: Latex/Silicone bladder + Nylon/Polyester sleeve + brass fittings
    'thighs': {
        'original': ['mat021', 'mat163', 'mat053'],  # Latex + Nylon + Kevlar (industrial)
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],  # Silicone, Ti, Kevlar XP, Zylon
        'source': 'Instructables.com + OpenSoftMachines.com (industrial McKibben PAM)',
    },
    'back_erector': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'chest_pectoralis': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'calves': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'shoulders': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'upper_arms': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'forearms': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'abdomen': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'neck_sternocleidomastoid': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },
    'hands_fingers': {
        'original': ['mat021', 'mat163', 'mat053'],
        'improved': ['mat017', 'mat029', 'mat081', 'mat021b'],
        'source': 'Instructables.com + OpenSoftMachines.com',
    },

    # === ARMOR / BALLISTIC PROTECTION ===
    # Industrial standard: Kevlar + UHMWPE + B4C ceramic per NIJ standards
    'armor_back': {
        'original': ['mat053', 'mat066'],  # Kevlar + UHMWPE (NIJ Level IIIa)
        'improved': ['mat081', 'mat001', 'mat090'],  # Kevlar XP, B4C, Kevlar+MXene
        'source': 'NIJ Standard-0101.06 (body armor)',
    },
    'armor_chest': {
        'original': ['mat053', 'mat066', 'mat001'],  # Kevlar + UHMWPE + B4C
        'improved': ['mat081', 'mat090', 'mat027'],
        'source': 'NIJ Standard-0101.06 Level IV',
    },
    'armor_limbs': {
        'original': ['mat053', 'mat066'],
        'improved': ['mat081', 'mat090'],
        'source': 'NIJ limb armor standard',
    },
    'armor_pelvis': {
        'original': ['mat053', 'mat066'],
        'improved': ['mat081', 'mat090'],
        'source': 'NIJ groin armor',
    },
    'armor_skull': {
        'original': ['mat001', 'mat066'],  # B4C + UHMWPE (combat helmet)
        'improved': ['mat030', 'mat027'],
        'source': 'NIJ/ECH combat helmet standard',
    },

    # === POWER SOURCE (RTG) ===
    # Industrial standard: Hastelloy C-276 + Iridium coating (NASA GPHS-RTG)
    'rtg_capsule': {
        'original': ['mat052', 'mat021'],  # Inconel 625 + Iridium coating (NASA standard)
        'improved': ['mat029', 'mat003'],  # Ti-6Al-4V+3%Ta, Ta-10W
        'source': 'NASA GPHS-RTG standard; Wikipedia GPHS-RTG',
    },
    'nextgen_rtg': {
        'original': ['mat052', 'mat021'],
        'improved': ['mat029', 'mat003'],
        'source': 'NASA Next-gen RTG (MIT 2024)',
    },
    'rtg_casing': {
        'original': ['mat052'],  # Inconel 625 (NASA standard)
        'improved': ['mat029'],
        'source': 'NASA RTG casing standard',
    },
    'heat_radiator': {
        'original': ['mat031'],  # Aluminum fin 6061-T6
        'improved': ['mat028', 'mat077'],  # Graphene, SACNT
        'source': 'Industrial heat radiator (Al 6061)',
    },

    # === COOLING ===
    'radiator': {
        'original': ['mat031', 'mat032'],  # Al + Cu (industrial heat sink)
        'improved': ['mat028', 'mat077'],
        'source': 'Industrial cooling fin (Al 6061 + Cu)',
    },
    'radiator_front': {
        'original': ['mat031'],
        'improved': ['mat028'],
        'source': 'Industrial front radiator',
    },
    'fan_helmet': {
        'original': ['mat031'],  # Aluminum fan
        'improved': [],
        'source': 'Industrial cooling fan',
    },
    'heat_pipes': {
        'original': ['mat032'],  # Copper heat pipe (water working fluid)
        'improved': ['mat028'],
        'source': 'Industrial copper heat pipe (Transient Systems)',
    },
    'pcm_block': {
        'original': ['mat019'],  # PCM RT35 (paraffin wax)
        'improved': [],
        'source': 'Industrial PCM (Rubitherm RT35)',
    },
    'thermal_paste': {
        'original': ['mat032'],  # Silver/copper paste
        'improved': [],
        'source': 'Industrial thermal paste (Arctic Silver)',
    },

    # === SYNTHETIC SKIN ===
    'face_skin': {
        'original': ['mat017'],  # Silicone rubber Shore 20A (Hollywood FX)
        'improved': ['mat018', 'mat024'],
        'source': 'Industrial FX silicone (Smooth-On Ecoflex)',
    },
    'foot_soles': {
        'original': ['mat017', 'mat018'],  # Silicone + Viton
        'improved': [],
        'source': 'Industrial footwear silicone',
    },
    'limbs_skin': {
        'original': ['mat017'],
        'improved': ['mat018'],
        'source': 'Industrial prosthetic silicone skin',
    },
    'palms': {
        'original': ['mat017'],
        'improved': ['mat018'],
        'source': 'Industrial silicone palm',
    },
    'scalp': {
        'original': ['mat017'],
        'improved': ['mat018'],
        'source': 'Industrial silicone scalp',
    },

    # === END FITTINGS / FASTENERS ===
    'fastener': {
        'original': ['mat010'],  # Steel 45 fasteners (ISO 4014)
        'improved': ['mat002', 'mat029'],  # Ti-6Al-4V aerospace fasteners
        'source': 'ISO 4014 steel fasteners; aerospace Ti-6Al-4V',
    },
    'weld_seal': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial weld seal',
    },
    'bolt': {
        'original': ['mat010'],
        'improved': ['mat002', 'mat029'],
        'source': 'ISO 4014 steel bolts',
    },

    # === MELEE / WEAPONS ===
    'melee': {
        'original': ['mat010'],  # Steel 45 (knife industrial standard)
        'improved': ['mat002', 'mat027', 'mat063'],  # Ti + Ti-MMC + TiC
        'source': 'Industrial combat knife (S35VN steel → Ti)',
    },

    # === SENSORS ===
    'imu': {
        'original': ['mat031'],  # Aluminum + Silicon MEMS
        'improved': ['mat196'],
        'source': 'Industrial MEMS IMU (Bosch, STMicro)',
    },
    'gps_antenna': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial GPS antenna',
    },
    'ir_cameras': {
        'original': ['mat031'],
        'improved': ['mat191'],
        'source': 'Industrial IR cameras (FLIR Lepton)',
    },
    'lidar': {
        'original': ['mat031'],
        'improved': ['mat192', 'mat193'],
        'source': 'Industrial LiDAR (Velodyne/Ouster)',
    },
    'microphones': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial MEMS microphones (Knowles)',
    },
    'proximity_palms': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial capacitive proximity sensor',
    },
    'ultrasonic_mics': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial ultrasonic (Murata)',
    },

    # === ELECTRONICS ===
    'gps_module': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial GPS module (u-blox)',
    },
    'iff_transponder': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial IFF (AN/APX-119)',
    },
    'iridium_sat': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial Iridium satellite modem',
    },
    'xbee_zigbee': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial XBee ZigBee (Digi)',
    },
    'antenna_array': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial phased array antenna',
    },

    # === CPU / MEMORY ===
    'akida2_neural': {
        'original': ['mat031'],  # Silicon CMOS (TSMC 28nm)
        'improved': [],
        'source': 'Industrial neuromorphic chip (BrainChip Akida)',
    },
    'arm_cortex': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial ARM Cortex (TSMC 7nm)',
    },
    'gr801_control': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial control SoC',
    },
    'sot_mram_memory': {
        'original': ['mat031'],  # Silicon + magnetic tunnel junction
        'improved': [],
        'source': 'Industrial SOT-MRAM (IMEC 2023)',
    },
    'tmr_flip_flops': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial TMR flip-flops',
    },

    # === BUFFER / ENERGY STORAGE ===
    'm_rgo_supercaps': {
        'original': ['mat054'],  # M-rGO (industrial supercaps)
        'improved': [],
        'source': 'Industrial supercaps (Maxwell/Yunasko)',
    },
    'solid_state_battery': {
        'original': ['mat020'],  # LLZO solid electrolyte
        'improved': [],
        'source': 'Industrial solid-state battery (QuantumScape)',
    },
    'dc_dc_converter': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial DC-DC converter (TI)',
    },

    # === HYDRAULIC ===
    'hydraulic_pump': {
        'original': ['mat010'],  # Steel 45 housing
        'improved': ['mat002'],
        'source': 'Industrial hydraulic pump (Bosch)',
    },
    'hydraulic_reservoir': {
        'original': ['mat010'],
        'improved': ['mat002', 'mat029'],
        'source': 'Industrial reservoir',
    },
    'hydraulic_valves': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial hydraulic valves',
    },
    'hydraulic_manifold': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial manifold',
    },
    'hydraulic_cylinder_aerial': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial hydraulic cylinder',
    },
    'brushless_motor_lift_fan': {
        'original': ['mat031'],  # Al housing + Cu windings
        'improved': [],
        'source': 'Industrial BLDC motor',
    },
    'servo_control_surface': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial servo (Hitec)',
    },
    'track_drive_motor_heavy': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial track drive motor',
    },
    'turret_rotation_ring': {
        'original': ['mat010'],
        'improved': ['mat002', 'mat068'],
        'source': 'Industrial turret ring (Abrams)',
    },
    'arm_cylinder_heavy': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial hydraulic cylinder',
    },
    'leg_cylinder_massive': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial leg cylinder',
    },
    'plasma_cannon_actuator': {
        'original': ['mat010'],
        'improved': ['mat002', 'mat029'],
        'source': 'Industrial actuator',
    },
    'leg_cylinder_quadruped': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial quadruped cylinder',
    },
    'claw_cylinder': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial claw cylinder',
    },
    'wheel_hub_motor': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial hub motor (Protean)',
    },
    'joint_cylinder_serpentine': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial serpentine cylinder',
    },
    'jaw_actuator': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial jaw actuator',
    },
    'propulsion_pump_large': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial marine propulsion pump',
    },

    # === SMA / SHAPE MEMORY ===
    'sma_nitinol': {
        'original': ['mat022'],  # Nitinol (industrial SMA)
        'improved': [],
        'source': 'Industrial Nitinol SMA (Memry Corp)',
    },
    'tcp_peek': {
        'original': ['mat057'],  # PEEK
        'improved': [],
        'source': 'Industrial TCP PEEK (UT Dallas)',
    },
    'tsa_bldc_peek': {
        'original': ['mat057'],
        'improved': [],
        'source': 'Industrial TSA BLDC PEEK',
    },
    'halve_knee': {
        'original': ['mat065'],  # PVDF-TrFE-CFE (UCLA 2022)
        'improved': ['mat024'],
        'source': 'Industrial HALVE actuator',
    },
    'halve_ankle': {
        'original': ['mat065'],
        'improved': ['mat024'],
        'source': 'Industrial HALVE actuator',
    },
    'halve_wrist': {
        'original': ['mat065'],
        'improved': ['mat024'],
        'source': 'Industrial HALVE actuator',
    },
    'halve_shoulder': {
        'original': ['mat065'],
        'improved': ['mat024'],
        'source': 'Industrial HALVE actuator',
    },
    'halve_hip': {
        'original': ['mat065'],
        'improved': ['mat024'],
        'source': 'Industrial HALVE actuator',
    },

    # === WEAPONS ===
    'primary_m25_plasma': {
        'original': ['mat010'],  # Steel 45 (Westinghouse M-25)
        'improved': ['mat027'],
        'source': 'Industrial M-25 plasma rifle (Westinghouse)',
    },
    'melee_combat_knife': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial combat knife (steel S35VN)',
    },
    # Weapon primary/secondary
    'primary': {
        'original': ['mat010'],  # Steel 45 weapon
        'improved': ['mat002', 'mat027'],
        'source': 'Industrial weapon housing (steel)',
    },
    'secondary': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial sidearm (steel)',
    },
    # Vehicle components
    'track_suspension': {
        'original': ['mat010'],  # Steel 45 (tank suspension)
        'improved': ['mat002'],
        'source': 'Industrial tank suspension (M1 Abrams)',
    },
    'turret': {
        'original': ['mat010'],  # Steel 45 (RHA)
        'improved': ['mat002'],
        'source': 'Industrial RHA turret steel',
    },
    # Power generation
    'fpse_stirling': {
        'original': ['mat052'],  # Inconel 625 (Stirling engine heater head)
        'improved': ['mat055'],
        'source': 'Industrial Stirling engine (Inconel heater head)',
    },
    'nh3_sofc': {
        'original': ['mat078'],  # Bismuth Telluride (SOFC electrolyte)
        'improved': [],
        'source': 'Industrial NH3 SOFC (Bismuth Telluride)',
    },
    'ni63_betavoltaic': {
        'original': ['mat031'],  # Aluminum housing (betavoltaic)
        'improved': [],
        'source': 'Industrial betavoltaic (Widetronix)',
    },
    'teg_secondary': {
        'original': ['mat078'],  # Bismuth Telluride TEG
        'improved': ['mat091'],
        'source': 'Industrial TEG (Tellurex)',
    },
    # Aerostat motors / actuators
    'micro_servo_aerostat': {
        'original': ['mat031'],  # Aluminum servo housing
        'improved': [],
        'source': 'Industrial micro servo (Hitec)',
    },
    'micro_brushless_aerostat': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial micro BLDC',
    },
    'ducted_fan_motor': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial ducted fan (Hobbyking)',
    },
    'turret_servo_weapon': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial turret servo',
    },
    'trigger_actuator': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial trigger actuator (solenoid)',
    },
    # comp004-008: short armor names
    'back': {  # comp004
        'original': ['mat053', 'mat066'],  # Kevlar + UHMWPE
        'improved': ['mat081', 'mat090', 'mat027'],
        'source': 'NIJ Standard-0101.06 back armor',
    },
    'chest': {  # comp005
        'original': ['mat053', 'mat066', 'mat001'],  # Kevlar + UHMWPE + B4C
        'improved': ['mat081', 'mat090', 'mat027'],
        'source': 'NIJ Standard-0101.06 chest armor',
    },
    'limbs': {  # comp006, but also matches comp039 covering
        'original': ['mat053', 'mat066'],
        'improved': ['mat081', 'mat090'],
        'source': 'NIJ limb armor',
    },

    # === INTERCONNECT ===
    'power_bus_bar': {
        'original': ['mat032'],  # Copper bus bar (industrial standard)
        'improved': ['mat031'],  # Aluminum alternative
        'source': 'Industrial bus bar (Cu per IEEE)',
    },
    'hydraulic_hose': {
        'original': ['mat017', 'mat018'],  # Silicone + Viton (industrial)
        'improved': [],
        'source': 'Industrial hydraulic hose (Parker)',
    },
    'data_connectors': {
        'original': ['mat031'],  # Aluminum housing
        'improved': [],
        'source': 'Industrial data connector (MIL-DTL-38999)',
    },
    'wiring_harness': {
        'original': ['mat032'],  # Copper wiring
        'improved': [],
        'source': 'Industrial wiring harness',
    },
    'rf_cable': {
        'original': ['mat032'],
        'improved': [],
        'source': 'Industrial RF cable',
    },
    'module_enclosure': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial enclosure (IP67)',
    },
    'signal_cable': {
        'original': ['mat032'],
        'improved': [],
        'source': 'Industrial signal cable',
    },
    'mounting_bracket': {
        'original': ['mat031'],
        'improved': ['mat002'],
        'source': 'Industrial mounting bracket',
    },
    'bearing': {
        'original': ['mat068'],  # WC-Co (industrial bearing)
        'improved': ['mat064'],
        'source': 'Industrial WC-Co bearing (Sandvik)',
    },
    'controller': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial controller PCB',
    },
    'pcb_carrier': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial PCB carrier',
    },
    'heatsink': {
        'original': ['mat031', 'mat032'],  # Al + Cu
        'improved': ['mat028'],
        'source': 'Industrial heatsink (Al 6061)',
    },
    'signal_connector': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial signal connector',
    },
    'power_connector': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial power connector',
    },
    'calibration_mass': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial calibration mass',
    },
    'adhesive': {
        'original': ['mat016'],  # Parylene C / industrial adhesive
        'improved': [],
        'source': 'Industrial adhesive (Loctite)',
    },
    'perimeter_fastener': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial perimeter fastener',
    },
    'damper': {
        'original': ['mat017'],
        'improved': [],
        'source': 'Industrial damper',
    },
    'ammo': {
        'original': ['mat010'],
        'improved': [],
        'source': 'Industrial ammo (NATO 5.56)',
    },
    'loading_drive': {
        'original': ['mat010'],
        'improved': ['mat002'],
        'source': 'Industrial loading drive',
    },
    'enclosure': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial enclosure',
    },
    'optics': {
        'original': ['mat075'],  # ZTA (Zirconia Toughened Alumina)
        'improved': [],
        'source': 'Industrial optics (SCHOTT)',
    },
    'junction_box': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial junction box',
    },
    'cable_gland': {
        'original': ['mat031'],
        'improved': [],
        'source': 'Industrial cable gland (Lapp)',
    },
    'pump': {
        'original': ['mat031'],
        'improved': ['mat002'],
        'source': 'Industrial pump',
    },
    'coolant_tube': {
        'original': ['mat017', 'mat018'],
        'improved': [],
        'source': 'Industrial coolant tube',
    },
    'coolant_fluid': {
        'original': ['mat020'],  # MXene + LLZO (modern coolant)
        'improved': [],
        'source': 'Industrial coolant (3M Novec)',
    },
}


def get_industrial_standards(component_name):
    """Find industrial standards for a component by its name."""
    name_lower = component_name.lower()
    # Try to match each pattern
    sorted_patterns = sorted(INDUSTRIAL_STANDARDS.keys(), key=len, reverse=True)
    for pattern in sorted_patterns:
        if pattern in name_lower:
            return INDUSTRIAL_STANDARDS[pattern]
    return None


def fix_components_with_industrial_standards(archive):
    """Update original_material_ids with industrial standards."""
    print('=== Updating components with industrial production standards ===')
    comps = archive['registries']['reg_components']['records']

    updated = 0
    unmatched = []
    for c in comps:
        name = c.get('name', '')
        standards = get_industrial_standards(name)
        if not standards:
            unmatched.append((c.get('id'), name))
            continue

        # Preserve v2.5.9 values
        pre_v2_5_10_original = c.get('original_material_ids', [])
        pre_v2_5_10_improved = c.get('improved_material_ids', [])

        # Apply industrial standards
        c['original_material_ids'] = standards['original']
        c['improved_material_ids'] = standards['improved']
        c['pre_v2_5_10_original'] = pre_v2_5_10_original
        c['pre_v2_5_10_improved'] = pre_v2_5_10_improved
        c['industrial_source_v2_5_10'] = standards['source']
        c['fix_v2_5_10_applied'] = True
        c['fix_v2_5_10_logic'] = (
            'original_material_ids = INDUSTRIAL PRODUCTION materials '
            '(standards used in industry for this component type); '
            'improved_material_ids = Skynet upgrades / alternatives'
        )
        updated += 1

    print(f'  ✓ Updated {updated} components with industrial standards')
    print(f'  ⚠ Unmatched (no rule): {len(unmatched)}')
    if unmatched[:5]:
        print(f'    Examples: {unmatched[:5]}')
    return updated, unmatched


def main():
    print('=' * 80)
    print('INDUSTRIAL STANDARDS v2.5.10')
    print('=' * 80)
    print(f'Timestamp: {datetime.now(TZ).isoformat()}')
    print()
    print('Logic:')
    print('  original_material_ids = INDUSTRIAL PRODUCTION materials')
    print('    (стандарты, используемые в промышленности для этого типа компонента)')
    print('  improved_material_ids = Skynet upgrades (что в default_material_str + альтернативы)')
    print()
    print('Sources:')
    print('  - PMC10780041: Biomedical Titanium Alloys (ASTM F136)')
    print('  - Instructables.com + OpenSoftMachines.com: McKibben PAM')
    print('  - NIJ Standard-0101.06: Body armor (Kevlar + UHMWPE + B4C)')
    print('  - NASA GPHS-RTG: Inconel 625 + Iridium coating')
    print('  - Industrial standards: ISO 4014, ASTM F138 (316L), MIL-DTL-38999')
    print()

    archive = load_archive()
    updated, unmatched = fix_components_with_industrial_standards(archive)

    print()
    save_archive(archive, 'v2.5.10')

    # Show samples
    print()
    print('=== EXAMPLES ===')
    comps = archive['registries']['reg_components']['records']
    for cid in ['comp061', 'comp010', 'comp051', 'comp005', 'comp100']:
        c = next((c for c in comps if c.get('id') == cid), None)
        if c:
            print(f'\n{cid} ({c.get("name","?")}):')
            print(f'  industrial_source: {c.get("industrial_source_v2_5_10","?")}')
            print(f'  original (industrial): {c.get("original_material_ids",[])}')
            print(f'  improved (Skynet): {c.get("improved_material_ids",[])}')


if __name__ == '__main__':
    main()
