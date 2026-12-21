# SW_Station Firmware Architecture and Safety Contract

**Document status:** Architecture specification / implementation target  
**Version:** 1.0  
**Implementation status:** NOT IMPLEMENTED / NOT VERIFIED

## 1. Purpose and constraint

Define the firmware structure required to integrate pH, EC/TDS, temperature, and four peristaltic pump channels on the selected ATmega-class controller.

The current repository tree does not contain the referenced Arduino sketches. This document is therefore a target architecture, not a claim that the behavior already exists. Before implementation, add the actual source files, exact board target, pin map, wiring diagram, and build environment.

## 2. Control authority

The microcontroller firmware owns:
- sensor acquisition and validity;
- calibrated engineering values;
- process state;
- operating envelopes and dose limits;
- pump state machines;
- output interlocks;
- fault latching and safe shutdown.

A host application may send bounded configuration or target values and receive telemetry. It must not directly toggle pump pins or bypass the firmware state machine.

AI/LLM services are advisory only. They may analyze telemetry and propose a target within configured limits. They are not part of the safety path and must not directly control physical I/O.

## 3. Logical layers

| Layer | Responsibility | Must not do |
|---|---|---|
| HAL | GPIO, ADC, timers, EEPROM/NVM, serial, watchdog | Contain process policy |
| Acquisition | Sample pH, EC, temperature | Trigger dosing |
| Signal processing | Filtering, calibration, compensation | Hide invalid/stale data |
| State estimator | Maintain current measured state and quality flags | Invent values when a sensor fails |
| Deterministic controller | Evaluate targets, limits, dose requests | Bypass safety limits |
| Pump manager | PRIME, READY, DOSE, SETTLING, FAULT | Run without an authorized request |
| Safety supervisor | Enforce hard bounds, timeout, interlocks, stop | Depend on host availability |
| Telemetry | Publish state, measurements, faults, calibration IDs | Block control timing |

## 4. Main state machine

Suggested top-level states:

- BOOT
- SELF_TEST
- IDLE
- MEASURING
- VALIDATING
- READY
- DOSING
- MIXING
- SETTLING
- FAULT_LATCHED
- SERVICE_MODE

Transitions must be explicit and logged. Any reset starts with all pump outputs OFF. A restart must not restore a previous active pump command.

### 4.1 Safe boot sequence

1. Configure all pump output pins to the electrical OFF state before enabling other application functions.
2. Initialize watchdog and monotonic scheduler.
3. Load configuration and calibration records.
4. Validate record version, length, CRC, and permitted ranges.
5. If configuration is missing or invalid, enter SERVICE_MODE or FAULT_LATCHED; do not dose.
6. Initialize sensor interfaces.
7. Perform sensor plausibility checks.
8. Enter IDLE/READY only when required inputs and interlocks are valid.

The electrical OFF state depends on the actual driver topology and must be confirmed from the schematic. Do not assume LOW is OFF without checking the driver.

## 5. Measurement pipeline

For each measurement channel, maintain:
- raw ADC code;
- converted voltage;
- calibrated engineering value;
- timestamp;
- sample count/filter metadata;
- temperature value and source, if used;
- calibration/model identifier;
- validity flags;
- error or rejection reason.

Validity checks should include:
- ADC rail/saturation detection;
- configured engineering range;
- stale measurement timeout;
- calibration presence and CRC;
- temperature sensor validity when compensation is enabled;
- rate-of-change plausibility;
- stability criterion over a defined window.

A measurement may be displayed as diagnostic data while being marked invalid for control. Control eligibility and display eligibility are separate.

## 6. Scheduling and timing

Use a non-blocking monotonic scheduler (e.g. elapsed-time comparisons based on millis()). Avoid delay()-based control loops in the integrated controller.

Requirements:
- sensor sampling continues while a pump is active, except during explicitly defined measurement blanking windows;
- pump timeout supervision runs independently of telemetry;
- serial parsing must not block actuator shutdown;
- time comparisons must be rollover-safe;
- all periodic tasks have documented periods and maximum execution time.

Do not select final sample periods or blanking windows until sensor response, ADC settling, EC excitation behavior, and pump switching have been measured.

## 7. Pump channel model

Each channel has an independent configuration:

| Field | Meaning |
|---|---|
| pump_id | PUMP_01..PUMP_04 |
| hardware_variant | Exact label/variant; unknown until inspected |
| driver_id | Driver channel and polarity |
| nominal_voltage | Verified pump rating |
| reagent_id | Physical reagent assignment |
| flow_ml_min | Measured calibration value |
| calibration_id | Calibration record reference |
| min_repeatable_ms | Experimentally determined minimum pulse |
| max_single_dose_ml | Approved hard limit |
| max_runtime_ms | Firmware hard timeout |
| max_cumulative_ml | Approved cumulative limit |
| enabled | Explicit commissioning enable |

Unknown numeric fields must not default to catalogue values. Missing calibration or safety limits means the channel is not eligible for automatic dosing.

### 7.1 Pump states

- UNKNOWN
- PRIME_REQUIRED
- PRIMING
- READY
- DOSING
- SETTLING
- FAULT

READY is not inferred after reboot. Without a flow/line-fill sensor, PRIME completion is an operator-confirmed state based on a documented procedure; it is not automatically proven by elapsed time.

### 7.2 Pump transitions

Allowed conceptual sequence:

UNKNOWN → PRIME_REQUIRED → PRIMING → READY → DOSING → SETTLING → READY

Any timeout, invalid configuration, unexpected reset, power loss, or interlock failure leads to FAULT. A faulted channel requires an explicit recovery procedure.

PRIME must discharge to a safe, labeled container or return path. Never prime an unknown reagent into the nutrient reservoir.

### 7.3 Dose calculation

Given measured pump flow Q in mL/min and requested volume V in mL:

\[
t_{ms}=\frac{V_{ml}\cdot 60000}{Q_{ml/min}}
\]

This is an estimate based on calibrated average flow. It does not guarantee a short-pulse volume. Startup delay, tubing elasticity, roller position, backpressure, liquid viscosity, and pump wear can dominate small doses.

Before issuing a dose:
- validate Q > 0 and calibration age/status;
- check requested volume against single-dose and cumulative limits;
- check calculated runtime against minimum repeatable pulse and maximum runtime;
- verify channel READY and reagent assignment;
- verify no conflicting channel is active;
- verify measurement state and process limits.

The pump manager must independently stop the output when the maximum runtime is reached, even if the request task or serial connection stalls.

## 8. Dosing interlocks

Automatic dosing is inhibited if any of the following is true:
- pH or EC measurement is invalid or stale for the active control mode;
- required temperature is invalid when compensation is enabled;
- calibration record is missing, invalid, or outside its allowed age;
- pump channel is not READY;
- reagent assignment is unknown;
- pump maximum dose/runtime is not configured;
- reservoir level or circulation interlock is required but unavailable;
- a previous dose is still in MIXING/SETTLING;
- fault latch is active;
- host command is malformed, out of range, or stale.

The firmware must reject an unsafe request rather than clamp it silently. Rejection reason must be observable in telemetry.

## 9. Process controller

The first implementation should separate measurement and dosing from chemistry policy.

Suggested cycle:
1. VALIDATE_CONFIGURATION
2. VALIDATE_SENSOR_STATE
3. CHECK_PROCESS_LIMITS
4. CHECK_PUMP_READY
5. CALCULATE_BOUNDED_DOSE
6. AUTHORIZE_DOSE
7. DOSE
8. STOP_AND_RECORD
9. MIX
10. SETTLE
11. REVALIDATE
12. COMPLETE or FAULT

No universal pH-to-volume or EC-to-volume coefficient is provided. pH dosing requires reagent concentration, reservoir volume, and experimental titration data. EC correction requires a validated relationship between the specific concentrate and the actual solution. EC is not a direct measurement of individual nutrient ions.

## 10. Configuration and calibration storage

Persistent records should include:
- magic value and schema version;
- record length;
- calibration/model identifiers;
- coefficients and units;
- timestamp or monotonic age metadata where available;
- CRC/checksum for accidental corruption detection.

Use two-slot or otherwise recoverable storage if practical: write a new valid record, verify it, then mark it active. A partially written calibration must not replace the last known-good record.

A checksum detects accidental corruption; it is not cryptographic authentication.

## 11. Fault handling

Fault response:
1. DETECT the fault.
2. DE-ENERGIZE all affected pump outputs.
3. LATCH the fault where continued operation could be unsafe.
4. Preserve diagnostic state and fault code.
5. Continue safe telemetry if possible.
6. Require explicit recovery after the cause is removed.
7. Revalidate sensors and pump readiness before returning to READY.

Power-on, watchdog reset, brownout, and firmware crash must leave pump outputs in the verified OFF electrical state.

## 12. Telemetry contract

Recommended versioned record fields:

schema_version, timestamp_ms, controller_state, ph_raw_adc, ph_voltage_v, ph_value, ph_valid, ec_raw_adc, ec_voltage_v, ec_uScm, tds_ppm, liquid_temp_c, temp_valid, pump_01_state, pump_02_state, pump_03_state, pump_04_state, fault_code, ph_cal_id, ec_cal_id

Use explicit units in field names or schema documentation. Represent invalid values with a validity flag and a documented null/sentinel convention; do not encode invalid as zero.

Command protocol must include:
- protocol version;
- command ID;
- command type;
- bounded payload;
- request timestamp/sequence;
- explicit response with accepted/rejected status and reason.

Do not accept arbitrary GPIO or raw motor commands over the host interface in normal operating mode.

## 13. Implementation gates

Firmware implementation must not begin from this document alone. Required inputs:
- actual Arduino source files and current commit;
- exact board/MCU and build configuration;
- verified pin map and driver polarity;
- ADC reference and analog wiring;
- sensor and temperature models;
- pump driver schematic and electrical ratings;
- approved process limits and reagent mapping.

After implementation, provide:
- reproducible build instructions;
- compile output and toolchain versions;
- unit tests for math and state transitions;
- hardware-in-the-loop test records;
- safe boot/reset/fault verification;
- firmware commit and calibration schema version.

**Current status: architecture defined; code integration and target-hardware verification remain open.**
