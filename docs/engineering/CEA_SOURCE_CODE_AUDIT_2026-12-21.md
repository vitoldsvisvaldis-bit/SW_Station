# CEA Source-Code Audit and Reusable Calculations

**Status:** Source review and reference implementation; not a production chemistry model  
**Date:** 2026-12-21  
**Target:** SW_Station  
**Source snapshot:** `vitoldsvisvaldis-bit/formulas`, `main`, commit `183b0fa0d2682a255d57d5df6eed115ed4e18834`  
**SW_Station parent snapshot:** `main`, commit `0ceb78b3e576b4fd37e61e394221f14f57aa8892`

## 1. Scope and repository snapshot

The uploaded `CEA` directory was inspected through the committed Git tree and selected source files with direct relevance to SW_Station: embedded measurement firmware, sensor-state pipeline, nutrient mass calculations, ion balance, EC estimation, recipe solving, and their tests.

The remote `formulas` tree at the source snapshot contains 1,623 entries overall. The `CEA` subtree contains 1,587 entries: 1,295 files and 292 directories. Three large TSV files are Git LFS objects (511 MB transferred in total). This audit is a targeted content review of the SW_Station-relevant source paths, not a line-by-line validation of all 1,295 files.

The previous pre-upload repository count in `IMPORTED_CEA_EVIDENCE_RECONCILIATION.md` is a historical snapshot and must not be used as the current `formulas` inventory. The CEA tree is now present in `formulas/main`; it is not copied wholesale into SW_Station.

## 2. Source files reviewed

| Area | Source path in `formulas` | Review result |
|---|---|---|
| Embedded acquisition and actuation | `CEA/CEA-CPS/03-HARDWARE-EMBEDDED/IntegratedController.ino` | Historical firmware reference; pin and timing conflicts found |
| Alternative crop-steering sketch | `CEA/CEA-CPS/05-DOCUMENTATION/CropSteeringController.ino` | Separate illustrative revision; not a compatible replacement |
| Nutrient calculator | `CEA/AGRONOMY/GOLDEN-GREENS-CROP/Biology/ActivilleBIO/nutrient_calculator/core/chemistry_engine.py` | Useful mass-to-element arithmetic; reverse-unit and EC scaling defects |
| EC model | `.../nutrient_calculator/core/ec_model.py` | Conductivity unit scaling defect; ppm approximation not species-aware |
| Ion solver | `.../nutrient_calculator/core/ion_solver.py` | Useful formal charge accounting; precipitation logic is heuristic |
| Recipe solver | `.../nutrient_calculator/services/recipe_engine.py` | Not a valid optimizer; convergence is asserted without convergence testing |
| Recipe validation | `.../nutrient_calculator/services/validation.py` | Generic hard-coded thresholds; not approved process limits |
| Calculator tests | `.../nutrient_calculator/tests/test_chemistry_engine.py`, `test_ec_model.py`, `test_ion_solver.py` | Several tests validate types or encode incorrect units, not numerical correctness |
| Typed sensor pipeline | `CEA/CEA-CPS/01-CPS-CONTROL/sensor_pipeline.py` | Useful telemetry concepts; implementation defects prevent direct reuse |
| Biological controller specification | `CEA/CEA-CPS/01-CPS-CONTROL/BIOCONTROLLER_SPEC.md` | Broader crop-steering model; outside SW_Station's deterministic dosing boundary |

## 3. Useful concepts retained

### 3.1 Explicit nutrient mass balance

For a fertilizer product dose \(D\) in g/L and elemental mass percentage \(w\) expressed as a number from 0 to 100:

\[
C_{element,mg/L}=D_{g/L}\cdot w\cdot 10
\]

For a required concentration increment \(\Delta C\):

\[
D_{g/L}=\frac{\Delta C_{mg/L}}{10w}
\]

For total product mass in a tank of volume \(V\):

\[
m_{product,g}=D_{g/L}\cdot V_L
\]

These are separate quantities. A value in grams for the entire tank must never be treated as g/L. The calculation also requires a correct label basis, product assay/purity, hydrate form, and a defined meaning for the requested concentration increment.

### 3.2 Ionic charge accounting

The CEA ion solver's conversion

\[
meq/L = C_{mol/L}\cdot |z|\cdot 1000
\]

is a useful formal charge-balance primitive when the species list, charges, and molar concentrations are explicit. It is not a nutrient sufficiency metric, a complete mass balance, or a precipitation-equilibrium model.

### 3.3 Typed measurement metadata

The CEA sensor-pipeline design usefully separates sensor identity, raw value, calibrated value, unit, timestamp, calibration identifier, quality status, and sequence metadata. SW_Station already defines similar fields in its firmware architecture. The concept is retained; the CEA implementation is not imported directly. In the inspected file, both `SensorCalibration.to_dict()` and `SensorFrame.to_dict()` call `asdict()`, but the module imports only `dataclass` and `field`; `asdict` is missing, so those serialization methods raise `NameError`.

### 3.4 Stock A/B separation

The calculator's A/B tank separation is retained only as a formulation-design prompt: concentrated calcium stock generally needs to be evaluated separately from concentrated phosphate/sulfate stock. Exact assignment depends on the real fertilizer products, concentration, water chemistry, temperature, pH, and mixing procedure. The CEA heuristic is not an executable chemical-compatibility check.

## 4. Defects that must not be imported

### 4.1 Reverse-solver unit mismatch

In `chemistry_engine.py`, `reverse_transform(target_ppm, element_percent, volume_l)` calculates total product mass in grams for the complete solution volume:

\[
m_g=\frac{\Delta C_{mg/L}\cdot V_L}{10w}
\]

The function's documentation calls the result g/L, and `recipe_engine.py` stores it in a field named `dose_g_per_l`. The forward calculation uses the same field in two different unit contexts: the elemental ppm path treats it as total grams for the tank, while the ion path treats it as g/L.

For 150 mg/L N, 13.7% N product, and a 10 L tank:
- required product concentration = 1.09489 g/L;
- required total product mass = 10.9489 g;
- the source solver returns total product mass in grams while the result field and documentation claim g/L.

The forward path is internally inconsistent:
- the elemental ppm path treats `dose` as total product mass in grams and divides the resulting element mass by `volume_l`;
- the ion path passes the same `dose` to `IonSolver.dissociate_fertilizer()`, which treats grams as a per-litre concentration and does not divide by `volume_l`.

For the 10 L example, the elemental ppm result can be numerically correct if 10.9489 is interpreted as total grams, while the ion molarity is 10 times too high. Conversely, if a caller supplies the field as its documented g/L value, the elemental ppm path is low by the tank-volume factor. Therefore neither the full forward result nor its predicted EC / ionic balance is reliable for volumes above 1 L without a corrected quantity contract. The source test expects 10.95 but labels it g/L, preserving the ambiguity. In addition, `test_ec_model.py` contains a test call to `estimate_ec_from_ec()`, which is not implemented; the runner comments that test out. Other EC assertions check only that a value is numeric, not that it matches a dimensional reference vector.

### 4.2 EC unit scaling

The source declares limiting molar ionic conductivities in S·cm²/mol and ion concentrations in mol/L. Under those declared units, the dilute-solution numerical estimate in mS/cm is:

\[
\kappa_{mS/cm}\approx\sum_i \lambda_i C_i
\]

Both `ChemistryEngine.molarity_to_ec()` and `ECModel.calculate_ec_from_ions()` divide this product by 1,000. That makes the result 1,000 times too small under the declared unit convention.

Reference vector from the source test inputs:
- \(C_{K+}=C_{NO3-}=0.00988\ mol/L\);
- \(\lambda_{K+}=73.5\), \(\lambda_{NO3-}=71.4\ S\cdot cm^2/mol\);
- dilute estimate = 1.431612 mS/cm;
- source implementations return approximately 0.001432 mS/cm.

The ideal dilute estimate is not a substitute for calibrated conductivity measurement: finite concentration, ion interactions, activity, temperature, and solution composition affect actual EC.

### 4.3 Recipe solver does not converge

`RecipeEngine.reverse_solve()` uses a fixed 60/40 nitrate split and a short fixed list of salts. It does not solve a constrained multi-element optimization problem, does not demonstrate target residuals, and sets `converged=True` with `iterations=1` unconditionally. Do not import its recipe outputs or convergence flag.

### 4.4 Precipitation checks are screening heuristics only

The CEA ion solver's CaSO4 product check is a simplified threshold, without activity coefficients, ionic strength, temperature, complexation, or complete solution speciation. Its calcium-phosphate branch compares a threshold against `H2PO4-` while describing a `PO4^3-` precipitation risk; these species are not interchangeable. Do not use these rules to release a stock recipe or authorize dosing.

### 4.5 Generic validation limits are not process limits

The nutrient calculator hard-codes generic element toxicity/deficiency and crop-stage EC ranges. These do not identify crop cultivar, water analysis, product grade, system type, or experimentally approved operating limits. They are not SW_Station safety limits.

## 5. Embedded firmware observations

The uploaded `IntegratedController.ino` is evidence of a historical implementation, not a frozen SW_Station target.

Specific issues:
- `DHT2_PIN` is defined as D9 while `PIN_MODES` also contains D9. This is a direct pin assignment collision in that sketch.
- The pump uses `analogWrite(PUMP_PIN, pump_speed)` on D5. The source does not establish a suitable motor-driver circuit, driver polarity, current rating, or independent cutoff. It is not evidence that a pump may be driven directly from an MCU pin.
- The serial reader uses `readStringUntil('\\n')`; the button handler uses `delay(100)`. These operations conflict with the comment that command handling is non-blocking.
- The host command parser accepts a generic `PINx_ON/OFF` pathway, rather than a narrow, versioned command allowlist for a bounded process request.
- pH temperature handling is an additive `0.03 * (T-25)` correction, not the Nernst-slope scaling model documented in SW_Station.
- EC compensation is multiplied by `1 + 0.02(T-25)`, whereas the selected GravityTDS library model in SW_Station applies division by that coefficient after the polynomial and calibration coefficient. The source sketch also omits the calibrated SEN0244 coefficient.
- `VREF=5.0` is a constant in the sketch; SW_Station requires the actual ADC reference and conversion convention to be identified and recorded.

The separate `CropSteeringController.ino` has a different pin map and simplified pH/EC calculations. Do not merge either sketch into a target firmware baseline without a hardware revision match, source diff, compile, and bench verification.

## 6. Reference implementation added to SW_Station

The following new files contain a small, isolated calculation reference:
- `tools/cea_reference_math.py`
- `tests/test_cea_reference_math.py`

It implements:
- fertilizer dose g/L ↔ elemental concentration increment mg/L;
- total fertilizer mass g for a specified solution volume;
- a dilute-solution ionic conductivity estimate with explicit units;
- formal ionic charge balance in meq/L.

Seven standard-library unit tests cover forward/reverse mass balance, volume scaling, a numerical ionic-conductivity reference vector, charge balance, and invalid input rejection.

This module is an offline reference utility. It is not imported by the firmware, does not make nutrient recipes, and cannot command pumps.

## 7. Disposition for SW_Station

| CEA material | Disposition |
|---|---|
| Mass-to-element arithmetic | Reimplemented with separate dose g/L and total mass g functions |
| Ionic charge balance | Reimplemented as a formal accounting helper |
| EC from ideal ion conductivity | Reimplemented only as a clearly qualified dilute reference estimate |
| CEA recipe optimizer | Rejected pending a real constrained solver and reference data |
| Precipitation heuristic | Rejected as an acceptance or actuation rule |
| Generic toxicity/EC limits | Rejected as SW_Station safety limits |
| Historical Arduino sketches | Source evidence only; not merged into firmware |
| Typed sensor metadata | Kept as a design pattern; SW_Station schema remains authoritative |

## 8. Required validation before process use

1. Confirm fertilizer identity, assay, hydrate form, label basis, and source-water contribution.
2. Distinguish target concentration from required concentration increment.
3. Validate any multi-salt recipe against elemental targets and charge balance.
4. Perform chemistry/speciation and precipitation review using suitable data and actual concentration, temperature, and pH.
5. Verify the SEN0244 model with conductivity standards and the selected temperature source.
6. Keep measured EC authoritative for the EC sensor channel; never infer individual nutrient deficits from EC.
7. Keep all calculations advisory/offline until test vectors, independent review, and project acceptance criteria are recorded.

**Release status:** unchanged. Automatic dosing remains NOT ENABLED / NOT VERIFIED.
