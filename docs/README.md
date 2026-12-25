# SW_Station Documentation

This directory contains the SW_Station engineering baseline: system architecture, measurement models, calculation provenance, firmware contracts, calibration records, and verification procedures.

## Engineering

- [Greenhouse CPS System Architecture (RU)](engineering/CEA_GREENHOUSE_CPS_SYSTEM_ARCHITECTURE_RU.md) — общая архитектура водоподготовки, раствора, аэропоники, дренажа, климата, освещения, локальных контроллеров, Edge/Server, телеметрии и отказоустойчивости.
- [Integrated Shrimp–Compute–Aeroponics Thermal System (RU)](engineering/INTEGRATED_SHRIMP_COMPUTE_AEROPONICS_THERMAL_SYSTEM_CONCEPT_RU.md) — концепт общей тепловой инфраструктуры для аквакультуры креветки, серверной и аэропоники с изолированными жидкостными контурами, теплообменниками и термоаккумуляцией; не валидирован.
- [Engineering Principles and Working Method (RU)](engineering/ENGINEERING_PRINCIPLES_AND_METHOD_RU.md) — краткие принципы расчётов, измерений, лабораторной дисциплины, управления CPS и доказательной проверки.

- [Project baseline and decision register](engineering/PROJECT_BASELINE_AND_DECISIONS.md) — confirmed inventory, evidence classes, design decisions, open hardware inputs, and release gates.
- [Measurement models and provenance](engineering/MEASUREMENT_MODELS_AND_PROVENANCE.md) — pH, Nernst slope, SEN0244 polynomial, EC temperature compensation, TDS conversion, calibration equations, and source references.
- [Kamoer pump dosing, PRIME, and calibration](engineering/KAMOER_PUMP_DOSING_PRIME_CALIBRATION.md) — pump flow model, line state, dead volume, calibration, and pump safety notes.
- [CEA source-code audit and reusable calculations](engineering/CEA_SOURCE_CODE_AUDIT_2026-12-21.md) — review of uploaded firmware/nutrient-calculator sources, rejected model defects, and the isolated reference math module.

## Firmware

- [Firmware architecture and safety contract](firmware/FIRMWARE_ARCHITECTURE.md) — deterministic control layers, state machine, measurement validity, pump interlocks, telemetry, and implementation gates.

## Calibration

- [Calibration record templates](calibration/CALIBRATION_RECORD_TEMPLATES.md) — pH, EC, per-pump, and delivered-dose records.

## Verification

- [Verification and acceptance plan](validation/VERIFICATION_AND_ACCEPTANCE_PLAN.md) — staged inspection, sensor interaction, pump tests, fault injection, and release criteria.

- [Imported CEA Evidence Reconciliation](engineering/IMPORTED_CEA_EVIDENCE_RECONCILIATION.md) — historical reconciliation of prior CEA firmware/backend evidence, nutrient-widget, pump source data, and external agronomy references. For the post-upload source snapshot and code audit, use the new CEA source-code audit linked above.

## Status convention

Documents may define a design or test plan without proving implementation. A feature is marked VERIFIED only when a test record identifies the exact hardware, firmware commit, procedure, acceptance criterion, and observed result.
