# Calibration and Measurement Record Templates

**Document status:** Operational template  
**Version:** 1.0  
**Purpose:** Preserve raw evidence and make calibration reproducible.

Do not fill unknown fields with estimates. Write N/A only when the field is genuinely not applicable. Use UNVERIFIED when the value is not yet known.

## 1. Common test metadata

| Field | Entry |
|---|---|
| Record ID | |
| Date/time (ISO 8601 with timezone) | |
| Operator | |
| Repository commit | |
| Firmware version/build ID | |
| Controller board / MCU | |
| Wiring revision | |
| Ambient temperature | |
| Liquid temperature | |
| Supply voltage(s) | |
| Instrument IDs / calibration status | |
| Test setup description | |
| Deviations from procedure | |
| Result | PASS / FAIL / INCONCLUSIVE |
| Evidence file(s) | |

## 2. pH calibration record

### 2.1 Hardware and buffers

| Field | Entry |
|---|---|
| pH interface manufacturer/model | |
| Interface board revision | |
| Electrode manufacturer/model/serial | |
| Electrode condition / storage condition | |
| ADC channel and reference | |
| Buffer 1 nominal pH | |
| Buffer 1 lot / expiry | |
| Buffer 1 temperature (°C) | |
| Buffer 2 nominal pH | |
| Buffer 2 lot / expiry | |
| Buffer 2 temperature (°C) | |
| Optional check buffer pH / lot | |

### 2.2 Raw measurements

| Buffer | Nominal pH | Temperature °C | ADC code(s) | Mean ADC | Voltage V | Stabilization time s | Standard deviation |
|---|---:|---:|---|---:|---:|---:|---:|
| 1 | | | | | | | |
| 2 | | | | | | | |
| Check | | | | | | | |

### 2.3 Derived coefficients

| Parameter | Value | Unit |
|---|---:|---|
| Slope m | | pH/V |
| Offset b | | pH |
| Electrode slope magnitude | | mV/pH |
| Slope relative to ideal at calibration temperature | | % |
| Check-buffer error | | pH |
| Calibration model ID | | |
| Temperature compensation mode | | |
| Calibration ID | | |

### 2.4 Acceptance

Record the manufacturer's electrode acceptance range and project requirement before the test. Do not invent a universal slope or error threshold.

- [ ] Raw readings retained.
- [ ] Buffers were not cross-contaminated.
- [ ] Buffer temperature recorded.
- [ ] Calibration coefficients recalculated independently.
- [ ] Check buffer measured after fitting.
- [ ] Stability and error meet the predeclared requirement.
- [ ] Calibration record linked to firmware configuration.

## 3. EC/SEN0244 calibration record

### 3.1 Hardware and standard

| Field | Entry |
|---|---|
| Module | DFRobot Gravity TDS Meter V1.0 SEN0244 |
| Probe ID | |
| ADC channel | |
| ADC resolution | |
| ADC reference measured (V) | |
| Standard conductivity (µS/cm) | |
| Standard reference temperature (°C) | |
| Standard measured temperature (°C) | |
| Standard manufacturer / lot / expiry | |
| EC model implementation | DFRobot GravityTDS.cpp / other (identify) |
| Temperature sensor ID/location | |

### 3.2 Raw measurements and calculation

| Measurement | Raw ADC | Voltage V | Temperature °C | EC raw µS/cm | EC25 µS/cm |
|---|---:|---:|---:|---:|---:|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

Calibration coefficient:

\[
K=\frac{EC_{REF}[1+0.02(T_{CAL}-25)]}{133.42U^3-255.86U^2+857.39U}
\]

| Parameter | Value | Unit |
|---|---:|---|
| U_CAL | | V |
| P(U_CAL) | | µS/cm before K |
| EC_REF | | µS/cm |
| T_CAL | | °C |
| K | | dimensionless |
| TDS factor | 0.5 / other | dimensionless |
| Calibration ID | | |
| Model ID | | |

### 3.3 Verification

| Check standard | Reference µS/cm | Measured EC25 µS/cm | Absolute error µS/cm | Relative error % | Result |
|---|---:|---:|---:|---:|---|
| | | | | | |

- [ ] Probe and container were clean.
- [ ] Probe did not touch container walls/bottom.
- [ ] Temperature was measured.
- [ ] Stable readings and raw ADC were retained.
- [ ] Model implementation and order of operations were recorded.
- [ ] Verification standard is independent of the calibration point where practical.

## 4. Peristaltic pump calibration record

Complete one record per physical pump. Do not reuse one channel's coefficient for another.

### 4.1 Identity and conditions

| Field | Entry |
|---|---|
| Pump channel | PUMP_01 / PUMP_02 / PUMP_03 / PUMP_04 |
| Manufacturer/model | |
| Exact label/suffix | |
| Rated voltage | |
| Driver model/channel | |
| Tubing material and part/variant | |
| Tubing ID / OD | |
| Tubing age / operating hours | |
| Reagent/fluid identity | |
| Fluid temperature | |
| Suction/discharge height | |
| Outlet/backpressure condition | |
| Supply voltage at motor while running | |
| Collection method | Graduated vessel / gravimetric |
| Fluid density and source (if gravimetric) | |

### 4.2 Continuous-flow characterization

| Run | Runtime s | Collected volume ml | Mean flow ml/min | Notes |
|---|---:|---:|---:|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

\[
Q_{ml/min}=60\frac{V_{ml}}{t_s}
\]

Calculate mean, standard deviation, and coefficient of variation:

\[
CV_Q=100\frac{s_Q}{\bar Q}
\]

### 4.3 Short-pulse characterization

| Command runtime ms | Repetitions | Total collected volume ml | Mean volume per pulse ml | Range ml | Notes |
|---:|---:|---:|---:|---:|---|
| | | | | | |
| | | | | | |
| | | | | | |
| | | | | | |

The minimum repeatable dose is determined from this test, not from theoretical timer resolution. Include repeated trials and document any no-start, partial-start, or post-stop dripping behavior.

### 4.4 Calibration result

| Parameter | Value | Unit |
|---|---:|---|
| Q mean | | ml/min |
| Q standard deviation | | ml/min |
| CV_Q | | % |
| Minimum repeatable pulse | | ms |
| Minimum repeatable volume | | ml |
| Maximum tested runtime | | ms |
| Maximum tested volume | | ml |
| Calibration ID | | |
| Calibration expiry/retest trigger | | |

### 4.5 PRIME and line condition

| Field | Entry |
|---|---|
| Initial line state | Empty / partially filled / filled |
| PRIME destination | |
| PRIME runtime | |
| PRIME completion criterion | |
| Bubbles observed after PRIME | |
| Dead-volume estimate | |
| Operator confirmation | |
| Re-PRIME triggers | Tube replacement / air ingress / dry reservoir / maintenance / other |

Do not treat an elapsed PRIME timer as proof of liquid flow unless a flow or line-fill sensor verifies it. Without such feedback, record the result as operator-confirmed.

## 5. Dose verification record

| Test ID | Pump | Requested volume ml | Calculated runtime ms | Actual volume ml | Absolute error ml | Relative error % | Mixing/settling interval | Final measurement |
|---|---|---:|---:|---:|---:|---:|---|---|
| | | | | | | | | |

\[
t_{ms}=\frac{V_{target,ml}\cdot60000}{Q_{ml/min}}
\]

\[
\epsilon_V=100\frac{V_{measured}-V_{target}}{V_{target}}
\]

Do not report relative error for a zero target volume. State the acceptance limits before running the test.

## 6. Calibration lifecycle

Recalibration or re-verification is required after:
- sensor/electrode/probe replacement;
- pump or tubing replacement;
- reagent or tubing-material change;
- wiring, ADC reference, analog supply, or firmware model change;
- abnormal drift or failed verification;
- maintenance or evidence of air ingress/leakage;
- a defined service interval established from observed drift.

A calibration record must be versioned and linked to the exact firmware commit and hardware configuration. Do not overwrite historical records; create a new record and retain the prior one.
