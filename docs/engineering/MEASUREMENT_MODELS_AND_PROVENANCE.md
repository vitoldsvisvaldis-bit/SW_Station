# Measurement Models and Source Provenance

**Document status:** Engineering reference  
**Version:** 1.0  
**Applies to:** Analog pH channel, DFRobot SEN0244 EC/TDS channel

## 1. Purpose

Define the measurement chain, units, calibration equations, temperature handling, and source-specific limitations. This document distinguishes the sensor's physical measurement from derived values.

## 2. Analog-to-digital conversion

For an N-bit ADC with reference voltage U_REF:

\[
N_{ADC} \in [0,2^N-1]
\]

\[
U_{IN} = \frac{N_{ADC}}{2^N} U_{REF}
\]

For a 10-bit ADC this is N_ADC × U_REF / 1024, matching the conversion convention used by the DFRobot GravityTDS library. The maximum code is 1023, so the converted value for that code is one quantization step below U_REF. Some applications instead map the maximum code exactly to U_REF by dividing by (2^N − 1). Either convention can be used only if it matches the target ADC model and is kept identical during calibration and runtime.

Record:
- ADC resolution and reference source;
- measured U_REF under operating load;
- analog ground reference;
- input range and clipping limits;
- raw samples, filter method, and sample timestamp.

A reading close to ADC rails is not a valid pH/EC value merely because the conversion returns a number.

## 3. pH measurement model

### 3.1 Calibration model

For a two-point calibration using measured voltages U1 and U2 in buffers pH1 and pH2:

\[
m = \frac{pH_2-pH_1}{U_2-U_1}
\]

\[
b = pH_1-mU_1
\]

\[
pH_{raw}=mU_{measured}+b
\]

Here m has units pH/V and b is dimensionless. The sign of m depends on the pH interface circuit and electrode polarity. Never assume a positive or negative slope without observing the actual hardware.

For a three-point calibration, fit the chosen model and retain residuals. Do not hide poor electrode slope or nonlinear behavior by forcing a line through all points.

### 3.2 Nernst slope and temperature

The ideal magnitude of the Nernst slope is:

\[
S(T)=\frac{2.303RT}{F}
\]

At 25 °C this is approximately 59.16 mV per pH unit for an ideal monovalent response. The actual electrode and analog front-end introduce offset, aging, asymmetry, and other deviations; calibration remains necessary.

A possible correction for electrode slope is:

\[
pH_T = 7 + (pH_{25,model}-7)\frac{298.15}{T_K}
\]

This expression is valid only when:
- the measured potential is referenced to the electrode's pH 7 isopotential point;
- pH_25,model was calculated using a 25 °C Nernst slope;
- the circuit offset and polarity have been calibrated;
- T_K is the actual temperature of the electrode/sample in kelvin.

It corrects the electrode's temperature-dependent response model. It does **not** convert the actual chemical pH of a solution at one temperature into the pH that the same solution would have at 25 °C. Solution equilibria can themselves change with temperature.

Do not enable this correction until the actual pH interface, electrode, temperature source, and calibration procedure are identified.

### 3.3 pH calibration procedure

1. Inspect and identify the electrode and analog interface.
2. Prepare fresh, uncontaminated buffer solutions with stated temperature.
3. Measure the temperature of the buffers.
4. Rinse the electrode with suitable clean water and blot gently; do not wipe the sensing glass.
5. Allow the reading to stabilize in buffer 1 and record raw ADC, voltage, and pH.
6. Repeat for buffer 2.
7. Calculate slope and offset; record slope in mV/pH as well as pH/V where applicable.
8. Verify using an independent check buffer not used to fit the calibration, where practical.
9. Record stabilization time, temperature, buffer lot/expiry, electrode identity, and residual error.
10. Reject calibration if the response is unstable, reversed unexpectedly, clipped, or outside the electrode/interface manufacturer's acceptance limits.

Store raw calibration points as well as derived coefficients. Coefficients without source readings are not auditable.

## 4. SEN0244 EC/TDS measurement model

### 4.1 What the module measures

SEN0244 is an analog conductivity/TDS interface. Its probe does not contain a temperature sensor. The module output is an analog voltage; the firmware estimates EC from that voltage using a polynomial and calibration coefficient. TDS is then derived from temperature-compensated EC using a selected conversion factor.

Manufacturer-published SEN0244 characteristics:
- supply: 3.3–5.5 V;
- analog output: 0–2.3 V;
- nominal TDS range: 0–1000 ppm;
- stated accuracy: ±10% full scale at 25 °C;
- no integrated temperature sensor.

The stated accuracy is a manufacturer specification, not a measured accuracy guarantee for this installation.

### 4.2 Polynomial

The DFRobot GravityTDS library uses:

\[
P(U)=133.42U^3-255.86U^2+857.39U
\]

where U is the measured analog voltage in volts.

The library then applies its calibration coefficient K:

\[
EC_{raw}=K\cdot P(U)
\]

Use the library's declared units and calibration convention consistently. In the DFRobot implementation, EC values are treated as µS/cm.

### 4.3 Temperature compensation — library implementation

The DFRobot GravityTDS.cpp implementation uses:

\[
EC_{25}=\frac{EC_{raw}}{1+0.02(T-25)}
\]

where T is the measured liquid temperature in °C.

TDS is then:

\[
TDS=EC_{25}\cdot 0.5
\]

The factor 0.5 is the DFRobot library's chosen conversion convention. It is not a universal conversion factor for all nutrient solutions or ionic compositions.

If temperature is not measured, the firmware must explicitly report the assumed temperature and mark the value as uncompensated or assumed-temperature. It must not silently label the result as temperature compensated.

### 4.4 Calibration coefficient K

For a conductivity standard with reference conductivity EC_REF at temperature T_CAL:

\[
K=\frac{EC_{REF}\left[1+0.02(T_{CAL}-25)\right]}{P(U_{CAL})}
\]

The standard solution's reference value must correspond to its actual temperature or be corrected using the standard manufacturer's table. Record the standard's stated value, temperature, lot, and expiry.

DFRobot recommends the 1413 µS/cm standard at 25 °C, commonly represented as approximately 707 ppm when using factor 0.5. The 707 ppm value is a derived display value; 1413 µS/cm is the conductivity reference.

### 4.5 Important implementation discrepancy

Two DFRobot code paths are visible in published materials:

- The GravityTDS.cpp library computes the polynomial from the measured voltage, multiplies by K, then compensates EC.
- Some SEN0244 example sketches divide the voltage by the temperature coefficient before applying the polynomial.

Because P(U) is nonlinear, these sequences are not mathematically equivalent:

\[
\frac{P(U)}{c} \ne P\left(\frac{U}{c}\right)
\]

Do not combine fragments from the two implementations. For this repository, the documented baseline is the GravityTDS.cpp sequence: polynomial → K → EC temperature compensation → TDS factor. If the project instead chooses the example-sketch sequence, it must be treated as a separate model, tested against reference standards, and identified in firmware metadata.

### 4.6 Calibration sequence

1. Confirm SEN0244 identity and supply voltage.
2. Confirm ADC reference and input range.
3. Install the probe in a clean, suitable container.
4. Prepare a conductivity standard (DFRobot recommends 1413 µS/cm at 25 °C).
5. Measure standard temperature.
6. Rinse the probe using the manufacturer's procedure and avoid contamination.
7. Immerse the probe with clearance from container walls and bottom.
8. Gently move the probe to remove trapped bubbles; wait for stable readings.
9. Record raw ADC, voltage, temperature, and repeated readings.
10. Calculate K using the selected model.
11. Verify using a second known standard or an independent conductivity meter.
12. Save raw readings, K, model identifier, standard metadata, and verification error.

Do not calibrate using an unknown TDS pen as the primary reference if a traceable conductivity standard is available.

## 5. EC versus TDS

EC is the directly modeled conductivity quantity. TDS is an inferred mass-concentration representation whose conversion factor depends on ionic composition and scale convention.

For this project:
- control and trend on EC where possible;
- show TDS only as a derived value;
- store the conversion factor and model identifier with each TDS value;
- do not infer individual nutrient ion concentrations from EC alone.

A change in EC does not identify which ion changed or whether the nutrient recipe is balanced.

## 6. Filtering and measurement validity

Filtering reduces random noise but cannot repair a wrong calibration, electrical interference, probe fouling, or an out-of-range signal.

Recommended processing sequence:
1. acquire raw samples with timestamps;
2. reject impossible ADC values and detect rail saturation;
3. apply a documented robust filter (e.g. median window) to reject isolated spikes;
4. calculate voltage using the measured ADC reference;
5. apply calibration and temperature model;
6. check range, freshness, rate-of-change, and stability;
7. publish value plus validity flags and age.

Do not use a moving average across pump switching, EC excitation transitions, or other known disturbance windows unless the test demonstrates that those samples remain valid.

## 7. Cross-channel interaction

The following are hypotheses to test, not established faults:
- EC excitation may disturb the pH measurement path;
- shared return currents may introduce offsets;
- pump motor switching may couple into analog signals;
- supply transients may alter ADC reference or analog-front-end behavior;
- probe placement and solution geometry may change measured values.

Run the test matrix in docs/validation/VERIFICATION_AND_ACCEPTANCE_PLAN.md. Compare pH with EC disabled, enabled, and time-multiplexed; repeat with pumps idle and operating. Use an independent reference meter where possible.

Do not add galvanic isolation solely because two probes share a solution. First identify the actual electrical path and measure the disturbance.

## 8. Source provenance

Primary references:
1. DFRobot SEN0244 product/wiki specification and FAQ: https://wiki.dfrobot.com/sen0244
2. DFRobot SEN0244 example and calibration procedure: https://wiki.dfrobot.com/sen0244/docs/20304
3. DFRobot GravityTDS library header: https://github.com/DFRobot/GravityTDS/blob/master/GravityTDS.h
4. DFRobot GravityTDS library implementation: https://github.com/DFRobot/GravityTDS/blob/master/GravityTDS.cpp
5. DFRobot example sketch: https://github.com/DFRobot/GravityTDS/blob/master/GravityTDSExample/GravityTDSExample.ino
6. HORIBA technical note on automatic temperature compensation in pH measurement: https://www.horiba.com/usa/water-quality/support/technical-tips/bench-meters/automatic-temperature-compensation-in-ph-measurement/
7. Analog Devices CN0428, pH measurement circuit and temperature effects: https://www.analog.com/en/resources/reference-designs/circuits-from-the-lab/CN0428.html

## 9. Model configuration record

Every firmware build using these equations must identify:
- PH_MODEL_ID and PH_CALIBRATION_ID;
- PH_TEMP_COMPENSATION_MODE;
- EC_MODEL_ID (e.g. DFRobot_GravityTDS_CPP);
- EC_K and EC_CALIBRATION_ID;
- EC_TEMP_COEFFICIENT and assumed/measured temperature source;
- TDS_FACTOR;
- ADC_BITS, ADC_REFERENCE_MV, and ADC_CONVERSION_CONVENTION;
- firmware commit and calibration timestamp.

A model change invalidates prior calibration unless equivalence is demonstrated.
