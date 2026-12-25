# Integrated Shrimp Aquaculture–Compute–Aeroponics Thermal System

**Document type:** Concept / preliminary system architecture  
**Status:** CONCEPT — NOT SIZED / NOT VALIDATED  
**Revision:** 0.1  
**Date:** 2026-12-25  
**Repository:** SW_Station  
**Scope:** Integration of shrimp aquaculture tanks, a compute/server room, aeroponic cultivation, liquid thermal distribution, heat exchangers and thermal energy storage.

> This document records an engineering concept, not a completed installation or validated design. No species, stocking density, water temperature, thermal load, server load, flow rate, equipment capacity, energy yield or economic return is confirmed. These values require site data, species-specific husbandry requirements, equipment datasheets and measured load profiles.

---

## 1. Concept summary

The proposed facility combines three independently operated process domains:

1. **Shrimp aquaculture:** one or more aquatic tanks with dedicated water treatment, biofiltration, aeration/oxygenation, circulation and life-support controls.
2. **Compute/server room:** local compute and network equipment that converts most consumed electrical energy into heat. Liquid cooling is the preferred heat-capture path where technically justified; air-side recovery is an alternative or supplementary path.
3. **Aeroponics / CEA:** an independent plant-production system with its own nutrient reservoir, misting/fogging delivery, root-zone environment, climate control and drainage/recovery policy.

A shared **thermal utility layer** transfers recoverable heat between these domains through isolated heat exchangers and controlled secondary-fluid loops. Thermal storage decouples heat production from demand.

**Key interpretation of “one loop”:** one coordinated thermal-energy system, not one shared process-water circuit. Aquaculture water, aeroponic nutrient solution and server coolant must remain physically separated unless a separately engineered and validated arrangement proves otherwise. The default design uses indirect heat exchange and independent fluid boundaries.

## 2. System objectives

- Recover a useful fraction of compute waste heat instead of rejecting it directly to ambient.
- Supply heat to aquaculture and CEA loads when their temperature requirements and schedules permit.
- Store excess heat and release it later.
- Reduce purchased heating energy without compromising server cooling or biological life support.
- Measure thermal flows and electrical consumption so that savings can be demonstrated rather than assumed.
- Keep process control deterministic, local and safe during server, network or supervisory-software outages.

Electricity generation from residual temperature differences may be evaluated as a separate research branch. It is not the primary energy pathway: direct heat reuse and heat-pump integration are expected to be the first options to assess.

## 3. Functional architecture

```text
                  ELECTRICAL SUPPLY
                         |
             +-----------+-----------+
             |                       |
        COMPUTE LOAD             AUXILIARY LOADS
        CPU/GPU/PSU              pumps / fans / controls
             |
       HEAT CAPTURE
   (liquid cold plates or
     air-side exchanger)
             |
     PRIMARY SERVER LOOP
             |
     ISOLATING HEAT EXCHANGER
             |
       THERMAL BUS / HEADER
             |
     +-------+-------------------------------+
     |               |             |        |
     |               |             |        |
 SHRIMP LOOP    AEROPONIC LOOP  THERMAL   HEAT REJECTION
 + HEAT          + HEAT          STORAGE   / HEAT PUMP
 EXCHANGER       EXCHANGER       BUFFER    / DRY COOLER
     |               |             |
 AQUACULTURE     NUTRIENT /      CHARGE /
 TANKS           ROOT ZONE       DISCHARGE
     |               |
 WATER QUALITY   CEA PROCESS
 LIFE SUPPORT    CONTROLS

 Independent local controllers, interlocks and alarms for each domain.
 Supervisory coordinator optimizes heat routing but cannot override safety.
```

The thermal bus is a conceptual distribution layer. Its final topology may be a primary/secondary header, a cascade of heat exchangers, or multiple isolated circuits. Selection depends on temperature levels, hydraulic distances, fluid compatibility, contamination risk and load profiles.

## 4. Physical boundaries and contamination control

The following fluids are separate by default:

| Domain | Process fluid | Boundary rule |
|---|---|---|
| Server cooling | Equipment-approved coolant / water-glycol if specified | Isolated from biological process water |
| Shrimp aquaculture | Aquaculture tank water | No direct connection to server coolant or nutrient solution |
| Aeroponics | Prepared nutrient solution and irrigation/misting fluid | Independent reservoir and distribution |
| Thermal utility | Water or selected secondary heat-transfer fluid | Transfers energy through heat exchangers only |

Use corrosion-compatible heat exchangers, leak detection where justified, isolation valves and serviceable interfaces. A heat-exchanger failure must not create an uncontrolled cross-connection between process domains.

Aquaculture life support must not depend on the server loop, the thermal coordinator, the heat pump or network connectivity. Aeroponic irrigation/misting and its local safety limits must likewise remain independently operable.

## 5. Heat-flow priority and operating modes

Suggested priority order:

1. **Protect compute equipment:** maintain manufacturer-approved inlet/coolant limits. If heat recovery is unavailable, the server loop must retain a full-capacity independent heat-rejection path.
2. **Protect shrimp life support:** maintain species- and life-stage-specific water conditions. Oxygenation, circulation, filtration and emergency aeration are independent of heat recovery.
3. **Meet CEA process demand:** supply only the temperature and thermal power required by the validated crop/root-zone process.
4. **Charge thermal storage:** store excess heat when temperature stratification and predicted demand make storage useful.
5. **Reject surplus heat:** use a dry cooler, radiator or other designed heat sink when storage is full or no consumer can accept heat.
6. **Optional residual-energy research:** evaluate TEG/thermoelectric or low-temperature power cycles only after the heat-reuse balance is measured.

Operating modes to define during detailed design:

- NORMAL_RECOVERY
- STORAGE_CHARGE
- STORAGE_DISCHARGE
- HEAT_PUMP_ASSIST
- SURPLUS_HEAT_REJECTION
- SERVER_COOLING_DEGRADED
- AQUACULTURE_THERMAL_DEGRADED
- CEA_THERMAL_DEGRADED
- SENSOR_OR_COMMUNICATION_FAULT
- MAINTENANCE_ISOLATION

Each mode requires entry/exit conditions, timeout behavior, alarm policy and a defined fallback. The exact states and thresholds are UNVERIFIED design inputs.

## 6. Thermal storage

Candidate technologies:

- **Stratified water buffer:** first candidate for sensible-heat storage; simple, inspectable and readily instrumented.
- **PCM modules:** possible where a useful phase-change temperature matches a stable process demand; material cycling, encapsulation, compatibility and heat-transfer rate require evaluation.
- **Ground / seasonal storage:** a later-scale option requiring site geology, land, drilling/civil scope and seasonal modelling.

For a water buffer:

[
Q_{mathrm{kWh}} =
rac{m_{mathrm{kg}},c_p,Delta T_{mathrm{K}}}{3600}
]

For water, a preliminary value of (c_p approx 4.186 mathrm{kJ/(kgcdot K)}) may be used for an initial estimate. Final calculations should account for actual fluid properties, usable temperature range, tank losses, stratification, exchanger approach temperature and operating reserve.

Storage state should be represented by measured temperature layers and estimated usable energy, not by a single unqualified tank-temperature reading.

## 7. First-order heat balance

For a compute load:

[
P_{mathrm{IT,heat}} approx P_{mathrm{IT,electric}}
]

This is a first-order facility heat estimate: nearly all electrical energy consumed by IT equipment ultimately becomes heat. Recoverable heat is lower and depends on capture efficiency, coolant temperature, exchanger approach, bypasses and losses.

For each consumer:

[
dot Q = dot m,c_p,(T_{mathrm{supply}}-T_{mathrm{return}})
]

Measure supply/return temperatures and mass or volumetric flow. Do not infer delivered heat from server electrical load alone.

For a heat pump:

[
COP_{mathrm{heating}} =
rac{dot Q_{mathrm{delivered}}}{P_{mathrm{compressor}}}
]

COP is operating-point dependent. It must be measured or sourced for the actual source/sink temperatures and equipment. Do not use a catalogue COP as a guaranteed seasonal value.

A complete energy ledger should separately record:
- IT electrical input;
- recovered thermal energy;
- heat delivered to aquaculture;
- heat delivered to CEA;
- storage charge/discharge;
- heat-pump electricity and delivered heat;
- pump/fan/control electricity;
- rejected heat;
- purchased heating energy displaced.

## 8. Instrumentation and control

### 8.1 Thermal utility measurements

- Temperature at each heat-source and heat-sink supply/return.
- Flow measurement on each branch where heat delivery is to be quantified.
- Differential pressure where needed for pump and exchanger diagnostics.
- Tank temperature at multiple heights for stratification.
- Leak detection at equipment and exchanger boundaries where justified.
- Electrical metering for IT, pumps, fans, heat pump and auxiliary loads.

### 8.2 Aquaculture measurements

At minimum, determine the species and production model before selecting sensors or setpoints. Candidate measurements include water temperature, dissolved oxygen, pH, salinity/conductivity as relevant, water level, circulation/flow, filtration state and nitrogen-cycle indicators appropriate to the system. Alarm and backup-aeration design is a life-support requirement, not an optional optimization feature.

### 8.3 Aeroponics measurements

Candidate measurements include nutrient-solution temperature, pH, EC, reservoir level, delivery pressure/flow, misting-cycle feedback, root-zone temperature/humidity and climate variables. No nutrient or biological setpoint is assumed by this concept.

### 8.4 Control authority

- Local controllers retain authority over pumps, valves, aeration, misting and protective shutdowns.
- Thermal coordinator allocates heat only within explicit branch limits and confirmed availability.
- Server/AI analytics may forecast loads and recommend schedules; they do not directly actuate physical I/O.
- Loss of server or supervisory network must not stop aquaculture life support, aeroponic minimum safe operation or server cooling.
- Failure of heat recovery must cause controlled bypass to independent heat rejection, not uncontrolled server throttling or biological process excursions.

## 9. Safety and failure analysis — initial hazards

| Failure | Potential consequence | Required design response |
|---|---|---|
| Server heat-recovery pump stops | Server coolant temperature rises | Independent cooling path, local alarm and equipment protection |
| Thermal exchanger leaks | Fluid cross-contamination | Isolated circuits, leak detection, pressure strategy and service isolation |
| Aquaculture heating unavailable | Water temperature leaves species limits | Independent life-support monitoring and fallback heating/cooling |
| Aeroponic thermal branch fails | Nutrient/root-zone conditions drift | Local process control and independent irrigation/misting safeguards |
| Storage over-temperature / full | No available thermal sink | Automatic bypass to heat rejection |
| Flow or temperature sensor invalid | Incorrect heat allocation | Quality flags; inhibit dependent optimization; safe fallback |
| Network / coordinator unavailable | Loss of supervisory optimization | Local autonomous operation |
| Power failure | Loss of circulation, aeration and cooling | Separate backup-power analysis and prioritized loads |

A hazard analysis must define safe states per device and process. “Turn everything off” is not an acceptable universal response, particularly for aquaculture aeration and circulation.

## 10. Design inputs still required

| ID | Input | Evidence required | Status |
|---|---|---|---|
| TH-001 | Shrimp species and life stages | Confirmed species / production specification | UNVERIFIED |
| TH-002 | Aquaculture volume and tank count | Measured tank schedule | UNVERIFIED |
| TH-003 | Stocking density and biomass profile | Production design and husbandry basis | UNVERIFIED |
| TH-004 | Water-quality and temperature envelope | Species-specific authoritative sources and operating plan | UNVERIFIED |
| TH-005 | Server IT load profile | Metered kW, utilization and duty cycle | UNVERIFIED |
| TH-006 | Server cooling technology and allowable temperatures | Hardware documentation and cooling design | UNVERIFIED |
| TH-007 | Aeroponic area, crop and production stages | CEA process specification | UNVERIFIED |
| TH-008 | Aeroponic thermal demand | Measured/calculated load profile | UNVERIFIED |
| TH-009 | Site climate and seasonal weather | Site data and design weather basis | UNVERIFIED |
| TH-010 | Thermal storage volume and temperature range | Hourly load simulation and site constraints | UNVERIFIED |
| TH-011 | Heat-pump source/sink conditions | Manufacturer performance maps at design points | UNVERIFIED |
| TH-012 | Backup power and heat rejection | Load priority and failure-mode design | UNVERIFIED |
| TH-013 | Hydraulic routes and exchanger materials | P&ID, pressure/temperature ratings, compatibility review | UNVERIFIED |

## 11. Verification plan

Before hardware integration:

1. Inventory all heat sources and sinks; obtain at least representative hourly electrical and thermal load profiles.
2. Build an hourly thermal model for representative summer, winter and shoulder-season conditions.
3. Calculate branch supply/return temperatures, flow rates, exchanger duty, pump head and storage capacity.
4. Simulate loss of each pump, sensor, controller, network link and heat consumer.
5. Confirm that server cooling and aquaculture life support remain safe when heat recovery is unavailable.
6. Prototype one isolated heat-exchanger branch with metered input/output energy.
7. Compare predicted and measured heat transfer, parasitic electrical consumption and storage losses.
8. Only then expand to multi-branch integration and economic analysis.

Acceptance requires retained raw measurements, instrument identity/calibration, operating conditions, calculation revision and pass/fail criteria. Documentation or simulation alone does not establish physical verification.

## 12. Concept disposition

**FACT:** IT electrical consumption ultimately becomes heat; heat can be transferred through liquid circuits and heat exchangers; water storage can shift thermal energy in time.

**INFERENCE:** A coordinated thermal utility may reduce purchased heating and/or heat-rejection energy if the compute heat temperature and availability align with aquaculture and CEA demand.

**HYPOTHESIS:** Shrimp aquaculture, server compute and aeroponics can share a thermal utility layer with useful energy recovery at the selected site.

**UNVERIFIED:** Net energy savings, seasonal coverage, required storage, heat-pump COP, capital cost, payback, biological performance and any electrical generation.

**Design boundary:** This concept is an addition to the SW_Station CEA engineering knowledge base. It does not change the existing nutrient measurement/dosing baseline, authorize automatic process control, or claim that aquaculture, server cooling and aeroponics are already integrated.

---
