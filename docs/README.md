# SW_Station Documentation

This directory contains engineering specifications, calculation provenance, calibration records, and verification procedures for the SW_Station measurement and dosing subsystem.

## Engineering

- [Project baseline and decision register](engineering/PROJECT_BASELINE_AND_DECISIONS.md) — confirmed inventory, evidence classes, design decisions, open hardware inputs, and release gates.
- [Measurement models and provenance](engineering/MEASUREMENT_MODELS_AND_PROVENANCE.md) — pH, Nernst slope, SEN0244 polynomial, EC temperature compensation, TDS conversion, calibration equations, and source references.
- [Kamoer pump dosing, PRIME, and calibration](engineering/KAMOER_PUMP_DOSING_PRIME_CALIBRATION.md) — pump flow model, line state, dead volume, calibration, and pump safety notes.

## Firmware

- [Firmware architecture and safety contract](firmware/FIRMWARE_ARCHITECTURE.md) — deterministic control layers, state machine, measurement validity, pump interlocks, telemetry, and implementation gates.

## Calibration

- [Calibration record templates](calibration/CALIBRATION_RECORD_TEMPLATES.md) — pH, EC, per-pump, and delivered-dose records.

## Verification

- [Verification and acceptance plan](validation/VERIFICATION_AND_ACCEPTANCE_PLAN.md) — staged inspection, sensor interaction, pump tests, fault injection, and release criteria.

- [Imported CEA Evidence Reconciliation](engineering/IMPORTED_CEA_EVIDENCE_RECONCILIATION.md) — reconciliation of imported CEA firmware/backend evidence, 24-field protocol lineage, nutrient schedule widget, pump source data, and external agronomy references.

## Status convention

Documents may define a design or test plan without proving implementation. A feature is marked VERIFIED only when a test record identifies the exact hardware, firmware commit, procedure, acceptance criterion, and observed result.
