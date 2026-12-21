# Current CEA source snapshot — supersedes earlier pre-upload inventory

**Snapshot date:** 2026-12-21  
**Source repository:** \`vitoldsvisvaldis-bit/formulas\`  
**Source commit:** \`183b0fa0d2682a255d57d5df6eed115ed4e18834\`

The earlier inventory in this document's §2.2 described the pre-upload \`formulas\` tree (35 entries) and stated that the local CEA archive had not yet been published. That description is historical and is no longer the current repository state.

Verified post-upload state:
- recursive remote tree: 1,623 entries, not truncated;
- \`CEA\` subtree: 1,587 entries;
- \`CEA\` files: 1,295;
- \`CEA\` directories: 292;
- three Git LFS objects uploaded successfully (511 MB total transfer);
- \`symbols.tsv\` and \`mechanism_candidates.tsv\` were accepted as regular Git blobs, with GitHub large-file warnings.

The uploaded corpus is now available in \`formulas/main\`. The prior note that historical Arduino source was absent from the **SW_Station** tree remains true: source presence in \`formulas\` does not mean it is integrated into the SW_Station firmware baseline.

See [CEA Source-Code Audit and Reusable Calculations](CEA_SOURCE_CODE_AUDIT_2026-12-21.md) for the targeted content review, identified defects, and safe integration disposition.

---

**Historical reconciliation follows.** The original pre-upload analysis is preserved below for provenance. Use the snapshot above for current repository inventory.

# Imported CEA Evidence Reconciliation

**Document status:** Research synthesis / source reconciliation  
**Version:** 1.0  
**Date:** 2026-12-21  
**Target:** SW_Station  
**Authority:** This document records imported historical evidence and public-source findings. It does not authorize hardware actuation or establish calibration.

## 1. Purpose

SW_Station is a focused pH / EC measurement and liquid-dosing subsystem. The wider CEA material contains useful firmware, backend, crop-steering, nutrient-recipe, and visualization work. Those materials are related, but they are not automatically the same hardware revision or runtime.

This document brings forward relevant evidence while preserving provenance and maturity boundaries.

## 2. Source inventory and provenance

### 2.1 Repositories visible through the connected GitHub accounts

The connected primary account currently lists ten repositories: recon, recon-refactoring, SW_Station, WT, BB, work, study, docs, busines-, and formulas.

The connected secondary account currently lists four repositories: Landingpage, sovereign-engineering-platform, golden-greens-spatial-system, and -.

This is the inventory returned by the connected accounts at the time of this audit. It is not proof that every private repository owned by the user is accessible through the integration.

### 2.2 formulas repository

The current GitHub main tree of vitoldsvisvaldis-bit/formulas contains 35 entries, including:
- two SVG knowledge/architecture maps;
- seven HTML widget files;
- two pasted formula text files;
- screenshots and visual references.

The remote tree is not the same as the larger local CEA archive previously reported by the user (5,060 files / approximately 1.6 GB). The CEA local archive was reported as not yet published. It must not be described as fully ingested into this GitHub repository.

### 2.3 Imported private CEA source evidence

The Library contains imported source manifests and historical engineering exports. Relevant evidence identifies:
- an IntegratedController.ino private source artifact for an ATmega4809-based CEA controller;
- a Flask / Socket.IO / pyserial greenhouse backend;
- a 24-field serial CSV interface;
- reconnect/retry handling in the backend;
- sensor acquisition, pH calibration/Nernst compensation, non-blocking millis() scheduling, PWM pump and thyristor interfaces in the historical firmware description;
- a separate FSM test slice recorded as 8 passed.

These are historical private-source findings recorded in imported evidence. They are not present as source files in the current SW_Station Git tree. The 8-test result is not a test result for SW_Station and does not prove HIL, commissioning, or dosing safety.

The imported backend manifest exposes only the beginning of the 24-field header:
t1,h1,vpd1,w1,t2,h2,vpd2,w2,w_avg, ph_raw_...
The remainder of the field list is truncated in the manifest preview. Therefore this document does not invent the remaining field names, units, or positions. The exact parser and firmware print statement must be recovered from the original source files before a canonical protocol schema is published.

### 2.4 Other CEA materials

The Library contains CEA_Mathematical_Reference_v0.1.docx, historical source manifests, and CEA widgets. The mathematical reference covers:
- ADC code-to-voltage conversion and sampling statistics;
- pH activity, Nernst slope, calibration slope and offset;
- SEN0244 EC/TDS conversion and calibration;
- individual Kamoer flow calibration and dose timing;
- chemical titration and material balance;
- supply sizing, voltage drop, and measurement uncertainty.

The widget widget_17dc13d4-2700-41af-805c-0d6d98c3bbea.html contains a 12-week illustrative table with four phases (vegetative, flowering, PK window, flush), salt fields, EC, pH, temperature, RH and VPD. A separate widget_mobile_fixed.html contains similar data. These are exploratory visualizations, not identified crop recipes or verified agronomic prescriptions.

## 3. Historical controller/backend integration: reusable elements

The historical CEA implementation provides useful design patterns for a future SW_Station host interface:
- non-blocking firmware scheduling;
- explicit sensor acquisition and conversion;
- a serial telemetry boundary between MCU and host;
- host-side reconnect/retry behavior;
- REST-facing operator/service interfaces;
- separation between controller-side physical I/O and host-side presentation.

For SW_Station, these patterns must be narrowed to the pH / EC / temperature / pump subsystem. Environmental control fields (DHT/VPD/light/gas) do not belong in the SW_Station telemetry contract unless a specific interface requirement is established.

### 3.1 Required protocol recovery

Before reusing the historical 24-field CSV:
1. Recover the exact IntegratedController.ino source and the matching backend parser.
2. Extract the exact output statement and parser indexes.
3. Build a field map: index, field name, unit, source sensor, validity rule, update rate.
4. Identify empty-field, NaN, overflow, and delimiter behavior.
5. Check serial line framing, maximum line length, baud rate, and reconnect semantics.
6. Compare the firmware producer and backend consumer at the same historical revision.
7. Only then decide whether SW_Station should adopt, subset, or version a protocol.

A field order reconstructed from an incomplete preview is not an interface specification.

## 4. Nutrient schedule widget: extraction and disposition

### 4.1 Values found in the 12-week widget

| Phase | Weeks | Ca(NO3)2 g/L | KNO3 g/L | NH4NO3 g/L | KH2PO4 g/L | MgSO4 g/L | Aquamix ml/L | EC mS/cm | pH | Temp °C | RH % | VPD kPa |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Vegetative | 1–4 | 0.58 | 0.10 | 0.10 | 0.38 | 0.60 | 0.40 | 1.65 | 6.0 | 24 | 68 | 0.95 |
| Flowering | 5–8 | 0.35 | 0.10 | 0.10 | 0.65 | 0.55 | 0.40 | 1.80 | 6.0 | 23 | 58 | 1.15 |
| PK window | 9–10 | 0.35 | 0.10 | 0.10 | 1.00 | 0.55 | 0.40 | 2.15 | 5.8 | 22 | 51 | 1.30 |
| Flush | 11–12 | 0 | 0 | 0 | 0 | 0 | 0 | 0.20 | 6.2 | 21 | 48 | 1.25 |

**Disposition: RESEARCH DATA ONLY — DO NOT USE AS SW_Station SETPOINTS OR PUMP DOSE VOLUMES.**

Missing information prevents chemical or agronomic validation:
- crop species and cultivar;
- hydroponic system and root-zone configuration;
- source-water analysis, alkalinity, hardness, sodium, chloride and baseline EC;
- fertilizer product identity, grade, purity and hydrate form;
- exact meaning of g/L (final tank concentration, stock solution concentration, or preparation concentration);
- micronutrient composition and chelate type of Aquamix;
- stock dilution/injection ratios;
- final elemental ppm and ionic balance;
- target reservoir volume, replenishment strategy and water uptake;
- experimental plant response and tissue/solution analysis.

### 4.2 Chemical compatibility warning

The widget's preparation instructions place calcium nitrate and phosphate/sulfate salts in one mixing sequence. This cannot be accepted as a concentrated stock preparation procedure without solubility and concentration data.

Penn State Extension recommends separating concentrated calcium stock from phosphate and sulfate concentrates to reduce precipitation risk. For a final dilute working solution, compatibility depends on final concentrations, pH, water chemistry, and mixing order. The stock-tank rule must not be confused with a blanket prohibition on all final-solution co-presence.

Therefore:
- do not create a combined concentrated stock from the widget sequence;
- identify fertilizer grades and hydrate forms;
- calculate elemental concentrations and ionic charge balance;
- test dissolution and precipitation in a jar test at actual stock concentration and temperature;
- document A/B stock separation and injection dilution before automation.

### 4.3 EC is not a nutrient composition analyzer

EC represents the aggregate conductivity of dissolved ions. It cannot determine whether N, P, K, Ca, Mg, S or micronutrients individually meet their targets. Ion uptake and accumulation are not equal, so a reservoir may reach target EC while its ionic composition drifts.

SW_Station may use EC for solution-strength monitoring and bounded replenishment logic only when the recipe is known and validated. It must not infer individual ion deficits from EC alone. Periodic solution analysis or a validated mass-balance model is needed for ionic composition control.

## 5. Kamoer NKP: manufacturer data and model ambiguity

### 5.1 NKP reference flow data

The Kamoer NKP manual copy indexed in public sources lists the following reference values at 20 °C and atmospheric pressure:

| Tube code | Tube ID × OD | 12 V DC reference flow | Material |
|---|---|---:|---|
| S04 | 1.0 × 3.0 mm in one manual table | ≥10 ml/min | Silicone |
| S08 | 2.5 × 4.5 mm | ≥55 ml/min | Silicone |

The manual warns that actual flow depends on fluid, outlet pressure and motor-speed variation. These are catalogue references, not SW_Station calibration coefficients.

### 5.2 Tube-size discrepancy

Other Kamoer catalog material lists S04 as 1.0 × 3.3 mm, while the NKP manual copy lists 1.0 × 3.0 mm. The exact tubing variant installed in each pump must be read from its label or measured. Do not silently normalize these dimensions.

### 5.3 Silicone lifetime limitation

The NKP manual's ≥200 h silicone tube lifetime is reported under a specific test condition (pure water, approximately 20 °C, no pressure, continuous pump operation near the stated speed). It is not a guaranteed service interval for nutrient salts, acid/base reagents, or other chemicals.

Chemical compatibility and replacement interval must be based on the actual reagent, tubing grade, temperature, duty cycle and observed wear. PharMed BPT is a distinct tubing option with different compatibility/lifetime properties; do not assume installed S tubing is BPT.

## 6. Measurement and process implications for SW_Station

### 6.1 pH and EC are different control observables

- pH is logarithmic and relates to hydrogen-ion activity.
- EC is an aggregate ionic conductivity measurement.
- pH correction volume depends on reagent concentration, water alkalinity/buffer capacity, reservoir volume and mixing.
- EC correction volume depends on concentrate composition, concentration, dilution and current solution composition.

A single generic dose-per-pH or dose-per-EC coefficient is not valid across different water sources and recipes.

### 6.2 Minimum process model inputs

Before closed-loop dosing is considered, record:
- reservoir working volume and minimum/maximum levels;
- water source and water analysis;
- alkalinity as CaCO3 equivalent;
- reagent identity, concentration and lot;
- reagent-specific pump channel;
- mixing/recirculation geometry and flow;
- sensor location relative to injection and return;
- measured mixing and sensor settling time;
- titration curve for pH correction;
- EC response curve for each nutrient concentrate;
- maximum single and cumulative dose;
- safe process envelope and abort conditions.

### 6.3 Safe initial dosing policy

Initial integrated validation should use a benign test liquid and a separate collection vessel. For chemical tests:
1. characterize pump volume delivery independently;
2. validate the fluid route and material compatibility;
3. measure solution volume and baseline chemistry;
4. inject one reagent at a time;
5. mix and wait for measured stabilization;
6. remeasure pH, EC and temperature;
7. record the response curve;
8. stop on invalid/stale sensors, unexpected response or dose limit.

No recipe or actuator parameter is promoted from a visualization directly into firmware configuration.

## 7. Source reconciliation and evidence status

| Item | Source | Current status | SW_Station disposition |
|---|---|---|---|
| SEN0244 voltage/range/no temperature sensor | DFRobot SEN0244 wiki | Manufacturer specification | Reused in measurement reference |
| GravityTDS polynomial/order/ADC scale | DFRobot official library source | Source-verified | Reused; model ID required |
| 1413 µS/cm calibration point | DFRobot calibration guide/library | Manufacturer procedure | Reused as calibration reference |
| NKP S04/S08 reference flow | Kamoer NKP manual copy | Catalogue reference | Do not use as pump calibration |
| 24-field serial protocol | Imported historical backend manifest | Header incomplete | Recover exact producer and parser |
| ATmega4809 firmware features | Imported private evidence summary | Historical source inspected; file absent here | Architecture context only |
| 12-week salt/EC/pH/VPD schedule | Imported HTML widget | Illustrative data, provenance incomplete | Do not use as recipe or setpoints |
| Nutrient compatibility | Penn State Extension | General technical guidance | Use to design stock-separation tests |
| EC limitations | Oklahoma State / Missouri Extension | Extension guidance | EC not used to infer individual ions |

## 8. Public primary and institutional references

1. DFRobot SEN0244 specification and FAQ: https://wiki.dfrobot.com/sen0244
2. DFRobot SEN0244 calibration procedure: https://wiki.dfrobot.com/sen0244/docs/20304
3. DFRobot GravityTDS implementation: https://github.com/DFRobot/GravityTDS/blob/master/GravityTDS.cpp
4. DFRobot GravityTDS header: https://github.com/DFRobot/GravityTDS/blob/master/GravityTDS.h
5. Kamoer NKP Product Manual CPBZ-NKP-01 A8 (publicly indexed manual copy): https://m.media-amazon.com/images/I/81o9jakHMZL.pdf
6. Penn State Extension, Hydroponics Systems: Nutrient Solution Programs and Recipes: https://extension.psu.edu/hydroponics-systems-nutrient-solution-programs-and-recipes
7. Oklahoma State University Extension, Electrical Conductivity and pH Guide for Hydroponics: https://extension.okstate.edu/fact-sheets/electrical-conductivity-and-ph-guide-for-hydroponics
8. University of Missouri Extension, Hydroponic Nutrient Solutions: https://extension.missouri.edu/publications/g6984
9. University of Florida IFAS, How Efficient Are Hydroponic Lettuce Production Systems in Nutrient Usage Under Low and High Salinity?: https://ask.ifas.ufl.edu/publication/AE610

## 9. Next source-recovery tasks

| ID | Task | Required artifact | Priority |
|---|---|---|---|
| SRC-001 | Recover original IntegratedController.ino | Exact source file + hash/commit | P0 |
| SRC-002 | Recover matching backend app.py / parser | Exact source file + hash/commit | P0 |
| SRC-003 | Recover complete 24-field protocol | Producer/consumer crosswalk | P0 |
| SRC-004 | Identify exact ATmega board and pin map | Board label, schematic, source constants | P0 |
| SRC-005 | Recover actual pH calibration table and coefficients | Raw calibration points + model | P1 |
| SRC-006 | Recover EC/TDS implementation and ADC reference | Source code + hardware configuration | P1 |
| SRC-007 | Identify temperature sensor and measurement location | Part number + wiring | P1 |
| SRC-008 | Identify reagent and pump routing | Hydraulic diagram + reagent labels | P0 |
| SRC-009 | Recover widget provenance and crop/system context | Original design note / source chat / recipe source | P1 |
| SRC-010 | Convert useful math into tested pure functions | Source + unit tests + reference vectors | P1 |

**Current release status remains unchanged:** this reconciliation improves the engineering knowledge base; it does not mark firmware, calibration, hardware tests, or automatic dosing as verified.
