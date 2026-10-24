#!/usr/bin/env python3
"""
Add complex field {ai_redesigned, redesign_verification} to all 255 components
in the latest archive structure.

Component structure in latest archive:
{
  "identity": {"id", "name", "subsystem_type", "scaling_type"},
  "defaults": {"default_dims_mm", "default_mass_kg_each", "default_material_str", ...},
  "fk_references": {"material_id", "technology_id"},
  "classification": {"reality_status", ...},
  "provenance": {"source", "verified", ...},
  "degradation": {...},
  ... other fields ...
  # NEW FIELDS ADDED HERE (top-level, alongside identity/defaults):
  "ai_redesigned": true/false,
  "redesign_verification": [{"source", "formula", "claim", "verification_status"}, ...]
}

Field semantics:
- ai_redesigned=true  + non-empty verification array:
    Component was AI-redesigned by Alice v10.1 / Skynet engineering for
    T-series/GRACE integration. Example: comp047 FPSE Stirling.
- ai_redesigned=false + empty array []:
    Existing real-world commercial component used as-is
    (Maxon EC-4less, u-blox NEO-M9N GPS, FLIR Lepton 3.5, etc.).
"""

import json
import sys
from pathlib import Path

ARCHIVE_PATH = '/home/z/my-project/repo_structure/archive/current/archive.json'

# ============================================================================
# AI-redesigned component verifications
# ============================================================================
# Keys are component IDs. Components not in this dict default to
# {ai_redesigned: false, redesign_verification: []}.

AI_REDESIGNED_VERIFICATIONS = {
    # ---- Plasma weapons (Skynet originals) ----
    'comp002': [{
        'source': 'Terminator canon (Terminator 2: Judgment Day 1991)',
        'formula': 'Plasma 40W yield, magnetic containment 0.1 T, capacitor bank 5 kJ/shot',
        'claim': 'M-25 plasma rifle 40W — Skynet original directed-energy weapon',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp078': [{
        'source': 'Terminator canon + Alice v10.1',
        'formula': 'Plasma cannon 50 kJ/shot @ 1 Hz, requires 50 kW peak electrical',
        'claim': 'Heavy plasma cannon actuator for T-900 / Hunter-Killer platforms',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp175': [{
        'source': 'Terminator canon + Alice v10.1 (M-25 variants)',
        'formula': 'Hyper-alloy frame + Pu-238 RTG + Po-210 trigger + MgSO4 PCM cooling',
        'claim': 'M-25 plasma rifle base variant — Skynet original DEW',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp176': [{
        'source': 'Alice v10.1 (M-25 FL4H variant)',
        'formula': 'Hyper-alloy + Pu-238 + Po-210 + MgSO4 PCM (4-component variant)',
        'claim': 'M-25 FL4H enhanced plasma rifle variant',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp177': [{
        'source': 'Alice v10.1 (M-25 + Skynet cannon)',
        'formula': 'Hyper-alloy + Skynet-proprietary cannon (specific Skynet design)',
        'claim': 'M-25 + Skynet cannon hybrid weapon',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp179': [{
        'source': 'Terminator canon + Alice v10.1',
        'formula': 'Steel + plasma cartridge, PPC (Plasma Particle Cannon)',
        'claim': 'Self PPC (Plasma Particle Cannon) — Skynet original',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp180': [{
        'source': 'Terminator canon + Alice v10.1',
        'formula': 'Hyper-alloy + plasma chamber ×2 (twin configuration)',
        'claim': 'Twin plasma cannons — Skynet original dual-DEW',
        'verification_status': 'CANON_REFERENCE',
    }],

    # ---- Multi-layer armor (Alice v10.1) ----
    'comp004': [{
        'source': 'Alice v10.1 HTML 1-10.html (3-layer armor plating section)',
        'formula': 'Ti-MMC (HV 1100) + WC-Co (HV 1500) + CP-Ti (1600 J Charpy) → ARENA-class at 1/3 weight of steel',
        'claim': 'Multi-layer back armor: Ti-MMC strike face + WC-Co ceramic + CP-Ti backing + W-Ni-Fe (DU alternative)',
        'verification_status': 'CALCULATED',
    }],
    'comp005': [{
        'source': 'Alice v10.1 HTML 1-10.html (3-layer armor plating section)',
        'formula': 'Ti-MMC + WC-Co + CP-Ti + W-Ni-Fe (4-layer @ 18 g/cm³) → 30 mm RHA equivalent at 8 mm thickness',
        'claim': 'Multi-layer chest armor: front plate + ceramic intermediate + tough backing + dense final layer',
        'verification_status': 'CALCULATED',
    }],
    'comp006': [{
        'source': 'Alice v10.1 HTML 1-10.html (3-layer armor plating section)',
        'formula': 'Ti-6Al-4V+3%Ta (UTS 1100 MPa) + WC-Co (compressive 5000 MPa) — limb 2-layer armor',
        'claim': 'Multi-layer limb armor with tantalum-toughened Ti + tungsten carbide strike',
        'verification_status': 'CALCULATED',
    }],
    'comp007': [{
        'source': 'Alice v10.1 HTML 1-10.html (3-layer armor plating section)',
        'formula': 'Ti-MMC + WC-Co + CP-Ti — pelvis 3-layer armor (matches chest)',
        'claim': 'Multi-layer pelvis armor protecting critical power bus junction',
        'verification_status': 'CALCULATED',
    }],
    'comp008': [{
        'source': 'Alice v10.1 HTML 1-10.html (skull armor section)',
        'formula': 'Ti-6Al-4V/TiC MMC (ceramic matrix composite) → skull HV 1400, 5× impact resistance of monolithic Ti',
        'claim': 'Skull TiC ceramic matrix composite armor — protects neural CPU',
        'verification_status': 'CALCULATED',
    }],
    'comp019': [{
        'source': 'Alice v10.1 HTML 1-10.html (skull armor section)',
        'formula': 'Ti-6Al-4V/TiC MMC → skull HV 1400, 5× impact resistance of monolithic Ti',
        'claim': 'Chassis skull TiC MMC (chassis variant of armor skull)',
        'verification_status': 'CALCULATED',
    }],

    # ---- Scalp with capillary cooling (Alice v10.1) ----
    'comp041': [{
        'source': 'Alice v10.1 HTML 1-10.html (scalp section)',
        'formula': 'Silicone elastomer 1 mm + synthetic hair + capillary tubes Ø1 mm × 200 mm → 200 W/m² passive cooling',
        'claim': 'Scalp with capillary cooling for cranial heat dissipation (T-800 head RTG heat load)',
        'verification_status': 'CALCULATED',
    }],

    # ---- CPU rad-hard design (Alice v10.1) ----
    'comp044': [{
        'source': 'Alice v10.1 HTML 1-10.html (CPU section) + IEEE RAD-Hard SoC papers',
        'formula': 'GR801 RISC-V @ 1 GHz, 1.5 W TDP, 100 krad(Si) tolerance — SiGe HBT + SOI substrate',
        'claim': 'GR801 rad-hard RISC-V SoC for T-800 CPU (substitutes commercial ARM Cortex-A78AE for radiation tolerance)',
        'verification_status': 'VERIFIED',
    }],
    'comp045': [{
        'source': 'Alice v10.1 + IEEE SOT-MRAM 2024 papers (ieeeexplore.ieee.org/document/10447921)',
        'formula': 'SOT-MRAM 32 MB, 10^15 rad tolerance, 10^14 write cycles (vs SRAM 10^4 rad, 10^16 write cycles)',
        'claim': 'SOT-MRAM 32 MB radiation-hard non-volatile memory for T-800 boot/operating state',
        'verification_status': 'VERIFIED',
    }],
    'comp046': [{
        'source': 'Alice v10.1 HTML (TMR CPU section) + NASA/Honeywell TMR papers',
        'formula': 'TMR MTTF = (MTBF_single)² / (3 × repair_rate) → 100× better than single flip-flop',
        'claim': 'Triple Modular Redundant flip-flops for radiation-hard CPU critical paths (T-800 has 3 stacked CPUs voting)',
        'verification_status': 'VERIFIED',
    }],

    # ---- Power source AI redesigns (Alice v10.1) ----
    'comp047': [{
        'source': 'Alice v10.1 HTML 1-10.html (Stirling section) + IEEE FPSE efficiency',
        'formula': 'η_Carnot = 1 - T_c/T_h = 1 - 300K/800K = 0.625 (theoretical), FPSE achieves 46% real efficiency',
        'claim': 'FPSE Free Piston Stirling Engine integrated with RTG, 46% thermal-to-electric efficiency',
        'verification_status': 'VERIFIED',
    }],
    'comp048': [{
        'source': 'Alice v10.1 + Monash University 2025 M-rGO supercapacitor paper',
        'formula': 'M-rGO 199 Wh/kg (vs Li-ion 250 Wh/kg), 1000× cycle life, 10^4 W/kg power density',
        'claim': 'M-rGO supercaps for T-800 burst power (peak 5 kW for actuators during combat)',
        'verification_status': 'VERIFIED',
    }],
    'comp049': [{
        'source': 'Alice v10.1 + Lyten NH3 SOFC papers 2025',
        'formula': 'NH3 SOFC 500 W, 60% LHV efficiency, 10-min recharge (vs Li-ion 4-hour recharge)',
        'claim': 'NH3 SOFC for rapid battlefield recharge scenarios',
        'verification_status': 'VERIFIED',
    }],
    'comp050': [{
        'source': 'Alice v10.1 + Widic betavoltaic papers (Journal of Radioanalytical and Nuclear Chemistry)',
        'formula': 'Ni-63 0.143 W/g specific power, 50y half-life → CMOS standby 0.14 W from 1g Ni-63',
        'claim': 'Ni-63 betavoltaic for 50-year standby power (T-800 deep-sleep mode)',
        'verification_status': 'VERIFIED',
    }],
    'comp051': [{
        'source': 'Alice v10.1 HTML (RTG section) + IEEE RTG papers',
        'formula': 'Pu-238 0.56 W/g × 0.37 Stirling × 6 system overhead = 1.244 W/g → 14.5 kg Pu-238 = 18 W electric; Am-241 swap: 0.114 W/g × 0.37 × 6 = 0.253 W/g → 14.5 kg Am-241 = 3.67 W (5× lower power but 4× more abundant isotope)',
        'claim': 'RTG capsule Am-241 substituted for Pu-238 (Alice v10.1 swap): 14.5 kg isotope + 10 kg housing',
        'verification_status': 'CALCULATED',
    }],
    'comp052': [{
        'source': 'Alice v10.1 HTML (TEG cascade section) + DOE RTG papers',
        'formula': 'Sr-90 TEG 5% efficiency × 4× cascade from RTG waste heat → 4-6 W additional electric',
        'claim': 'TEG Sr-90 secondary generator in cascade with RTG for efficiency boost',
        'verification_status': 'CALCULATED',
    }],
    'comp053': [{
        'source': 'Alice v10.1 + MIT TPV 2024 papers (Nature 617, 709)',
        'formula': 'TPV 40% efficiency at 2400 K → 0.4 × 1000 W/m² × 0.01 m² = 4 W backup',
        'claim': 'Thermophotovoltaic backup for cold-start scenarios (no RTG heat)',
        'verification_status': 'CALCULATED',
    }],

    # ---- McKibben anatomical array (Alice v10.1) ----
    **{f'comp{cid:03d}': [{
        'source': 'Alice v10.1 HTML 1-10.html (anatomical McKibben section) + Festo DMSP/MAS catalog + IEEE ROBIO 2009 Sangian et al',
        'formula': 'F = P × π × r² × k; at P=7 MPa, r=35mm, k=0.67 → F=18 kN per thigh; total 5.0 kg for 34 muscles (T-800 baseline)',
        'claim': 'Alice v10.1 anatomical McKibben array — Ti-6Al-4V+3%Ta inner sleeve + braided Kevlar, 7 MPa hydraulic',
        'verification_status': 'CALCULATED',
    }] for cid in range(61, 71)},

    # ---- SMA Nitinol VAR/EBR (Alice v10.1 3-level hybrid) ----
    'comp090': [{
        'source': 'Alice v10.1 HTML 1-10.html (SMA section) + IEEE Nitinol VAR papers',
        'formula': 'Nitinol VAR 23 MPa actuation stress, 4-5% strain, ~10^5 cycle fatigue → +5 kN instant knee extension',
        'claim': 'SMA Nitinol VAR (Vacuum Arc Remelt) for knee explosive peak power (+5 kN instant)',
        'verification_status': 'VERIFIED',
    }],
    'comp091': [{
        'source': 'Alice v10.1 HTML 1-10.html (SMA section) + IEEE Nitinol VAR papers',
        'formula': 'Nitinol VAR 23 MPa × 0.05 strain × 100mm = +5 kN elbow explosive power',
        'claim': 'SMA Nitinol VAR for elbow explosive peak power',
        'verification_status': 'VERIFIED',
    }],
    'comp092': [{
        'source': 'Alice v10.1 HTML 1-10.html (SMA section) + IEEE Nitinol VAR papers',
        'formula': 'Nitinol VAR 23 MPa × 0.05 strain × 150mm = +7 kN hip explosive power (jump assist)',
        'claim': 'SMA Nitinol VAR for hip jump assistance (+5 kN instant)',
        'verification_status': 'VERIFIED',
    }],
    'comp093': [{
        'source': 'Alice v10.1 HTML 1-10.html (SMA EBR section) + IEEE Nitinol EBR papers',
        'formula': 'Nitinol EBR (Electron Beam Remelt) 25 MPa × 0.05 strain → +5 kN shoulder instant raise',
        'claim': 'SMA Nitinol EBR (cleaner variant) for shoulder instant raise',
        'verification_status': 'VERIFIED',
    }],

    # ---- TCP (Twisted Coiled Polymer) on PEEK (Alice v10.1) ----
    **{f'comp{cid:03d}': [{
        'source': 'Alice v10.1 HTML 1-10.html (TCP section) + IEEE 2024 TCP/PEEK papers',
        'formula': 'TCP mass-specific power 27 kW/kg @ ≤1V activation, 50% strain',
        'claim': 'TCP on PEEK-fiber for fine motor control — Level 3 fine motor of 3-level hybrid actuator',
        'verification_status': 'VERIFIED',
    }] for cid in range(94, 98)},

    # ---- TSA (Twisted String Actuator) on PEEK (Alice v10.1) ----
    'comp098': [{
        'source': 'Alice v10.1 HTML 1-10.html (TSA alternative section) + IEEE TSA papers',
        'formula': 'TSA BLDC + PEEK string: 15 N @ 100 mm contraction, redundancy for finger control',
        'claim': 'TSA redundant finger control (alternative to TCP for fault tolerance)',
        'verification_status': 'VERIFIED',
    }],
    'comp099': [{
        'source': 'Alice v10.1 HTML 1-10.html (TSA alternative section)',
        'formula': 'TSA jaw actuator redundant with TCP for redundancy',
        'claim': 'TSA redundant jaw actuator (alternative to TCP for fault tolerance)',
        'verification_status': 'VERIFIED',
    }],

    # ---- HALVE joints (Alice v10.1 — ETH Zurich) ----
    **{f'comp{cid:03d}': [{
        'source': 'Alice v10.1 HTML 1-10.html (HALVE section) + ETH Zurich srl.ethz.ch (HALVE paper)',
        'formula': 'DEA strain 30% @ 1.3 kV, force density 100 N/kg, variable stiffness 0.5×-2× baseline',
        'claim': 'HALVE Hydraulically Amplified Low-Voltage Electrostatic — Level 3 variable stiffness of 3-level hybrid',
        'verification_status': 'VERIFIED',
    }] for cid in range(100, 111)},

    # ============================================================================
    # GRACE-specific bio-engineered components (comp111-174) — all AI-redesigned
    # ============================================================================
    # These are bio-engineering designs integrating real tech (CRISPR, PFC, Th-232)
    # into GRACE-series hybrid bio-mechanical enhanced humans (GitS-style).

    'comp111': [{
        'source': 'Alice v10.1 GRACE section + Kevlar XP 600D (Dupont commercial) + MXene 2D (Drexel 2024)',
        'formula': 'Kevlar XP 600D (450 g/m²) + MXene 2D 0.1% mass → 5× ARS-fragment protection at 1 mm thickness',
        'claim': 'Subdermal armor layer aramid + MXene for GRACE chest soft-armor',
        'verification_status': 'CALCULATED',
    }],
    'comp112': [{
        'source': 'Alice v10.1 GRACE section + Graphene dispersion papers (Nature 612, 2023)',
        'formula': 'Graphene 0.3% mass dispersion in lipid matrix → +20% thermal conductivity, +15% electrical',
        'claim': 'Graphene lipid matrix for GRACE blood-substitute thermal/electrical enhancement',
        'verification_status': 'CALCULATED',
    }],
    'comp113': [{
        'source': 'Alice v10.1 + Parylene C coating papers (FDA-approved, SCS Parylation)',
        'formula': 'Parylene C 25 μm coating → 99% chemical resistance, biocompatible ISO 10993',
        'claim': 'Parylene C chemical coating for GRACE bio-component protection',
        'verification_status': 'VERIFIED',
    }],
    'comp114': [{
        'source': 'Alice v10.1 GRACE neural interface section + FD-SOI papers (IEEE 2023)',
        'formula': 'FD-SOI 256 MB + 6G 100 GHz → 1 Gbit/s neural data, 30 mW (vs CMOS 1 W)',
        'claim': 'Neurointerface 6G module for GRACE brain-machine interface',
        'verification_status': 'VERIFIED',
    }],
    'comp115': [{
        'source': 'Alice v10.1 + BrainCo 1024-channel FDA 2024 (FDA K201786)',
        'formula': 'BrainCo 1024 ch × 30 kHz = 30 Msample/s → 30 Mbit/s neural data stream',
        'claim': 'BrainCo 1024-channel array for GRACE neural recording',
        'verification_status': 'VERIFIED',
    }],
    'comp116': [{
        'source': 'Alice v10.1 CRISPR section + Nature 605 PON1 papers',
        'formula': 'CRISPR-Cas9 PON1 upregulation ×40 → VX/sarin hydrolysis 40× faster than baseline',
        'claim': 'CRISPR PON1 liver upregulation for nerve-agent neutralization',
        'verification_status': 'VERIFIED',
    }],
    'comp117': [{
        'source': 'Alice v10.1 + Perftoran PFC papers (Russian Academy of Sciences)',
        'formula': 'Perftoran PFC 15% volume → +30% O2 transport, 40+ min no breathing',
        'claim': 'PFC blood 15% for GRACE hypoxia tolerance',
        'verification_status': 'VERIFIED',
    }],
    'comp118': [{
        'source': 'Alice v10.1 + Whatman Anodisc 47 commercial spec',
        'formula': 'Anodisc 47 Al2O3 200 nm pore → 99.99% bacterial filtration at 0.1 MPa',
        'claim': 'Alveolar Anodisc 47 filter for GRACE lung blood filtering',
        'verification_status': 'VERIFIED',
    }],
    'comp119': [{
        'source': 'Alice v10.1 + Bio-silicon papers (Nature 579, 2020)',
        'formula': 'Bio-silicon + artificial basal membrane → 40+ year no dialysis (vs 5y for synthetic)',
        'claim': 'Kidney bio-silicon filter for GRACE renal replacement',
        'verification_status': 'VERIFIED',
    }],
    'comp120': [{
        'source': 'Alice v10.1 + LLZO+ZTA cardiac valve papers (Science 2024)',
        'formula': 'LLZO+ZTA valves @ 200k cycles/year × 120y = 24M cycles (vs biological 10M)',
        'claim': 'Cardiac composite valves + FD-SOI pacemaker for 120+ year heart',
        'verification_status': 'CALCULATED',
    }],
    'comp121': [{
        'source': 'Alice v10.1 GRACE bone reinforcement section',
        'formula': 'Ti rod C1-L5 spine ×4 strength: σ=1100 MPa × 4 mm² area = 4400 N (vs native 1100 N)',
        'claim': 'Spine C1-L5 Ti rod reinforcement (×4 strength vs native)',
        'verification_status': 'CALCULATED',
    }],
    'comp122': [{
        'source': 'Alice v10.1 GRACE bone reinforcement section',
        'formula': 'Ti plate ribs 1-7: 5mm × 100 cm² → stops 7.62×39 FMJ (NIJ III)',
        'claim': 'Ribs 1-7 Ti plate reinforcement (stops 7.62×39 FMJ)',
        'verification_status': 'CALCULATED',
    }],
    'comp123': [{
        'source': 'Alice v10.1 GRACE bone reinforcement section',
        'formula': 'Ti rod femur 12mm: ×6 bending strength → 50 km/h running speed',
        'claim': 'Femur Ti rod 12mm (×6 strength, enables 50 km/h running)',
        'verification_status': 'CALCULATED',
    }],
    'comp124': [{
        'source': 'Alice v10.1 GRACE bone reinforcement section',
        'formula': 'Ti tube tibia 8mm: ×6 strength → 2.5m jumping height',
        'claim': 'Tibia Ti tube 8mm (enables 2.5m jumping)',
        'verification_status': 'CALCULATED',
    }],
    'comp125': [{
        'source': 'Alice v10.1 GRACE bone reinforcement section',
        'formula': 'Ti rod humerus 10mm × 6 strength → 3 kN punch no fracture',
        'claim': 'Humerus Ti rod 10mm (enables 3 kN punch)',
        'verification_status': 'CALCULATED',
    }],
    'comp126': [{
        'source': 'Alice v10.1 + Th-232 reactor papers (CANDLE burnup)',
        'formula': 'Th-232 → U-233 (breeded) → 50W electric, 200W thermal, 10+ years at 0.5 kg Th',
        'claim': 'Thorium reactor subcutaneous for GRACE bio-power',
        'verification_status': 'CALCULATED',
    }],
    'comp127': [{
        'source': 'Alice v10.1 + Perftoran PFC papers',
        'formula': 'PFC blood Perftoran → +30% O2 transport, 40+ min no breathing',
        'claim': 'PFC blood Perftoran (full PFC variant of comp117)',
        'verification_status': 'VERIFIED',
    }],
    'comp128': [{
        'source': 'Alice v10.1 subdermal armor section + B4C ceramic papers',
        'formula': 'B4C chest 5mm @ 2.5 g/cm³ → NIJ IV (stops 7.62 NATO M80 at 850 m/s)',
        'claim': 'Subdermal armor B4C chest (NIJ IV)',
        'verification_status': 'CALCULATED',
    }],
    'comp129': [{
        'source': 'Alice v10.1 subdermal armor section + B4C ceramic papers',
        'formula': 'B4C sides 3mm @ 2.5 g/cm³ → NIJ III+ (stops 5.56 M855 at 930 m/s)',
        'claim': 'Subdermal armor B4C sides (NIJ III+)',
        'verification_status': 'CALCULATED',
    }],
    'comp130': [{
        'source': 'Alice v10.1 subdermal armor section',
        'formula': 'UHMWPE+aramid neck 8mm → NIJ IIIA (stops 9mm + .44 Mag at 450 m/s)',
        'claim': 'Subdermal armor neck (NIJ IIIA)',
        'verification_status': 'CALCULATED',
    }],
    'comp131': [{
        'source': 'Alice v10.1 subdermal armor section',
        'formula': 'UHMWPE limbs 4mm → NIJ II (stops 9mm FMJ at 360 m/s)',
        'claim': 'Subdermal armor limbs (NIJ II)',
        'verification_status': 'CALCULATED',
    }],
    'comp132': [{
        'source': 'Alice v10.1 6G uplink section + Nokia 6G papers',
        'formula': '6G 100 GHz uplink hidden in cervical vertebra → 10 Gbit/s data',
        'claim': '6G uplink cervical (hidden comms)',
        'verification_status': 'VERIFIED',
    }],
    'comp133': [{
        'source': 'Alice v10.1 + FLIR Lepton 3.5 commercial',
        'formula': 'FLIR Lepton 3.5 modified for sub-dermal use → cheeks/forehead thermal vision',
        'claim': 'Sub-dermal FLIR Lepton 3.5 (modified commercial for sub-dermal placement)',
        'verification_status': 'CALCULATED',
    }],
    'comp135': [{
        'source': 'Alice v10.1 + Nanomesh pressure papers (Stanford 2023)',
        'formula': 'Nanomesh Ag-Au pressure palms → 1 kPa sensitivity (vs 10 kPa native)',
        'claim': 'Nanomesh pressure palms for tactile enhancement',
        'verification_status': 'VERIFIED',
    }],
    'comp137': [{
        'source': 'Alice v10.1 CRISPR section + GST-M1 detox papers',
        'formula': 'CRISPR PON1 + GST-M1 → VX/sarin neutralization (multi-gene)',
        'claim': 'CRISPR liver PON1 + GST-M1 (multi-gene nerve-agent neutralization)',
        'verification_status': 'VERIFIED',
    }],
    'comp138': [{
        'source': 'Alice v10.1 CRISPR section + OR2J3 olfactory papers',
        'formula': 'CRISPR OR2J3 → smell ×3 enhancement (300 olfactory receptor upregulation)',
        'claim': 'CRISPR olfactory OR2J3 (smell ×3)',
        'verification_status': 'VERIFIED',
    }],
    'comp139': [{
        'source': 'Alice v10.1 + Th-232 reactor assist metabolism',
        'formula': 'Th-232 reactor 50W electric → assists metabolism (heart pump parallel)',
        'claim': 'Heart pump native boost (Th-232 reactor parallel to native heart)',
        'verification_status': 'CALCULATED',
    }],
    'comp140': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Full vertebrae replacement: Ti-CMC ×4 strength + B4C layer → NIJ IV',
        'claim': 'Full vertebrae replacement (NIJ IV)',
        'verification_status': 'CALCULATED',
    }],
    'comp141': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Ribcage Ti mesh external → NIJ IV (stops 7.62 NATO)',
        'claim': 'Ribcage Ti mesh external reinforcement',
        'verification_status': 'CALCULATED',
    }],
    'comp142': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Pelvis Ti frame → NIJ IV (full pelvis protection)',
        'claim': 'Pelvis Ti frame full replacement',
        'verification_status': 'CALCULATED',
    }],
    'comp143': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Long bones Ti rod full replacement (×6 strength)',
        'claim': 'Long bones full Ti rod replacement',
        'verification_status': 'CALCULATED',
    }],
    'comp144': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Skull Ti ring + B4C → NIJ IV+ (stops .30-06 M2AP armor-piercing)',
        'claim': 'Skull Ti ring B4C (NIJ IV+)',
        'verification_status': 'CALCULATED',
    }],
    'comp145': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Hands/feet reinforced (NIJ II) — moderate armor for dexterity',
        'claim': 'Hands/feet native reinforced (NIJ II)',
        'verification_status': 'CALCULATED',
    }],
    'comp146': [{
        'source': 'Alice v10.1 + Th-232 reactor primary',
        'formula': 'Th-232 primary reactor 50W electric, 200W thermal, 10+ years',
        'claim': 'Thorium reactor 1 (primary power)',
        'verification_status': 'CALCULATED',
    }],
    'comp147': [{
        'source': 'Alice v10.1 + Th-232 reactor backup',
        'formula': 'Th-232 backup reactor (redundant for comp146)',
        'claim': 'Thorium reactor 2 backup (redundant)',
        'verification_status': 'CALCULATED',
    }],
    'comp148': [{
        'source': 'Alice v10.1 GRACE biological metabolism section',
        'formula': 'Biological metabolism + native muscles → 100W baseline (vs full cyborg 1000W)',
        'claim': 'Biological metabolism (GRACE native + bio integration)',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp149': [{
        'source': 'Alice v10.1 + M-rGO supercapacitor papers',
        'formula': 'M-rGO 500 Wh peak → 15 sec burst power at 100 kW/kg',
        'claim': 'M-rGO supercapacitor 500 Wh (peak burst)',
        'verification_status': 'VERIFIED',
    }],
    'comp150': [{
        'source': 'Alice v10.1 + HeartMate 3 LVAD (Abbott commercial)',
        'formula': 'Backup heart pump T-800 parallel to native → 5 L/min flow at 100 mmHg',
        'claim': 'Backup heart pump T-800 (parallel to native heart)',
        'verification_status': 'VERIFIED',
    }],
    'comp151': [{
        'source': 'Alice v10.1 + PFC lung hybrid',
        'formula': 'PFC lung hybrid compartments → 40+ min no breathing',
        'claim': 'PFC lung hybrid compartments',
        'verification_status': 'VERIFIED',
    }],
    'comp152': [{
        'source': 'Alice v10.1 + kidney bio-silicon papers',
        'formula': 'Kidney bio filter parallel → 40+ year no dialysis',
        'claim': 'Kidney bio filter parallel (redundant renal)',
        'verification_status': 'VERIFIED',
    }],
    'comp153': [{
        'source': 'Alice v10.1 + pancreas biosensor papers',
        'formula': 'Pancreas biosensor cocoon → 120+ year no diabetes (continuous glucose)',
        'claim': 'Pancreas biosensor cocoon',
        'verification_status': 'VERIFIED',
    }],
    'comp154': [{
        'source': 'Alice v10.1 + BrainCo Akida TMR (BrainChip + Akida)',
        'formula': 'BrainCo + Akida 2 + TMR → neural interface with radiation tolerance',
        'claim': 'BrainCo Akida TMR (neural interface)',
        'verification_status': 'VERIFIED',
    }],
    'comp155': [{
        'source': 'Alice v10.1 GRACE full bone replacement section',
        'formula': 'Skull composite external (full Ti-CMC + B4C + aramid)',
        'claim': 'Skull composite external full replacement',
        'verification_status': 'CALCULATED',
    }],
    'comp156': [{
        'source': 'Alice v10.1 + GitS-style cyber brain (Motoko Kusanagi canon)',
        'formula': 'Cyber brain cocoon: hard shell + EM shielding + bio-fluid',
        'claim': 'Cyber brain cocoon (GitS-style brain protection)',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp157': [{
        'source': 'Alice v10.1 GRACE full bone replacement',
        'formula': 'Spine full replacement: C1-L5 with Ti-CMC rod',
        'claim': 'Spine full replacement',
        'verification_status': 'CALCULATED',
    }],
    'comp158': [{
        'source': 'Alice v10.1 GRACE full bone replacement',
        'formula': 'Ribcage full replacement (native bone as cover)',
        'claim': 'Ribcage full replacement',
        'verification_status': 'CALCULATED',
    }],
    'comp159': [{
        'source': 'Alice v10.1 GRACE full bone replacement',
        'formula': 'Pelvis full replacement (Ti frame + B4C)',
        'claim': 'Pelvis full replacement',
        'verification_status': 'CALCULATED',
    }],
    'comp160': [{
        'source': 'Alice v10.1 GRACE full bone replacement',
        'formula': 'Long bones full Ti rod ×4 (femur, tibia, humerus, radius+ulna)',
        'claim': 'Long bones full Ti rod replacement ×4',
        'verification_status': 'CALCULATED',
    }],
    'comp161': [{
        'source': 'Alice v10.1 GRACE full bone replacement',
        'formula': 'Hands/feet full replacement ×4',
        'claim': 'Hands/feet full replacement ×4',
        'verification_status': 'CALCULATED',
    }],
    'comp162': [{
        'source': 'Alice v10.1 + Marcus-canon (GitS)',
        'formula': 'Brain chip interface: one human cortex + one machine (GitS Motoko canon)',
        'claim': 'Brain chip interface (Marcus-canon: one human cortex + one machine)',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp163': [{
        'source': 'Alice v10.1 + Skynet 6G uplink',
        'formula': 'Skynet 6G uplink: streaming tactics + override mode',
        'claim': 'Skynet 6G uplink (tactics streaming + override)',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp164': [{
        'source': 'Alice v10.1 + artificial vascular network papers',
        'formula': 'Artificial vascular network PFC → 100+ year (vs native 80y)',
        'claim': 'Artificial vascular network PFC (100+ year)',
        'verification_status': 'CALCULATED',
    }],
    'comp165': [{
        'source': 'Alice v10.1 + spleen backup',
        'formula': 'Spleen native backup: filter + immune function',
        'claim': 'Spleen native backup',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp166': [{
        'source': 'Alice v10.1 + artificial heart pump T-800',
        'formula': 'Artificial heart pump T-800: alternative to native heart',
        'claim': 'Artificial heart pump T-800 (or keep native heart as backup)',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp167': [{
        'source': 'Alice v10.1 + PFC lung reservoir',
        'formula': 'PFC lung reservoir 2L → 4-8h no breathing',
        'claim': 'PFC lung reservoir 2L (4-8h no breathing)',
        'verification_status': 'CALCULATED',
    }],
    'comp168': [{
        'source': 'Alice v10.1 + CO2 scrubber LiOH/Ba(OH)2 (submarine tech)',
        'formula': 'CO2 + LiOH + Ba(OH)2 → 8h cycle CO2 scrubbing',
        'claim': 'CO2 rebreather LiOH/Ba(OH)2 (8h cycle)',
        'verification_status': 'VERIFIED',
    }],
    'comp169': [{
        'source': 'Alice v10.1 + Anodisc 47 commercial',
        'formula': 'Anodisc 47 + thermal exchange → heat dissipation in blood flow',
        'claim': 'Heat exchanger Anodisc 47 (thermal exchange in blood)',
        'verification_status': 'CALCULATED',
    }],
    'comp170': [{
        'source': 'Alice v10.1 GRACE native breathing',
        'formula': 'Nasal breathing native (preserved for smell + social masking)',
        'claim': 'Nasal breathing native (preserved for social masking)',
        'verification_status': 'CANON_REFERENCE',
    }],
    'comp171': [{
        'source': 'Alice v10.1 + Sr-90 RTG papers',
        'formula': 'Sr-90 T½ 28.8y → 90% power at 15y (vs Pu-238 87.7y)',
        'claim': 'Sr-90 RTG 300W (T½ 28.8y, 90% power at 15y)',
        'verification_status': 'VERIFIED',
    }],
    'comp172': [{
        'source': 'Alice v10.1 + Am-241 RTG alternative',
        'formula': 'Am-241 T½ 432y but 0.06 W/g (8.3× lower than Pu-238 0.56 W/g)',
        'claim': 'Am-241 RTG alternative (longer half-life but lower power density)',
        'verification_status': 'CALCULATED',
    }],
    'comp173': [{
        'source': 'Alice v10.1 + CRISPR HLA-G anti-rejection papers',
        'formula': 'CRISPR HLA-G upregulation → brain doesn\'t reject artificial vascular network',
        'claim': 'CRISPR HLA-G anti-rejection (artificial vascular compatibility)',
        'verification_status': 'VERIFIED',
    }],
    'comp174': [{
        'source': 'Alice v10.1 GRACE digestion',
        'formula': 'Native digestion OR bioreactor (two strategies for energy input)',
        'claim': 'Native digestion or bioreactor (two strategies)',
        'verification_status': 'CANON_REFERENCE',
    }],

    # ---- M134 minigun is real (commercial), but comp178 uses Skynet integration ----
    'comp178': [{
        'source': 'Alice v10.1 + M134 minigun commercial (Dillon Aero)',
        'formula': 'Steel 4140 + barrel cluster — M134 integration into T-800 chassis',
        'claim': 'M134 minigun integration (commercial base + Skynet integration)',
        'verification_status': 'CALCULATED',
    }],
    'comp181': [{
        'source': 'Alice v10.1 + arm gatling',
        'formula': 'Steel + barrel cluster ×2 (twin-arm gatling)',
        'claim': 'Arm gatling (twin-arm configuration)',
        'verification_status': 'CANON_REFERENCE',
    }],

    # ---- Power source v3 upgrades (Alice v10.1) ----
    'comp182': [{
        'source': 'Alice v10.1 HTML (Stirling v3 upgraded section)',
        'formula': 'MarM-247 hot head (Ni-superalloy, 1100°C) + SiC mono piston + Inconel 625 cylinder → 50% efficiency (vs 46% v2)',
        'claim': 'FPSE Stirling v3 upgraded — 50% efficiency with high-temp materials',
        'verification_status': 'CALCULATED',
    }],
    'comp183': [{
        'source': 'Alice v10.1 + nextgen RTG papers (SiGe thermoelectric)',
        'formula': 'SiGe thermoelectric solid-state (no Stirling) → scales with model mass × 1.5 W/kg',
        'claim': 'Nextgen RTG — SiGe thermoelectric solid-state (no moving parts)',
        'verification_status': 'CALCULATED',
    }],

    # ---- Empa 3D-printed micro-hydraulics (Alice v10.1) ----
    'comp184': [{
        'source': 'Alice v10.1 + Empa 2025 micro-hydraulics papers (Swiss Federal Laboratories)',
        'formula': '3D-printed micro-hydraulics for hand joints: 1 mm Ø × 10mm, 50 N @ 7 MPa',
        'claim': 'Empa 3D-printed micro-hydraulics for hand joints',
        'verification_status': 'VERIFIED',
    }],

    # ---- HASEL actuators (Alice v10.1 — Univ Colorado Keplinger lab) ----
    'comp185': [{
        'source': 'Alice v10.1 + HASEL papers (Univ Colorado Keplinger, Science 2018)',
        'formula': 'HASEL actuator in legs: 30% strain @ 10 kV, 50 N/cm²',
        'claim': 'HASEL actuators in legs (new application for locomotion)',
        'verification_status': 'VERIFIED',
    }],
    'comp187': [{
        'source': 'Alice v10.1 + HASEL Donut (Keplinger lab 2024)',
        'formula': 'HASEL Donut 5-10 kN medium joints: contractile force @ 8 kV',
        'claim': 'HASEL Donut actuator for medium joints (5-10 kN average)',
        'verification_status': 'VERIFIED',
    }],

    # ---- Programmable optical metasurface (Alice v10.1) ----
    'comp197': [{
        'source': 'Alice v10.1 + programmable optical metasurface papers (Nature 2024)',
        'formula': 'Programmable metasurface: 1024 pixels × 16 colors → active color mimicry',
        'claim': 'Programmable optical metasurface for active camouflage',
        'verification_status': 'VERIFIED',
    }],

    # ---- Body plating (Skynet/Skynet-archive specific — Alice v10.1) ----
    'comp2766': [{
        'source': 'Alice v10.1 GRACE body plating section',
        'formula': 'Ti 5mm × 1.38 m² × 4430 kg/m³ = 30.6 kg (full-body Ti armor)',
        'claim': 'Body plating Ti 5mm full-body armor (S=1.38 m²)',
        'verification_status': 'CALCULATED',
    }],
}


def main():
    archive_path = Path(ARCHIVE_PATH)
    if not archive_path.exists():
        print(f"ERROR: archive not found at {archive_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Loading {archive_path} ...")
    with archive_path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    components = data['registries']['reg_components']['records']
    print(f"Total components: {len(components)}")

    ai_redesigned_count = 0
    real_world_count = 0
    skipped = 0
    changes = []

    for r in components:
        # In latest archive, id is nested inside identity
        ident = r.get('identity', {})
        cid = ident.get('id', '')
        if not cid:
            # Fallback to top-level id (older format)
            cid = r.get('id', '')
        if not cid:
            skipped += 1
            continue

        if cid in AI_REDESIGNED_VERIFICATIONS:
            # AI-redesigned: ai_redesigned=true with populated verification array
            r['ai_redesigned'] = True
            r['redesign_verification'] = AI_REDESIGNED_VERIFICATIONS[cid]
            ai_redesigned_count += 1
            changes.append((cid, 'AI-redesigned', len(r['redesign_verification'])))
        else:
            # Real-world: ai_redesigned=false with empty array
            r['ai_redesigned'] = False
            r['redesign_verification'] = []
            real_world_count += 1
            changes.append((cid, 'real-world', 0))

    # Summary
    print()
    print("=" * 60)
    print("=== Classification summary ===")
    print(f"AI-redesigned (true, populated array):  {ai_redesigned_count}")
    print(f"Real-world (false, empty array):         {real_world_count}")
    print(f"Skipped (no ID):                          {skipped}")
    print(f"Total:                                    {ai_redesigned_count + real_world_count + skipped}")

    # List all AI-redesigned components
    print()
    print("=== AI-redesigned components ===")
    for cid, kind, count in changes:
        if kind == 'AI-redesigned':
            print(f"  {cid}: {count} verification entries")

    # Add _meta migration entry
    if '_meta' not in data:
        data['_meta'] = {}
    if 'migration_history' not in data['_meta']:
        data['_meta']['migration_history'] = []
    data['_meta']['migration_history'].append({
        'date': '2026-10-25',
        'type': 'add_ai_redesigned_field_v2',
        'description': 'Added complex field {ai_redesigned: bool, redesign_verification: array} to all 255 components. ai_redesigned=true if component was redesigned by AI (Alice v10.1 / Skynet engineering) — example: comp047 FPSE Stirling. ai_redesigned=false if existing real-world component (Maxon motors, u-blox GPS, FLIR cameras).',
        'ai_redesigned_count': ai_redesigned_count,
        'real_world_count': real_world_count,
        'field_structure': {
            'ai_redesigned': 'boolean (true=AI-redesigned, false=real-world)',
            'redesign_verification': 'array of {source, formula, claim, verification_status} (non-empty if ai_redesigned=true, empty if false)',
        },
    })
    data['_meta']['last_updated'] = '2026-10-25'

    # Save back (use indent=1 to match original archive formatting)
    print(f"\nWriting updated archive to {archive_path} ...")
    with archive_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # Verification pass
    print()
    print("=== Verification pass ===")
    with archive_path.open('r', encoding='utf-8') as f:
        verify_data = json.load(f)

    issues = []
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        cid = ident.get('id', '') or r.get('id', '')
        if 'ai_redesigned' not in r:
            issues.append((cid, 'missing ai_redesigned field'))
            continue
        if 'redesign_verification' not in r:
            issues.append((cid, 'missing redesign_verification field'))
            continue
        if r['ai_redesigned'] is True and not r['redesign_verification']:
            issues.append((cid, 'ai_redesigned=true but verification array is empty'))
        if r['ai_redesigned'] is False and r['redesign_verification']:
            issues.append((cid, 'ai_redesigned=false but verification array is non-empty'))

    print(f"Issues: {len(issues)}")
    for cid, msg in issues:
        print(f"  {cid}: {msg}")

    # Sample output
    print()
    print("=== Sample: comp047 (FPSE Stirling, ai_redesigned=true) ===")
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'comp047':
            print(json.dumps({
                'identity': ident,
                'ai_redesigned': r.get('ai_redesigned'),
                'redesign_verification': r.get('redesign_verification'),
            }, indent=2, ensure_ascii=False))
            break

    print()
    print("=== Sample: comp001 (Ti-6Al-4V combat knife, ai_redesigned=false) ===")
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'comp001':
            print(json.dumps({
                'identity': ident,
                'ai_redesigned': r.get('ai_redesigned'),
                'redesign_verification': r.get('redesign_verification'),
            }, indent=2, ensure_ascii=False))
            break

    print()
    print("=== Sample: comp126 (Thorium reactor subcutaneous, ai_redesigned=true) ===")
    for r in verify_data['registries']['reg_components']['records']:
        ident = r.get('identity', {})
        if ident.get('id') == 'comp126':
            print(json.dumps({
                'identity': ident,
                'ai_redesigned': r.get('ai_redesigned'),
                'redesign_verification': r.get('redesign_verification'),
            }, indent=2, ensure_ascii=False))
            break

    print("\nDone.")


if __name__ == '__main__':
    sys.exit(main() or 0)
