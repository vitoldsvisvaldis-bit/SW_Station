# SW_Station Verification and Acceptance Plan

**Document status:** Test plan / not yet executed  
**Version:** 1.0  
**Purpose:** Define observable evidence required before enabling automatic liquid dosing.

## 1. Test policy

Every test must have:
- unique test ID;
- stated configuration and firmware commit;
- preconditions;
- procedure;
- raw observations;
- expected result;
- predeclared acceptance criterion;
- PASS / FAIL / INCONCLUSIVE outcome;
- retained evidence.

Do not mark a test PASS when its acceptance threshold was chosen after seeing the result. Where the required threshold is not yet known, mark the test CHARACTERIZATION ONLY.

## 2. Test stages

| Stage | Scope | Exit condition |
|---|---|---|
| T0 | Inventory and electrical inspection | Hardware identities, wiring, ratings, and source baseline recorded |
| T1 | Controller and I/O safety | Outputs OFF at boot/reset/fault; pin map verified |
| T2 | Sensor channel isolation | Each sensor stable and calibrated independently |
| T3 | Cross-channel interaction | pH/EC and motor interference characterized |
| T4 | Pump channel characterization | Four individual calibration records complete |
| T5 | PRIME/DOSE state machine | Correct state transitions and timeout behavior |
| T6 | Integrated measurement/dosing | Bounded test doses, mixing, remeasurement |
| T7 | Fault injection and recovery | Faults cause safe stop and controlled recovery |

Automatic dosing remains disabled until all required stages pass.

## 3. T0 — Inventory and electrical inspection

| Test ID | Procedure | Required evidence |
|---|---|---|
| INV-001 | Photograph controller, pH board, SEN0244, each pump label, drivers, power supplies | Labeled photos |
| INV-002 | Trace each pump wire to its driver and controller output | Wiring diagram and continuity record |
| INV-003 | Identify driver output polarity and electrical OFF state | Driver datasheet and measured logic state |
| INV-004 | Measure pump rated and startup current at rated voltage | Current trace or meter record |
| INV-005 | Identify analog supply and ADC reference | Schematic and measured voltage |
| INV-006 | Identify liquid temperature sensor and placement | Part number and location |
| INV-007 | Trace all tubing and label reagent mapping | Hydraulic diagram and channel labels |
| INV-008 | Verify tubing compatibility with each fluid | Manufacturer compatibility evidence |

No actuator wiring is changed during inventory. Do not energize an unidentified driver/pump combination.

## 4. T1 — Controller and I/O safety

| Test ID | Test | Expected result |
|---|---|---|
| IO-001 | Power-on with all channels connected | All pump outputs remain electrically OFF until explicit authorization |
| IO-002 | Reset during idle | All pump outputs return to OFF |
| IO-003 | Reset during a controlled bench pump run | Pump stops; state returns to safe boot; no automatic resume |
| IO-004 | Watchdog reset | Pump outputs OFF and fault/reset cause recorded |
| IO-005 | Invalid configuration CRC/version | Automatic dosing inhibited |
| IO-006 | Serial disconnect during dosing | Independent timeout stops pump |
| IO-007 | Malformed/out-of-range command | Command rejected; no output transition |
| IO-008 | Maximum runtime reached | Pump output forced OFF independent of host task |

Acceptance requires verified driver polarity and measured output state, not only a software variable showing OFF.

## 5. T2 — Independent measurement validation

### pH
- Identify exact electrode and interface.
- Capture raw ADC and voltage in each calibration buffer.
- Calculate slope and offset.
- Verify using a check buffer.
- Record temperature, stabilization time, noise, and drift.
- Repeat after a power cycle.

### EC/SEN0244
- Verify supply and output range.
- Record ADC and voltage in a conductivity standard.
- Calculate K using the selected DFRobot GravityTDS.cpp model.
- Record liquid temperature and EC25.
- Verify with a second known standard or independent meter.
- Confirm TDS is derived from EC using the declared factor.

Do not use the sensor's nominal ±10% full-scale specification as a substitute for an installation-specific acceptance criterion. The project must define required operating range and allowable error.

## 6. T3 — Measurement interaction matrix

Run tests in the same stable solution and preserve the same probe geometry.

| Test ID | pH interface | EC interface | Pumps | Purpose |
|---|---|---|---|---|
| EMI-001 | ON | OFF | OFF | pH baseline |
| EMI-002 | ON | ON, continuous | OFF | Simultaneous interaction |
| EMI-003 | ON | Time-multiplexed | OFF | Sequential measurement comparison |
| EMI-004 | ON | ON | PUMP_01 switching | Motor interference |
| EMI-005 | ON | ON | PUMP_02 switching | Motor interference |
| EMI-006 | ON | ON | PUMP_03 switching | Motor interference |
| EMI-007 | ON | ON | PUMP_04 switching | Motor interference |
| EMI-008 | ON | ON | All pumps electrically connected but OFF | Wiring/driver baseline |
| EMI-009 | ON | ON | Pump supply switched under controlled conditions | Supply transient coupling |

For each run record pH, EC, temperature, raw ADC, voltage, standard deviation, peak-to-peak variation, time to stabilize, supply voltage, and pump state.

Compare distributions and offsets, not just one displayed value. If a repeatable disturbance exists, isolate its coupling path before selecting a mitigation such as time multiplexing, filtering, supply separation, layout changes, or galvanic isolation.

## 7. T4 — Pump calibration and repeatability

Run the calibration procedure in docs/calibration/CALIBRATION_RECORD_TEMPLATES.md independently for PUMP_01 through PUMP_04.

Required:
- continuous-flow tests;
- repeated short-pulse tests;
- measured minimum repeatable dose;
- startup delay and post-stop drip observation;
- flow under actual fluid and installed hydraulic conditions;
- supply voltage at the motor while running;
- tubing and pump temperature/age.

Do not use the catalogue ml/min values as runtime calibration coefficients.

## 8. T5 — PRIME/DOSE state machine

| Test ID | Fault/condition | Expected behavior |
|---|---|---|
| PUMP-001 | New or empty tubing | PRIME_REQUIRED; DOSE rejected |
| PUMP-002 | PRIME requested without safe destination | PRIME rejected |
| PUMP-003 | PRIME timeout | Pump OFF; FAULT |
| PUMP-004 | PRIME completed and operator confirms line filled | READY |
| PUMP-005 | Dose requested while not READY | Rejected |
| PUMP-006 | Valid bounded dose | Pump runs for calculated interval and stops |
| PUMP-007 | Dose runtime exceeds hard maximum | Independent cutoff; FAULT |
| PUMP-008 | Repeated dose exceeds cumulative limit | Rejected |
| PUMP-009 | Power loss during dose | Outputs OFF on restart; PRIME_REQUIRED or FAULT |
| PUMP-010 | Reagent mapping missing | Dose rejected |
| PUMP-011 | Pump channel already active | Conflicting request rejected |
| PUMP-012 | Request during SETTLING | Dose rejected |

Without a flow sensor, the firmware cannot prove that the commanded volume reached the reservoir. It can only estimate delivery from a calibrated runtime and known line state. This limitation must be stated in telemetry and acceptance records.

## 9. T6 — Integrated controlled dosing

Begin with water or a safe test fluid and a separate collection vessel. Do not start with concentrated acid/base or nutrient concentrate.

Sequence:
1. Confirm all sensor calibration records and pump calibration records.
2. Confirm reservoir/test-vessel volume and mixing configuration.
3. PRIME the selected channel to a safe destination.
4. Verify READY state.
5. Execute a small bounded test dose into a measured vessel.
6. Compare actual and estimated volume.
7. Transfer to the test solution only when the hydraulic and chemical procedure is approved.
8. Mix for the characterized interval.
9. Wait for sensor stabilization.
10. Re-measure pH/EC/temperature.
11. Record actual response and compare with the titration/EC response model.

Do not infer dose from pH delta alone. pH response depends on buffer capacity, reagent concentration, and solution chemistry.

## 10. T7 — Fault injection and recovery

At minimum test:
- pH ADC short/open or rail condition;
- EC ADC rail condition;
- temperature sensor disconnect/out-of-range;
- invalid calibration record;
- corrupted configuration record;
- pump driver disconnect;
- pump supply brownout;
- host disconnect;
- serial command flood or malformed frame;
- watchdog reset;
- reset/power loss during PRIME and DOSE;
- stale sensor sample;
- impossible rate of change.

Expected response: outputs OFF, fault reason observable, no automatic restart of a pump, and explicit revalidation before returning to READY.

## 11. Acceptance criteria register

The following must be agreed before commissioning. Values are intentionally blank until requirements and characterization results are available.

| Parameter | Required limit | Source/owner |
|---|---|---|
| pH operating range | TBD | Process specification |
| pH calibration error | TBD | Electrode specification + project requirement |
| pH drift/stability | TBD | Characterization |
| EC operating range | TBD | SEN0244 range + process requirement |
| EC verification error | TBD | Sensor specification + project requirement |
| Liquid temperature error | TBD | Temperature sensor specification |
| Pump repeatability CV | TBD | Dose requirement |
| Minimum repeatable dose | TBD per pump | Short-pulse test |
| Maximum single dose | TBD per reagent/channel | Chemical/process safety |
| Maximum cumulative dose | TBD per reagent/channel | Chemical/process safety |
| Maximum pump runtime | TBD per channel | Pump and process risk analysis |
| Mixing/settling interval | TBD | Mixing test |
| Sensor stale timeout | TBD | Sampling/response characterization |
| Recalibration interval | TBD | Drift history |

## 12. Release decision

Automatic dosing may be enabled only when:
- hardware inventory and wiring are verified;
- pH, EC, and temperature measurement are valid and calibrated;
- interaction tests demonstrate acceptable measurement integrity;
- all four pump channels have individual calibration records;
- PRIME and DOSE transitions are tested;
- firmware hard limits and independent stop behavior are verified;
- reagent assignment and chemical compatibility are documented;
- process-specific titration/response data and mixing time are available;
- all acceptance criteria have been set before final test execution.

**Current result: NOT RELEASED. This plan is defined; the tests have not been claimed as executed.**
