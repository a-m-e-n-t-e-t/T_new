---
date: 2026-10-22
iteration_number: 484
captured_at: 2026-10-22T17:45:40.350392+00:00
---

# Iteration #484

## User Request

Почему так много материалов и технологий в ожидании

## AI Response

Причина: в предыдущем отчёте pending_count считал ВСЕ не затронутые скриптом (включая уже verified), поэтому показал 113+162=275 pending. Реально только 17 materials + 24 technologies = 41 truly pending (остальные уже были verified). Round 2 применён! MATERIALS (9 verified): mat007 Gallinstan Ga-In-Sn (Wikipedia+ScienceDirect+MDPI, melting -19°C, surface tension 624 mN/m); mat009 Steel Ст3 ГОСТ 380 (Russian structural steel ~S235); mat010 Steel 45 ГОСТ 1050 (medium carbon ~0.45% C, AISI 1045 equiv); mat011 PCTFE (Wikipedia+Daikin Neoflon+Chemours Kel-F, fluoropolymer); mat013 Anodisc 47 (Whatman/GE Healthcare, Al₂O₃ membrane 47mm); mat014 TaB2 (Springer+ScienceDirect, Vickers 26-43 GPa, Young 402 GPa, up to 2000°C); mat016 Parylene C (SCS Coatings, ultra-thin conformal, pinhole-free); mat017 Silicone Rubber Shore 20A (siliconedabojin+jehbco, soft compliant rubber); mat018 FKM Viton (Chemours, specific gravity 1.7-1.9, Shore A 50-95). TECHNOLOGIES (6 verified): tec002 GR801 SoC Frontgrade Gaisler (Gaisler official, NOEL-V RISC-V + Akida, 28nm FDSOI, 50-100 krad TID); tec007 Ni-63 Betavoltaic 4H-SiC (DOE+NEI Magazine, half-life 100y → battery 50-100y, non-thermal); tec012 FD-SOI 22nm STMicroelectronics (ST+GlobalFoundries 22FDX+IEEE, UTBB, FBB, radiation immunity); tec016 4H-SiC Betavoltaic (ResearchGate, wider bandgap, higher efficiency); tec025 Rolls-Royce LiftSystem (Wikipedia+Rolls-Royce, F-35B STOVL, Collier Trophy 2001, $1.3B SDD); tec026 M134 Minigun (Wikipedia+Dillon Aero, 7.62×51mm, 2000-6000 rpm). NEW RATES: Materials 113/123 (91.9% ← was 84.6%, +7.3pp); Technologies 149/169 (88.2% ← was 84.6%, +3.6pp); Components 181/181 (100%); Models 17/167 (10.2%); OVERALL 460/640 (71.88% ← was 69.53%, +2.35pp). TRULY STILL PENDING (26 elements): 8 Materials — mat005 W-Ni-Fe, mat012 SACNT-SF, mat015 Belleville Washer, mat019 PCM RT35, mat023 TCP-PEEK-CF, mat024 PHDE UCLA 2022, mat026 CNT Fiber, mat027 Ti-MMC; 18 Technologies — tec003 FPSE Stirling NASA SRSC (related to stirling chain), tec006 TPV InGaAs, tec008 Po-210 RTG, tec010 M-rGO Supercap Monash, tec011 SACNT-SF Insulation, tec013 SOT-MRAM Everspin, tec014 TMR DO-254, tec015 Si-фотоника, tec017 W-Ni-Fe γ-screen, tec018 Anodisc 47 Membrane, tec019 PCTFE Seals, tec020 TCP-PEEK-CF Flex Bearings, tec021 Diamond FinFET HRL 2018, tec022 Al-graphene Battery, tec023 Graphene Supercapacitor 2026, tec029 COPV, tec030 3D LIDAR, tec031 AESA Radar. Backup: archive.pre_round2_verify.bak.json. Archive version: v2.9.14-round2-verified. Коммит 39a95d3 запушен.
