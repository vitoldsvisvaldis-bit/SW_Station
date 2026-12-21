# SW_Station — Project Baseline and Decision Register

**Document status:** Engineering baseline / controlled working document  
**Version:** 1.1  
**Scope:** Measurement and liquid-dosing subsystem  
**Repository baseline at 2026-12-21 audit:** main, commit 85c03aa42ed4e4be082177e6e2e8d4d5a80da142

## 1. Purpose

This document establishes the current repository baseline, separates confirmed project facts from design proposals, and records decisions that must remain stable across hardware, firmware, calibration, and test work.

The repository describes a measurement and dosing subsystem for a controlled-environment agriculture (CEA) nutrient solution. It is not evidence of a completed or validated production installation.

## 2. System boundary

Included:
- pH measurement using an analog pH interface and BNC electrode.
- Conductivity measurement using DFRobot Gravity TDS Meter V1.0, SEN0244, and its probe.
- Temperature input required for defensible pH/EC compensation.
- Four independently controlled Kamoer NKP peristaltic pump channels.
- Controller firmware, calibration data, telemetry, safety interlocks, and verification records.

Outside this repository's verified implementation boundary:
- Greenhouse environmental control (lighting, HVAC, CO2, VPD, irrigation scheduling).
- Nutrient recipe optimization and crop-specific agronomy.
- Remote AI/LLM control of physical actuators.
- Certified electrical design or conformity assessment.

The controller is the deterministic authority for sensor validity, operating limits, pump interlocks, and actuator outputs. External software may provide bounded setpoints and collect telemetry. It must not bypass firmware safety limits.

## 3. Evidence classification

Use these labels in all project documents and commits:

| Label | Meaning | Permitted use |
|---|---|---|
| FACT | Directly present in repository, measured, or supported by an identified primary source | May be stated as established |
| INFERENCE | Derived from known facts using an explicit reasoning chain | Must show the derivation |
| DESIGN | Chosen architecture or implementation proposal | Must not be presented as tested |
| HYPOTHESIS | A claim that requires an experiment | Must have a verification method |
| UNVERIFIED | Required information not yet observed or measured | Must remain open |
| VERIFIED | A test passed with a retained record and stated acceptance criterion | May be used as a release claim |

A catalogue value is not a measured value. A formula is not a calibration. A passing compile is not a hardware verification.

## 4. Current inventory

### 4.1 Measurement hardware

| Item | Current record | Status |
|---|---|---|
| pH interface | Analog pH module + BNC electrode | FACT at family level |
| pH interface exact model | Not identified from a legible hardware label | UNVERIFIED |
| EC/TDS interface | Gravity TDS Meter V1.0, SEN0244 + probe | FACT from project README |
| SEN0244 supply | 3.3–5.5 V | Manufacturer specification |
| SEN0244 analog output | 0–2.3 V | Manufacturer specification |
| SEN0244 nominal range | 0–1000 ppm TDS | Manufacturer specification |
| SEN0244 stated accuracy | ±10% full scale at 25 °C | Manufacturer specification |
| Temperature sensor for liquid | Not identified in current repository | UNVERIFIED |
| Controller board | ATmega-based controller is stated; exact target is not frozen in this repository | UNVERIFIED |

SEN0244 has no built-in temperature sensor. A separate sensor must provide the liquid temperature if automatic temperature compensation is enabled.

### 4.2 Pump hardware

| Channel | Recorded pump configuration | Individual flow |
|---|---|---|
| PUMP_01 | Kamoer NKP S08 | UNCALIBRATED |
| PUMP_02 | Kamoer NKP S08 | UNCALIBRATED |
| PUMP_03 | Kamoer NKP S04 | UNCALIBRATED |
| PUMP_04 | Kamoer NKP S04 | UNCALIBRATED |

The reagent assigned to each channel is not recorded. Do not assign acid, base, nutrient concentrate, or water to a channel until the physical tubing route and reagent label have been checked.

The README records nominal S04/S08 tubing dimensions and catalogue flow figures. Those values are reference data only. They are not acceptable as per-channel calibration constants.

### 4.3 Existing repository artifacts

| Path | Role | Status |
|---|---|---|
| README.md | Engineering audit and integration brief | Existing |
| CEA_Mathematical_Reference_v0.1 | Calculation reference | Existing; equations require model-specific qualification |
| PS | CEA system context / rationale | Existing; not firmware specification |
| docs/engineering/KAMOER_PUMP_DOSING_PRIME_CALIBRATION.md | Pump dosing design note | Existing; design proposal, not hardware validation |
| Screenshot_20261212_203128.png | Reference image | Existing; contents not treated as verified wiring without inspection |
| Screenshot_20261212_203146.png | Reference image | Existing; contents not treated as verified wiring without inspection |

**Important repository gap:** the current Git tree does not contain the Arduino source files named in README.md (IntegratedController.ino and Crop Steering Firmware.ino). They are referenced as source material but are not part of this repository snapshot. Firmware changes cannot be safely implemented or claimed as integrated until the actual source and target board are added and reviewed.

## 5. Frozen design principles

1. Measure first; actuate only from validated state.
2. EC is the primary conductivity measurement. TDS is a derived display value, not an independent sensor measurement.
3. Keep pH and EC measurement chains separately identifiable and calibratable.
4. Measure liquid temperature independently; never silently assume 25 °C when claiming compensated data.
5. Calibrate all four pumps independently.
6. Use measured flow for volume estimates. Catalogue flow is not a calibration constant.
7. Use non-blocking timing for pump operation.
8. Default all pump outputs to OFF at boot, reset, watchdog event, and fault.
9. Invalid, stale, out-of-range, or uncalibrated sensor data must inhibit automatic dosing.
10. Enforce maximum runtime and dose limits in firmware, not only in a host application.
11. Do not enable reverse/retract operation in the initial pump implementation without a separately verified hardware and hydraulic requirement.
12. AI/LLM components may analyze data or propose setpoints; deterministic firmware retains actuator authority and safety interlocks.

## 6. Open engineering inputs

| ID | Input | Required evidence | Blocks |
|---|---|---|---|
| HW-001 | Exact controller board and MCU variant | Board marking, schematic, build target | Firmware pin/ADC configuration |
| HW-002 | pH module exact model and supply | Board marking, schematic, datasheet | pH analog front-end assumptions |
| HW-003 | Actual pH electrode model | Electrode label/datasheet | Calibration and maintenance limits |
| HW-004 | Liquid temperature sensor model and location | Part number, wiring, measured placement | Temperature compensation |
| HW-005 | ADC reference and analog supply topology | Schematic and measured reference voltage | Voltage conversion |
| HW-006 | Four pump voltage/current labels | Pump labels and current measurements | Driver and supply sizing |
| HW-007 | Pump driver topology | Part number and schematic | Output logic and protection |
| HW-008 | Reagent mapping PUMP_01..04 | Physical tubing trace and labels | Dose selection |
| HW-009 | Reagent identity/concentration/material compatibility | Product SDS/technical data and tubing compatibility | Chemical dosing |
| HW-010 | Reservoir volume and mixing arrangement | Measured volume and hydraulic layout | Dose model and settling time |
| HW-011 | Firmware source baseline | Source files, commit, build instructions | Implementation |
| HW-012 | Required operating limits | Approved process specification | Automatic control enablement |

## 7. Decision register

| ID | Decision | Status | Rationale |
|---|---|---|---|
| DEC-001 | EC is the primary conductivity value; TDS is derived | ACCEPTED | TDS factor depends on solution composition and selected scale |
| DEC-002 | Use independent calibration for each pump | ACCEPTED | Unit-to-unit and hydraulic variation |
| DEC-003 | Initial pump drive is full-voltage ON/OFF through a suitable driver | DESIGN BASELINE | Fewer variables than PWM during first validation |
| DEC-004 | Use non-blocking pump timing | ACCEPTED | Measurement and safety tasks must continue while a pump runs |
| DEC-005 | Require PRIME/READY state before volumetric dosing | DESIGN BASELINE | Prevent air-filled tubing from being counted as delivered dose |
| DEC-006 | Do not implement RETRACT in initial version | DEFERRED | Requires a proven anti-drip or pressure-relief need |
| DEC-007 | Sequential dosing only in initial version | DESIGN BASELINE | Reduces chemical interaction and supply-transient complexity |
| DEC-008 | No automatic dosing before hardware limits and calibration are present | ACCEPTED | Prevents unbounded actuation from incomplete inputs |
| DEC-009 | Temperature compensation requires a measured liquid temperature | ACCEPTED | SEN0244 probe has no temperature sensor; pH electrode slope is temperature-dependent |

## 8. Release gates

### Gate A — Inventory complete
All hardware identities, wiring, supply rails, pump drivers, reagent assignments, and firmware source baseline are recorded.

### Gate B — Measurement verified
pH and EC calibration records exist; liquid temperature is measured; raw ADC/voltage data and stability evidence are retained; interaction tests pass.

### Gate C — Pump channels verified
Each pump has a calibration record, repeatability results, minimum repeatable dose, PRIME procedure, and safe maximum runtime.

### Gate D — Closed-loop dosing eligible
Chemical titration data, process limits, maximum single/cumulative dose, mixing/settling time, and independent safety behavior are approved and tested.

A gate may not be marked VERIFIED based only on documentation or simulation.

## 9. Change control

For any change affecting firmware, wiring, calibration, chemical routing, or safety:
1. Record the current revision and hardware configuration.
2. Preserve the previous known-good source and calibration record.
3. Stage the change separately.
4. Build and run relevant tests.
5. Verify behavior on the target hardware.
6. Activate only after the release gate passes.
7. Record commit, test evidence, and rollback path.

## 10. Current project status

**Documentation baseline:** expanded.  
**Hardware integration:** not verified by this repository snapshot.  
**Firmware implementation:** not present in the current Git tree.  
**Measurement calibration:** procedure documented; device-specific calibration values absent.  
**Pump calibration:** procedure documented; per-channel values absent.  
**Automatic dosing:** NOT ENABLED / NOT VERIFIED.

This status is intentionally conservative. Unknown physical values are represented as open inputs rather than invented configuration.
