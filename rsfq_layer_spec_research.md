# RSFQ Layer Spec Research — MIT Lincoln Laboratory SFQ Process

## 1. Source Data

- **RSFQ Cell Library:** `/home/dabajabaza/Nutstore/Work/Project/sc_transmission_line/Rapid_Single_Flux_Quantum/RSFQlib` (v3.0, Stellenbosch University, IARPA SuperTools/ColdFlux)
- **Process:** MIT Lincoln Laboratory SFQ4ee / SFQ5ee (8 Nb-layer fully planarized process)
- **Key Reference:** Tolpygo et al., "Advanced Fabrication Processes for Superconducting Very Large Scale Integrated Circuits" (arXiv:1509.05081), IEEE Trans. Appl. Supercond., 2016
- **Supplementary:** Tolpygo et al., "Inductance of Circuit Structures for MIT LL Superconductor Electronics Fabrication Process With 8 Niobium Layers" (arXiv:1408.5828), IEEE Trans. Appl. Supercond., 2014

---

## 2. GDS Layer Number Mapping (Extracted from GDS Files + PDK Docs)

20 unique (layer, datatype=0) pairs found across RSFQ GDS files. Mapping derived from:
- Actual GDS file scan (gdstk library)
- PDK_design_1.md layer class definitions (line 160-163)
- SPIRA layer_setup.py naming convention (layer = metal_number × 10)

| GDS Layer | Datatype | Layer Name | Purpose | Material | Thickness |
|-----------|----------|------------|---------|----------|-----------|
| 1 | 0 | — | Border / outline | — | — |
| 2 | 0 | — | Text / annotation | — | — |
| 10 | 0 | **M0** | Bottom metal / bias routing | Nb | 200 nm |
| 11 | 0 | **I0** | Via M0-M1 (interlayer dielectric) | SiO2 | 200 nm |
| 19 | 0 | — | Process annotation / special | — | — |
| 20 | 0 | **M1** | Metal 1 / horizontal routing | Nb | 200 nm |
| 21 | 0 | **I1** | Via M1-M2 | SiO2 | 200 nm |
| 30 | 0 | **M2** | Metal 2 / vertical routing | Nb | 200 nm |
| 31 | 0 | **I2** | Via M2-M3 | SiO2 | 200 nm |
| 40 | 0 | **M4** | Ground plane | Nb | 200 nm |
| 41 | 0 | **I4** | Via M4-M5 (ground via) | SiO2 | 200 nm |
| 50 | 0 | **M5** | JJ top electrode | Nb | 135 nm |
| 51 | 0 | **J5** | Josephson junction definition | AlOx/Nb | ~170 nm |
| 52 | 0 | **I5** | Via M5-M6 | SiO2 | 170 nm |
| 54 | 0 | **C5J** | Junction contact | SiO2 | 70 nm |
| 55 | 0 | **R5** | Shunt resistor | Mo | 40 nm |
| 56 | 0 | **C5R** | Resistor contact | SiO2 | 70 nm |
| 60 | 0 | **M6** | JJ counter-electrode / inductor metal | Nb | 200 nm |
| 61 | 0 | **I6** | Via M6-M7 | SiO2 | 200 nm |
| 70 | 0 | **M7** | Top metal / bonding pads | Nb | 200 nm |

### Mapping Pattern
- Metal layers: GDS layer = `N × 10` where N is the metal number (M0→10, M1→20, ..., M7→70)
- Via/dielectric layers: GDS layer = `N × 10 + 1` (I0→11, I1→21, ..., I6→61)
- Special device layers share the 5× block: J5→51, I5→52, C5J→54, R5→55, C5R→56
- Note: M3 (layer 30 is M2; no separate M3 GDS layer found) — M3 uses the same GDS layer as M2 or is merged

**Unresolved:** Layer 19 may be an annotation or special purpose layer (not in SPIRA setup).

---

## 3. Physical Layer Stack — SFQ4ee Process Table

Source: Tolpygo et al., arXiv:1509.05081, Table I — "Critical Dimensions and Layer Parameters of SFQ4ee Process"

| Physical Layer | Litho Layer | Material | Thickness (nm) | Min Feature (nm) | Min Space (nm) | Rs (Ohm/sq) |
|---------------|-------------|----------|----------------|-----------------|----------------|-------------|
| M0 | M0 | Nb | 200 +/- 15 | 500 | 700 | — |
| A0 (dielectric) | I0 | SiO2 | 200 +/- 30 | 700 | 700 | — |
| M1 | M1 | Nb | 200 +/- 15 | 500 | 700 | — |
| A1 (dielectric) | I1 | SiO2 | 200 +/- 30 | 700 | 700 | — |
| M2 | M1 | Nb | 200 +/- 15 | 500 | 700 | — |
| A2 (dielectric) | I2 | SiO2 | 200 +/- 30 | 700 | 700 | — |
| M3 | M3 | Nb | 200 +/- 15 | 500 | 700 | — |
| A3 (dielectric) | I3 | SiO2 | 200 +/- 30 | 700 | 700 | — |
| M4 | M4 | Nb | 200 +/- 15 | 500 | 700 | — |
| A4 (dielectric) | I4 | SiO2 | 200 +/- 30 | 1000 | 1000 | — |
| M5 | M5 | Nb | 135 +/- 15 | 700 | 1000 | — |
| J5 | J5 | AlOx/Nb | ~170 +/- 15 | 700 | 1100 | — |
| A5b (dielectric) | I5 | SiO2 | 170 +/- 15 | 700 | 700 | — |
| R5 | R5 | Mo | 40 +/- 5 | 500 | 700 | 2 +/- 0.3 |
| A5c (dielectric) | C5 | SiO2 | 70 +/- 5 | 700 | 700 | — |
| M6 | M6 | Nb | 200 +/- 15 | 500 | 700 | — |
| A6 (dielectric) | I6 | SiO2 | 200 +/- 30 | 700 | 700 | — |
| M7 | M7 | Nb | 200 +/- 15 | 500 | 700 | — |
| A7 (passivation) | I7 | SiO2 | 200 +/- 30 | 1000 | 1000 | — |
| M8 (pad metal) | M8 | Au/Pt/Ti | 250 +/- 30 | 2000 | 2000 | — |

### SFQ5ee Differences (next generation)
- Minimum feature size reduced to 350 nm (from 500 nm)
- 9 superconducting layers: 8 Nb + 1 MoNx kinetic inductor (Tc ~ 7.5 K, ~8 pH/sq)
- MoNx resistor: 6 Ohm/sq (nonsuperconducting, Tc < 2 K)
- Additional mOhm-range sandwich resistor layer for flux release
- Jc: 100 uA/um2, minimum JJ diameter: 700 nm

---

## 4. Complete 3D Layer Stack (bottom to top)

For voxelization, layers are deposited in this order. Total stack height ~4.3 um above substrate.

```
Height (cumulative)  Layer    Material    Thickness  Function
─────────────────────────────────────────────────────────────────
   substrate         Si wafer  Si         —          Base substrate
   +0 nm            M0        Nb         200 nm     Bias routing
   +200 nm          A0        SiO2       200 nm     Dielectric
   +400 nm          M1        Nb         200 nm     Horizontal routing
   +600 nm          A1        SiO2       200 nm     Dielectric
   +800 nm          M2        Nb         200 nm     Vertical routing
  +1000 nm          A2        SiO2       200 nm     Dielectric
  +1200 nm          M3        Nb         200 nm     Signal routing
  +1400 nm          A3        SiO2       200 nm     Dielectric
  +1600 nm          M4        Nb         200 nm     Ground plane
  +1800 nm          A4        SiO2       200 nm     Dielectric (ground)
  +2000 nm          M5        Nb         135 nm     JJ top electrode
  +2135 nm          J5        AlOx/Nb    170 nm     Josephson junction
  +2305 nm          A5b       SiO2       170 nm     Dielectric
  +2475 nm          R5        Mo          40 nm     Shunt resistor
  +2515 nm          A5c       SiO2        70 nm     Dielectric
  +2585 nm          M6        Nb         200 nm     JJ counter-electrode / inductors
  +2785 nm          A6        SiO2       200 nm     Dielectric
  +2985 nm          M7        Nb         200 nm     Top metal / bonding pads
  +3185 nm          A7        SiO2       200 nm     Passivation
  +3385 nm          M8        Au/Pt/Ti   250 nm     Contact pads
```

---

## 5. Process Technology Details

### Josephson Junctions
- **Type:** Nb/AlOx-Al/Nb trilayer
- **Jc:** 100 uA/um2
- **Minimum diameter:** 700 nm
- **Gap voltage (Nb):** 2.8 mV (V_AB ~ 1.65 mV)
- **Fabrication:** Anodization of Al/Nb bilayer forms (AlNb)Ox barrier
- **80+ junction variants** in RSFQlib with Ic from 63 uA to 329 uA

### Via Technology
- Vias formed by etching contact holes in SiO2 dielectric
- Filled by Nb of the following wiring layer (conformal deposition)
- Standard via: 0.7 x 0.7 um (in connectors.py: I5 = 0.7 x 0.7 um)
- LEF default via cut: 2.2 x 2.2 um (for place-and-route at 10 um pitch)

### Design Rules (from LEF)
- Manufacturing grid: 0.01 um
- All routing metals M1-M7: WIDTH 4.4 um, SPACING 5.6 um, PITCH 10.0 um
- Track pitch: 10 um (fundamental design grid)
- Cell height: 70 um, typical width: 20 um

### Fabrication
- 200 mm Si wafers
- Nb sputtered in multi-chamber cluster tool (Applied Materials Endura)
- SiO2 deposited by PECVD at 150 C (Novellus Sequel)
- Full planarization by CMP (Applied Materials Mirra)
- Photolithography: 248 nm stepper (Canon FPA-3000 EX4)
- Etching: Cl-based for metals, F-based for dielectrics (Applied Materials Centura)
- 14 mask steps (NGST process), 24 mask steps (MIT LL SFQ5ee)

### Electrical Parameters
- Nb sheet resistance: ~0.1 Ohm/sq (at 4.2 K, superconducting)
- Mo resistor sheet resistance: 2 Ohm/sq (SFQ4ee), 6 Ohm/sq (SFQ5ee variant)
- Sheet inductance: ~1.13 pH/sq (geometric + kinetic)
- Nb London penetration depth: ~90 nm (thin films ~35 nm)
- Operating temperature: 4.2 K (liquid He)
- Nb critical temperature: 9.2 K

---

## 6. GDS Files in RSFQ Library

### v3.0 (current)
- 65 GDS files in `RSFQlib/mitll_*/THmitll_*_v3p0.GDS`
- 35 distinct cell types: JTL, JTLT, SPLIT, SPLITT, MERGE, MERGET, AND2, AND2T, OR2, OR2T, XOR, XORT, NOT, NOTT, XNOR, DFF, DFFT, NDRO, NDROT, BUFF, BUFFT, DCSFQ, PTLTX, PTLRX, SFQDC, ALWAYS0, ALWAYS0T
- "T" suffix = PTL (Passive Transmission Line) variant
- Bias: 2.6 mV voltage source, integrated bias on M0, bias pillars M0-M6

### v2.1 (legacy)
- 33 GDS files in `Old Versions/v2p1/mitll_*/LSmitll_*_v2p1.GDS`

---

## 7. Key Files in RSFQ Library

| File | Purpose |
|------|---------|
| `Pcell_Subcells/layer_setup.py` | SPIRA layer aliases (19 layers) |
| `Pcell_Subcells/jj.py` | 80+ Josephson junction PCell variants (~4000 lines) |
| `Pcell_Subcells/connectors.py` | Multi-layer via stack connectors |
| `lef_files/lef_*.lef` | LEF design rules for 2-7 metal stacks |
| `PDK_design_1.md` | PDK guide with layer class definitions (~2343 lines) |
| `PDK_design_2.md` | PDK guide with process parameters (~1903 lines) |
| `Doc/ColdFlux_RSFQ_Logic_Cell_Library_for_MIT_LL_SFQ_Process_v3p0.pdf` | Main user manual |

---

## 8. Data Sources & References

1. **Tolpygo et al., 2016** — "Advanced Fabrication Processes for Superconducting Very Large Scale Integrated Circuits" (arXiv:1509.05081) — THE definitive source for MIT LL SFQ4ee/SFQ5ee layer thicknesses
2. **Tolpygo et al., 2014** — "Inductance of Circuit Structures for MIT LL Superconductor Electronics Fabrication Process With 8 Niobium Layers" (arXiv:1408.5828) — Cross-section data and inductance parameters
3. **MIT LL Superconducting IC page** — https://www.ll.mit.edu/research-and-development/advanced-technology/microsystems-prototyping-foundry/superconducting
4. **NSA Superconducting Technology Assessment** — `/papers/SUPERCONDUCTING TECHNOLOGY ASSESSMENT.pdf` — Appendix I: fabrication cross-sections
5. **RSFQ Technology Physics & Devices** — `/papers/RSFQ_technology_Physics_and_devices.pdf`
6. **ColdFlux Cell Library v3.0 Report** — `/RSFQlib/Doc/ColdFlux_RSFQ_Logic_Cell_Library_for_MIT_LL_SFQ_Process_v3p0.pdf`

---

## 9. Layer Stack JSON Fix Log (2026-03-28)

Rewrote `examples/RSFQ/rsfq_layer_stack.json` based on research findings. All 20 GDS layers from actual RSFQ GDS files verified against the stack. Key corrections:

### GDS Layer Number Fixes
- M1: 19 → **20** (old was wrong)
- M2: 21 → **30** (old was wrong; 21 is I1 via)
- R5: 52 → **55** (old mapped to I5 via)
- J5: 55 → **51** (old mapped to R5 resistor)
- M6: 61 → **60** (61 is I6 via)
- M3/I3 added as layers 33/34 (not in current RSFQlib cells but part of full SFQ4ee process)

### Material Fixes
- R5 resistor: "mn" → **"mo"** (molybdenum, not manganese)
- M7 top metal: "sio2" → **"nb"** (Nb wiring layer, not passivation)
- Layer 1: "vdd" → **"annotation"** (cell border/outline, not a power net)

### Thickness Fixes (all from Tolpygo et al. Table I)
- M5: 0.4 → **0.135** (JJ base electrode is thinner at 135 nm)
- J5: 0.1 → **0.17** (~170 nm Nb/AlOx/Nb trilayer)
- R5: 0.05 → **0.04** (Mo resistor is 40 nm)
- M4: 0.3 → **0.2** (same 200 nm Nb as other metals)
- M7: 0.5 → **0.2** (200 nm Nb, not 500 nm SiO2)

### Z-Height Fixes (cumulative stack from Tolpygo process table)
All z-heights recalculated from the real process stack order. Total stack height: ~3.0 um (M0 at z=0 to M7 top at z=3.015).

### Missing Layers Added
- All 7 via layers: I0 (11), I1 (21), I2 (31), I3 (34), I4 (41), I5 (52), I6 (61)
- Junction contact: C5J (54)
- Resistor contact: C5R (56)
- M3 (33) and I3 (34) — not in current RSFQlib cells but part of full process

### Verification
Cross-checked all 20 unique (layer, datatype) pairs from actual GDS files against the new JSON — 100% match. Only layers not in GDS: substrate (99, virtual), m3 (33), i3 (34).

### Key Design Rules for Voxelizer
- GDS layer numbering pattern: metals use `N×10` (M0→10, M1→20, ..., M7→70), vias use `N×10+1`
- Exception: device layers in the "5" block: J5=51, I5=52, C5J=54, R5=55, C5R=56
- Via GDS polygons represent etched holes in SiO2 dielectric, filled with Nb → render as nb material
- M5 is deliberately thinner (135 nm vs 200 nm) — it's the JJ base electrode
- The JJ (J5) sits on top of M5; I5 dielectric (170 nm) fills around it after planarization
- R5 Mo resistor (40 nm) sits on planarized I5 surface
- C5J/C5R contact vias connect through remaining dielectric up to M6
