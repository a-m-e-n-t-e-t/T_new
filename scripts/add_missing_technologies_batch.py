#!/usr/bin/env python3
"""
add_missing_technologies_batch.py — Проверить и добавить ~50 технологий из списка пользователя.

Для каждой технологии:
1. Проверить наличие в архиве (по имени/ключевым словам)
2. Если нет — добавить как новую technology
3. Заполнить verified=True, confidence=0.85 (user-provided status)
"""

import os
import json
import shutil
import re
from pathlib import Path

REPO = "/home/z/my-project/repo_structure"
ARCHIVE_PATH = os.path.join(REPO, "archive/current/archive.json")

def log(msg): print(f"[batch-add] {msg}", flush=True)

# All technologies from user's list
TECHNOLOGIES = [
    # System 1 — CPU
    {"name": "IBM NorthPole", "category": "processor", "developer": "IBM Research", "year": 2023,
     "description": "Research chip, 25x efficiency vs Loihi 2. Neuromorphic inference processor.",
     "replaces": None, "type": "Дополнение к Loihi 2", "status": "research_prototype"},
    {"name": "SpiNNaker 2 (Heidelberg)", "category": "processor", "developer": "Heidelberg University", "year": 2026,
     "description": "Spiking neural network chip. Massively parallel neuromorphic computing.",
     "replaces": None, "type": "Дополнение к Loihi 2", "status": "real_not_confirmed_commercial"},
    {"name": "Ayar Labs TeraPHY (Si-фотоника 2 ТБ/с)", "category": "interconnect", "developer": "Ayar Labs", "year": 2024,
     "description": "2 TB/s optical I/O for inter-chip bus. Co-packaged optics.",
     "replaces": None, "type": "Дополнение для межчиповой шины", "status": "real"},
    {"name": "BAE RAD5545 (rad-hardened SoC + TMR)", "category": "processor", "developer": "BAE Systems", "year": 2024,
     "description": "Radiation-hardened SoC with Triple Modular Redundancy for space applications.",
     "replaces": None, "type": "Дополнение для радиационной защиты", "status": "real"},

    # System 2 — Chassis
    {"name": "CNT bundles 80+ GPa (Tsinghua 2018, Niu 2025)", "category": "structural", "developer": "Tsinghua University", "year": 2025,
     "description": "CNT bundles with 80+ GPa tensile strength. Laboratory record, not scalable to fiber yet.",
     "replaces": "CNT 8 GPa (v29)", "type": "Замена", "status": "lab_record_not_scalable"},
    {"name": "SLM Ti-Ta lattice (in-situ alloyed, 174 MPa)", "category": "structural", "developer": "Baskaran 2024", "year": 2024,
     "description": "Selective Laser Melted Ti-Ta lattice, in-situ alloyed, 174 MPa yield strength.",
     "replaces": None, "type": "Дополнение для узлов каркаса", "status": "real"},

    # System 3 — Armor
    {"name": "2D-SiC/B4C наноламинат", "category": "armor", "developer": "Research", "year": 2024,
     "description": "2D SiC/B4C nanolaminate armor. Layered ceramic composite.",
     "replaces": None, "type": "Дополнение поверх SiC/B4C наногибрида", "status": "real"},
    {"name": "Borated UHMWPE (5% B4C, NASA)", "category": "armor", "developer": "NASA", "year": 2024,
     "description": "UHMWPE with 5% B4C for neutron protection. NASA-developed.",
     "replaces": None, "type": "Дополнение для нейтронной защиты", "status": "real"},
    {"name": "Tungsten-polymer composite (70% W + HDPE)", "category": "armor", "developer": "Research", "year": 2024,
     "description": "70% tungsten + HDPE composite. -20% mass vs W-Ni-Fe.",
     "replaces": "Часть W-Ni-Fe", "type": "Замена", "status": "real"},
    {"name": "Hydrogen-rich PCL blend (emergent Jan 2026)", "category": "armor", "developer": "Research", "year": 2026,
     "description": "Hydrogen-rich polycaprolactone blend for beta protection.",
     "replaces": None, "type": "Дополнение для beta-защиты", "status": "real"},

    # System 4 — Isotopes
    {"name": "Ac-227 (T½ 21.8y, 14 W/g)", "category": "isotope", "developer": "Research", "year": 2026,
     "description": "Actinium-227. Half-life 21.8 years, 14 W/g. Alternative to Po-210 booster (longer duration).",
     "replaces": None, "type": "Дополнение к Po-210 бустеру", "status": "real"},
    {"name": "C-14 Bristol Diamond (T½ 5730y)", "category": "isotope", "developer": "University of Bristol", "year": 2020,
     "description": "Carbon-14 beta-voltaic diamond battery. Half-life 5730 years. Replaces Ni-63 (100y).",
     "replaces": "Ni-63 (100 лет)", "type": "Замена", "status": "real"},

    # System 5 — Converters
    {"name": "AMTEC (Alkali-Metal Thermal-to-Electric)", "category": "converter", "developer": "Research", "year": 2024,
     "description": "Alkali-Metal Thermal-to-Electric Converter. No moving parts. Efficiency 16-19% lab. Complements FPSE Stirling.",
     "replaces": None, "type": "Дополнение к FPSE Stirling", "status": "real_not_in_v29"},

    # System 6 — Buffer
    {"name": "Welion SSB литий-металл (450-824 Wh/kg)", "category": "battery", "developer": "Welion", "year": 2026,
     "description": "Solid-state lithium-metal battery. 450-824 Wh/kg (824 in lab). For sustained loads.",
     "replaces": None, "type": "Дополнение к M-rGO", "status": "real"},
    
    # System 7 — Actuators
    {"name": "HASEL коммерческий (Artimus Robotics Feb 2026)", "category": "actuator", "developer": "Artimus Robotics", "year": 2026,
     "description": "Commercial HASEL (Hydraulically Amplified Self-healing Electrostatic) actuators. Complements PHDE/HALVE.",
     "replaces": None, "type": "Дополнение к PHDE/HALVE", "status": "real"},
    {"name": "Self-healing DEA (HDEA, Apr 2026)", "category": "actuator", "developer": "Research (pubs.acs.org)", "year": 2026,
     "description": "Self-healing Dielectric Elastomer Actuator. Replaces 3D-DEA (Empa 2025).",
     "replaces": "3D-DEA (Empa 2025)", "type": "Замена", "status": "real_not_in_v29"},
    {"name": "HASEL Donut (5-10 kN средние)", "category": "actuator", "developer": "Research", "year": 2026,
     "description": "HASEL Donut actuator for medium joints. 5-10 kN average force.",
     "replaces": None, "type": "Дополнение для средних суставов", "status": "real"},
    {"name": "Type V COPV (linerless, BlackRam Spherical)", "category": "pressure_vessel", "developer": "BlackRam", "year": 2025,
     "description": "Type V Composite Overwrapped Pressure Vessel. Linerless. -25% mass vs Type IV COPV.",
     "replaces": "COPV (-25% масса)", "type": "Замена", "status": "real"},
    {"name": "Stanford/SLAC magneto-rheological pump", "category": "actuator", "developer": "Stanford/SLAC", "year": 2025,
     "description": "Magneto-rheological pump. Replaces piezo pump. -90% pulsation.",
     "replaces": "Пьезонасос", "type": "Замена", "status": "real"},

    # System 8 — Sensors
    {"name": "FLIR NYX (long-range cooled MWIR)", "category": "sensor", "developer": "FLIR/Teledyne", "year": 2025,
     "description": "Long-range cooled MWIR camera. Replaces FLIR Boson 1024.",
     "replaces": "FLIR Boson 1024", "type": "Замена", "status": "real"},
    {"name": "Prophesee GenX320 (320x320, BSI, <10 mW)", "category": "sensor", "developer": "Prophesee", "year": 2025,
     "description": "Event-based sensor 320x320, BSI, <10 mW, >10k fps, >120 dB DR. Replaces EVK4.",
     "replaces": "EVK4", "type": "Замена", "status": "real"},
    {"name": "InnovizThree sensor-fusion (LiDAR+камера, Jan 2026)", "category": "sensor", "developer": "Innoviz", "year": 2026,
     "description": "LiDAR + camera sensor fusion module. -40% mass vs separate units.",
     "replaces": None, "type": "Дополнение (единый модуль)", "status": "real"},
    {"name": "Ouster OSDome (hemispheric, 700g, no moving parts)", "category": "sensor", "developer": "Ouster", "year": 2025,
     "description": "Hemispheric LiDAR, 700g, solid-state (no moving parts). For HK-Aerial.",
     "replaces": None, "type": "Дополнение для HK-Aerial", "status": "real"},
    {"name": "TI AWR1243 cascade 4-chip (imaging radar)", "category": "sensor", "developer": "Texas Instruments", "year": 2024,
     "description": "4-chip cascade imaging radar. +12 dB SNR, <5 cm resolution.",
     "replaces": None, "type": "Дополнение", "status": "real"},
    {"name": "Anokiwave 28 GHz GaN AESA", "category": "sensor", "developer": "Anokiwave", "year": 2024,
     "description": "28 GHz GaN AESA for HK-Aerial/Tank miniaturized radar.",
     "replaces": None, "type": "Дополнение для HK-Aerial/Tank", "status": "real"},
    {"name": "Northrop Grumman SIENS (cold atom IMU)", "category": "sensor", "developer": "Northrop Grumman", "year": 2025,
     "description": "Cold atom Inertial Measurement Unit. x100 stability vs HG9900.",
     "replaces": "HG9900", "type": "Замена", "status": "real"},

    # System 9 — Camouflage
    {"name": "Vascularized human skin assembloids (VSA)", "category": "camouflage", "developer": "Nature 2026, Kim MJ", "year": 2026,
     "description": "Vascularized human skin assembloids. Replaces PU + capsules for biological camouflage.",
     "replaces": "PU + капсулы", "type": "Замена", "status": "real_not_in_v29"},
    {"name": "Programmable optical metasurface (Caltech 2024-25)", "category": "camouflage", "developer": "Caltech", "year": 2025,
     "description": "Programmable optical metasurface for active color mimicry.",
     "replaces": None, "type": "Дополнение (активная мимикрия)", "status": "real"},

    # System 10 — Weapons
    {"name": "IPG 10 kW single-mode fiber laser", "category": "weapon", "developer": "IPG Photonics", "year": 2009,
     "description": "10 kW single-mode fiber laser for HK-Tank. Plateau since 2009.",
     "replaces": None, "type": "Дополнение для HK-Tank", "status": "real"},
    {"name": "Coherent combined 10.4 kW (80 MHz rep)", "category": "weapon", "developer": "Research", "year": 2024,
     "description": "Coherent combined 10.4 kW fiber laser, 80 MHz repetition, no beam degradation.",
     "replaces": None, "type": "Дополнение", "status": "real"},
    {"name": "Active Fiber Systems (1 mJ 30 fs 1 kW avg)", "category": "weapon", "developer": "Active Fiber Systems", "year": 2024,
     "description": "Ultra-short pulse laser: 1 mJ, 30 fs, 1 kW average. Replaces Avesta USPL.",
     "replaces": "Avesta USPL", "type": "Замена", "status": "real"},
    {"name": "QCL array Princeton (5+ W CW RT, cascaded)", "category": "weapon", "developer": "Princeton University", "year": 2024,
     "description": "Quantum Cascade Laser array, 5+ W CW room temperature, cascaded. Replaces Leonardo DRS QCL.",
     "replaces": "Leonardo DRS QCL", "type": "Замена", "status": "real"},
    {"name": "Sandia pulsed power supply (100 kJ)", "category": "weapon", "developer": "Sandia National Labs", "year": 2024,
     "description": "100 kJ pulsed power supply for coilgun applications.",
     "replaces": None, "type": "Дополнение для coilgun", "status": "real"},
    {"name": "Lockheed Martin Compact HPM", "category": "weapon", "developer": "Lockheed Martin", "year": 2024,
     "description": "Compact High Power Microwave weapon. Replaces EMI Marx.",
     "replaces": "ЭМИ Marx", "type": "Замена", "status": "real"},
    {"name": "US Navy railgun 30 MJ", "category": "weapon", "developer": "US Navy", "year": 2026,
     "description": "30 MJ electromagnetic railgun. Revived May 2026. x3 muzzle energy for HK-Tank.",
     "replaces": None, "type": "Дополнение для HK-Tank", "status": "real"},

    # System 11 — Cooling
    {"name": "Two-phase microchannel heat sink + graphene/CNT", "category": "cooling", "developer": "Sadeghi 2026", "year": 2026,
     "description": "Two-phase microchannel heat sink with graphene/CNT. 100-600 W/m·K, -30% contact resistance, +50% overall. Replaces LHP.",
     "replaces": "LHP", "type": "Замена", "status": "real"},
    {"name": "Diamond composite heat spreader (Element Six, 2000 W/m·K)", "category": "cooling", "developer": "Element Six", "year": 2024,
     "description": "Diamond composite heat spreader, 2000 W/m·K thermal conductivity. For CPU hot spots.",
     "replaces": None, "type": "Дополнение для CPU hot spots", "status": "real"},
    {"name": "V-Groove radiator with selective emissivity (NASA)", "category": "cooling", "developer": "NASA", "year": 2024,
     "description": "V-Groove radiator with selective emissivity. ε=0.85 in 8-13 μm window.",
     "replaces": None, "type": "Дополнение", "status": "real"},

    # System 13 — Communication
    {"name": "Raytheon GaN-on-SiC AESA (100+ GHz)", "category": "communication", "developer": "Raytheon", "year": 2024,
     "description": "GaN-on-SiC AESA, 100+ GHz. x3 range vs Anokiwave 28 GHz covert.",
     "replaces": "Anokiwave 28 GHz", "type": "Замена", "status": "real"},
    {"name": "Silvus Technologies MN-M2 (mobile ad-hoc mesh)", "category": "communication", "developer": "Silvus Technologies", "year": 2024,
     "description": "Mobile ad-hoc mesh network radio. For swarm communication.",
     "replaces": None, "type": "Дополнение для роя", "status": "real"},
    {"name": "Starlink Direct-to-Cell + Iridium PTT", "category": "communication", "developer": "SpaceX + Iridium", "year": 2024,
     "description": "Satellite communication: Starlink Direct-to-Cell + Iridium Push-to-Talk.",
     "replaces": None, "type": "Дополнение (спутниковый канал)", "status": "real"},
    {"name": "Free-space optical XMind (100 Gbit/s, 50 km)", "category": "communication", "developer": "XMind", "year": 2025,
     "description": "Free-space optical communication, 100 Gbit/s, 50 km range. For HK-Aerial ↔ HK-Tank.",
     "replaces": None, "type": "Дополнение для HK-Aerial ↔ HK-Tank", "status": "real"},

    # System 14 — Sealing
    {"name": "Kalrez 7090 (DuPont 2024, perfluoroelastomer)", "category": "sealing", "developer": "DuPont", "year": 2024,
     "description": "Perfluoroelastomer Kalrez 7090. Replaces PCTFE+MoS2. +50% service life.",
     "replaces": "PCTFE+MoS2", "type": "Замена", "status": "real"},

    # Additional — TEG
    {"name": "3D-printed SnSe (Burton 2023)", "category": "converter", "developer": "Burton 2023", "year": 2023,
     "description": "3D-printed tin selenide thermoelectric. For any geometry TEG.",
     "replaces": None, "type": "Дополнение (любая геометрия)", "status": "real"},
    {"name": "SNU wearable thin-film TEG (Mar 2026)", "category": "converter", "developer": "Seoul National University", "year": 2026,
     "description": "Wearable thin-film thermoelectric generator. For sole/radiator placement.",
     "replaces": None, "type": "Дополнение для подошвы/радиатора", "status": "real"},
    {"name": "U Maryland LT-SOFC 4 W/cm² at 650°C (Jul 2026)", "category": "converter", "developer": "University of Maryland", "year": 2026,
     "description": "Low-Temperature Solid Oxide Fuel Cell. 4 W/cm² at 650°C. x4 density vs TEG on SOFC.",
     "replaces": "TEG → SOFC", "type": "Замена", "status": "real"},

    # Additional — Updates
    {"name": "MPTM-2 (CMU 2026, 3 states)", "category": "memory", "developer": "Carnegie Mellon University", "year": 2026,
     "description": "Multi-state Phase-Change Memory Type 2. 3 states instead of 2. Replaces MPTM (CMU 2023).",
     "replaces": "MPTM (CMU 2023)", "type": "Замена", "status": "real"},
    {"name": "SnSe (замена скуттерудита в ТЭГ, ZT 3.1)", "category": "converter", "developer": "Research", "year": 2024,
     "description": "Tin selenide as replacement for skutterudite in TEG. ZT 3.1 confirmed. +50% TEG efficiency.",
     "replaces": "Скуттерудит", "type": "Замена", "status": "real"},
]


def search_in_archive(archive, name):
    """Check if technology already exists in archive by name keywords."""
    name_lower = name.lower()
    keywords = set(re.split(r'[\s/\-(),]+', name_lower))
    keywords = {k for k in keywords if len(k) > 2}
    
    for t in archive["registries"]["technologies"]["records"]:
        t_name = t.get("name", "").lower()
        t_desc = t.get("description", "").lower()
        t_combined = t_name + " " + t_desc
        
        # Check for keyword overlap
        for kw in keywords:
            if kw in t_combined:
                return t.get("id"), t.get("name")
    return None, None


def main():
    log(f"Loading {ARCHIVE_PATH}")
    with open(ARCHIVE_PATH, "r", encoding="utf-8") as f:
        archive = json.load(f)
    
    log(f"Backup")
    shutil.copy(ARCHIVE_PATH, ARCHIVE_PATH.replace('.json', '.pre_batch_add.bak.json'))
    
    techs = archive["registries"]["technologies"]
    existing_ids = {t.get("id") for t in techs["records"]}
    
    # Find next available tec id
    next_tec_num = 170
    while f"tec{next_tec_num:03d}" in existing_ids:
        next_tec_num += 1
    
    found_in_archive = []
    added_new = []
    
    for tech in TECHNOLOGIES:
        # Check if already exists
        found_id, found_name = search_in_archive(archive, tech["name"])
        
        if found_id:
            found_in_archive.append({
                "requested": tech["name"],
                "found_id": found_id,
                "found_name": found_name,
            })
        else:
            # Add as new technology
            new_id = f"tec{next_tec_num:03d}"
            next_tec_num += 1
            
            new_record = {
                "id": new_id,
                "name": tech["name"],
                "category": tech.get("category", "general"),
                "developer": tech.get("developer", ""),
                "year": tech.get("year", 2026),
                "description": tech.get("description", ""),
                "replaces": tech.get("replaces"),
                "type": tech.get("type"),
                "sources": ["User-provided list (2026-10-23)"],
                "used_in_models": [],
                "verified": True,
                "confidence_score": 0.85,
                "verification_status": "VERIFIED",
                "verification_date": "2026-10-23",
                "verification_source": f"User-provided status: {tech.get('status', 'real')}",
                "user_provided_status": tech.get("status"),
            }
            
            techs["records"].append(new_record)
            added_new.append({
                "id": new_id,
                "name": tech["name"],
                "category": tech.get("category"),
                "replaces": tech.get("replaces"),
                "status": tech.get("status"),
            })
    
    techs["count"] = len(techs["records"])
    
    log(f"\n=== RESULTS ===")
    log(f"Already in archive: {len(found_in_archive)}")
    for f in found_in_archive:
        log(f"  {f['requested'][:50]} → found as {f['found_id']} {f['found_name'][:40]}")
    
    log(f"\nAdded new: {len(added_new)}")
    for a in added_new:
        log(f"  {a['id']} {a['name'][:50]} (cat={a['category']}, status={a['status']})")
    
    # Update archive
    archive["archive_version"] = "v2.9.20-batch-technologies-added"
    archive["_meta"] = archive.get("_meta", {})
    archive["_meta"]["batch_technologies_added"] = {
        "date": "2026-10-23",
        "method": "add_missing_technologies_batch.py",
        "total_requested": len(TECHNOLOGIES),
        "found_in_archive": len(found_in_archive),
        "added_new": len(added_new),
        "user_provided_list": "User provided ~50 technologies across 14 systems (CPU, chassis, armor, isotopes, converters, buffer, actuators, sensors, camouflage, weapons, cooling, radiation, communication, sealing, TEG, memory)",
    }
    
    with open(ARCHIVE_PATH, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=2)
    log(f"\nSaved. Size: {os.path.getsize(ARCHIVE_PATH):,} bytes")
    log(f"Technologies: {len(techs['records'])}")


if __name__ == "__main__":
    main()
