# Kamoer Peristaltic Pump Dosing Notes

**Project:** SW_Station  
**Status:** Engineering note / design proposal — not yet validated on hardware  
**Scope:** Kamoer NKP pump channels, with emphasis on S04/SO4Y 12 V and small-volume pH dosing.

## 1. Existing project context

The repository README identifies four independent Kamoer pump channels:

| Channel | Pump family | Configuration recorded in README |
|---|---|---|
| PUMP_01 | Kamoer NKP | S08 |
| PUMP_02 | Kamoer NKP | S08 |
| PUMP_03 | Kamoer NKP | S04 |
| PUMP_04 | Kamoer NKP | S04 |

Each channel requires its own calibration and configuration. Do not assume that two pumps of the same nominal model have identical flow.

The hardware discussed is marked **Kamoer NKP-SO4Y, 12 V**. The exact suffix, tubing dimensions, rated flow, current and permitted drive method must be checked against the physical pump label and matching manufacturer datasheet before being treated as verified specifications. The S04 designation in the repository is confirmed; the exact SO4Y variant and numerical performance are not yet verified here.

## 2. Control principle: timed ON/OFF first; PWM optional

The initial strategy should be full-voltage 12 V ON/OFF operation through a suitably rated motor driver, with dose duration controlled by a non-blocking timer.

PWM is **not required** for the first implementation. It changes motor speed and can change flow, but it does not directly command a liquid volume. Low-duty PWM may also fail to start the motor consistently or produce repeatable short doses.

If PWM is later evaluated:
- treat each PWM setting as a separate operating point;
- measure its flow and short-pulse behaviour independently;
- do not assume flow is linearly proportional to duty cycle;
- do not reuse calibration from full-voltage operation.

The motor driver must include suitable inductive transient suppression and be rated for motor startup/stall current, not merely nominal running current. Confirm the driver's topology and protection against the actual circuit. Do not connect the pump motor directly to an Arduino GPIO.

## 3. Timed volumetric dosing model

For a calibrated, primed pump operating at a fixed drive condition:

\[
t_{ms} = \frac{V_{dose,ml} \times 60000}{Q_{ml/min}}
\]

Where:
- \(V_{dose,ml}\) is the requested delivered volume;
- \(Q_{ml/min}\) is the experimentally calibrated flow under the same voltage, driver, tubing, fluid and hydraulic conditions;
- \(t_{ms}\) is the nominal motor-on duration.

The inverse relation is:

\[
V_{delivered,ml} = Q_{ml/min} \times \frac{t_{ms}}{60000}
\]

Illustrative calculation only: if a particular pump is measured at 10 ml/min, then 0.05 ml corresponds mathematically to 300 ms, 0.1 ml to 600 ms and 1 ml to 6000 ms. **10 ml/min is not asserted here as the verified SO4Y flow rate.** Replace it with measured per-channel calibration data.

The simple model is an approximation. At short pulse durations, motor startup delay, rotor/roller position, tubing elasticity, pulsatile displacement, backpressure, suction head, fluid viscosity and supply voltage can dominate the error. A one-minute flow test alone is insufficient to establish the minimum reliable dose.

## 4. Hydraulic state: PRIME before DOSE

Timed dosing assumes that the liquid path is already filled. A dry or air-filled tube invalidates the simple time-to-volume calculation at the outlet: initial pump displacement is used to move the liquid front and expel air rather than deliver reagent to the target tank.

Use explicit per-channel states:

| State | Meaning |
|---|---|
| UNKNOWN | Tube fill state is not confirmed, including after an uncertain restart |
| PRIME_REQUIRED | A priming operation is required |
| PRIMING | Pump runs forward to fill the liquid path |
| READY | Liquid path is confirmed primed and dosing is permitted |
| DOSING | A bounded dose operation is in progress |
| SETTLING | Pump is off; mixing and measurement stabilization are pending |
| FAULT | Pump disabled pending fault handling/operator intervention |

Recommended sequence:

1. Route the outlet to a safe waste/priming vessel during initial priming.
2. Run the pump **forward**, using a bounded prime operation.
3. Confirm a continuous, bubble-free outlet flow; do not infer successful priming from elapsed time alone unless the limitation is explicitly accepted and documented.
4. Mark the channel READY only after the chosen confirmation procedure.
5. Dose the requested volume using the calibrated operating point.
6. Stop the pump, allow mixing and sensor settling, then acquire a new pH measurement.

A timed prime estimate can be based on measured tubing and fitting dead volume, with an experimentally established additional margin. It is not proof of liquid presence. If there is no liquid/flow sensor, prime confirmation is a procedural or operator-confirmed condition, not an automatically observed fact.

On controller restart, loss of power, tube replacement, reservoir depletion, detected leak or any event that may admit air, do not blindly restore READY. Return the channel to UNKNOWN or PRIME_REQUIRED.

## 5. Tubing dead volume

For a straight cylindrical tube:

\[
V_{dead,ml} = \pi \times \left(\frac{d_{ID,mm}}{2}\right)^2 \times L_{mm} / 1000
\]

For an **assumed** 1.0 mm internal diameter, the straight-tube volume is approximately 0.785 ml per metre:

| Straight tube length | Approximate internal volume |
|---:|---:|
| 20 cm | 0.157 ml |
| 30 cm | 0.236 ml |
| 50 cm | 0.393 ml |
| 100 cm | 0.785 ml |

These figures are conditional examples, not confirmation that the installed SO4Y tubing has a 1 mm internal diameter. Measure the actual tubing ID and length. Include connectors, pump-head passages and other wetted cavities where relevant. The liquid front displacement and actual delivered dose should ultimately be verified experimentally.

Keep the tube primed between doses where the installation allows it. Reservoir height, outlet height, siphoning, check valves, leaks and tube elasticity can affect passive movement and repeatability.

## 6. RETRACT / reverse operation

Do **not** include automatic reverse operation in the first version.

Reverse rotation is not a substitute for forward priming. It may relieve pressure or reduce a hanging drop in some installations, but it can also draw air into the outlet, create a void, pull liquid away from the outlet, or alter the next dose. Its effect depends on tube routing, compliance, reservoir elevation and pump construction.

A simple single-direction MOSFET switch cannot reverse a brushed DC motor. Reverse operation requires a suitable H-bridge or equivalent bidirectional driver, with appropriate current and transient protection.

Only investigate a small reverse pulse after testing the actual fluid path and demonstrating a repeatable benefit. If adopted, calibrate and validate it as part of the complete dose cycle; do not silently subtract its runtime from the forward dose calculation.

## 7. Per-channel calibration and verification

Calibrate each physical pump separately, even when model and tubing appear identical.

### A. Continuous-flow calibration

1. Use water for initial hydraulic tests, with the final tube routing, elevation and driver.
2. Prime the complete line and remove visible air.
3. Fix the supply voltage and drive mode.
4. Run for a measured interval long enough to reduce timing/measurement error.
5. Measure collected mass on a suitable scale.
6. For water near room temperature, use approximately 1 g = 1 ml as a practical approximation; record this assumption.
7. Repeat at least three times and calculate mean flow and spread.
8. Repeat after any change to tubing, supply, PWM, fluid path or pump head.

\[
Q_{ml/min} = \frac{V_{collected,ml} \times 60000}{t_{run,ms}}
\]

### B. Short-pulse calibration

After continuous flow is characterized, test short pulses on the primed line. Suggested initial test points are 300 ms, 500 ms and 1000 ms, with repeated trials at each point. These are test durations, not guaranteed dose sizes.

For very small volumes, collect and weigh a sufficiently large number of identical pulses together, then divide the total measured volume by the number of pulses. Use a scale and collection method whose resolution is adequate for the aggregate mass. Repeat the series to estimate repeatability. Do not claim a 0.05 ml minimum dose until the test demonstrates it.

Record:
- pulse duration and number of pulses;
- measured aggregate mass/volume;
- calculated mean volume per pulse;
- standard deviation or range;
- supply voltage and drive mode;
- tube ID, length, routing and fluid;
- prime state and any visible bubbles;
- date and pump/channel identifier.

### C. Calibration record

Store per-channel calibration metadata, not just a single global flow constant. Include calibration version/date, operating voltage, driver mode/PWM duty if used, tube configuration, measured flow, short-pulse results and verification status.

## 8. Firmware responsibilities and safety

A proposed PumpDoseController should own pump state and bounded execution. The pH controller should request a target volume or dose intent; it should not directly manipulate motor pins.

Suggested per-channel configuration (adapt names/types to the existing codebase):

    struct PumpConfig {
        float flow_ml_min;          // calibrated at the configured drive condition
        float min_valid_dose_ml;    // established by short-pulse tests
        float max_dose_ml;          // process safety limit
        uint32_t max_runtime_ms;    // independent execution limit
        uint32_t prime_timeout_ms;  // bounded prime attempt
    };

Implementation requirements:
- use non-blocking millis() state transitions; avoid long delay() calls in the main control loop;
- reject non-finite, zero, negative and out-of-range dose requests;
- enforce per-dose and cumulative-per-cycle reagent limits;
- enforce a maximum motor runtime independent of the requested dose;
- stop the motor on timeout, invalid state, controller fault or emergency stop;
- prevent simultaneous pump operation unless the power budget and process design explicitly permit it;
- expose state, requested dose, calculated runtime, actual runtime, calibration ID and fault reason to telemetry/logging;
- do not mark a dose as physically verified merely because the timer elapsed;
- require mixing/settling before using pH feedback to decide on another correction;
- keep deterministic safety limits in firmware. An AI/LLM component must not directly actuate pumps.

## 9. pH correction cycle

Recommended high-level sequence:

VALIDATE_SENSORS -> CHECK_PROCESS_LIMITS -> CHECK_PUMP_READY -> CALCULATE_DOSE -> DOSE -> STOP -> MIX/SETTLE -> REVALIDATE_PH -> DECIDE

The pH controller must retain independent hard limits and cumulative dosing limits. A new measurement should be accepted only after the configured mixing and sensor stabilization interval. Avoid repeated dosing based on a transient or electrically disturbed reading.

## 10. Open verification items

The following are not yet established and must remain marked unverified until inspected or measured:

- exact pump marking and whether the physical unit is NKP-SO4Y / NKP-S04Y;
- manufacturer-rated flow for this exact suffix and operating condition;
- installed tube internal/external diameter and total length;
- motor running and startup/stall current;
- exact driver circuit and transient suppression;
- measured flow for each of PUMP_01 through PUMP_04;
- minimum repeatable short-pulse volume;
- whether the outlet drips, siphons or drains after stop;
- whether reverse operation offers a measurable benefit;
- actual prime detection/confirmation method.

## 11. Initial design decision

For the first implementation:

- use fixed 12 V operation and forward ON/OFF control;
- use a suitable protected motor driver, not a GPIO;
- calibrate each pump independently;
- add explicit UNKNOWN / PRIME_REQUIRED / PRIMING / READY states;
- require a primed liquid path before timed dosing;
- use a non-blocking, bounded dose timer;
- omit PWM and automatic reverse until tests justify them;
- validate short-pulse repeatability before specifying a minimum dose such as 0.05 ml.

This is a design baseline for implementation and HIL testing, not a claim that the pump has already achieved a particular dosing accuracy.
