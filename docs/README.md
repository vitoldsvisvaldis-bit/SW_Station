# Документация SW_Station

## Основная документация для исполнителя — русский язык

Открывать в первую очередь [русскоязычный инженерный пакет](ru/README.md).

- [00 — краткое техническое задание](ru/00_PROJECT_BRIEF_RU.md)
- [01 — аппаратная часть и BOM](ru/01_HARDWARE_BASELINE_RU.md)
- [02 — требования к прошивке](ru/02_FIRMWARE_SPEC_RU.md)
- [03 — формулы и алгоритмы](ru/03_FORMULAS_RU.md)
- [04 — порядок работы и приёмка](ru/04_EXECUTION_AND_ACCEPTANCE_RU.md)
- [05 — открытые вопросы](ru/05_OPEN_ITEMS_RU.md)
- [06 — аудит ошибок и roadmap улучшений](ru/06_ROADMAP_RU.md)

## Существующие инженерные документы

Англоязычные исходные документы сохранены для технической детализации и истории решений:

- engineering/PROJECT_BASELINE_AND_DECISIONS.md — исходная инвентаризация, evidence classes, решения и release gates.
- engineering/MEASUREMENT_MODELS_AND_PROVENANCE.md — модели pH, Нернста, SEN0244, EC/TDS и происхождение формул.
- engineering/KAMOER_PUMP_DOSING_PRIME_CALIBRATION.md — PRIME, расход, dead volume и индивидуальная калибровка насосов.
- engineering/CEA_SOURCE_CODE_AUDIT_2026-12-21.md — аудит исходников CEA и изолированные reference-расчёты.
- engineering/IMPORTED_CEA_EVIDENCE_RECONCILIATION.md — происхождение импортированных материалов и ограничения.
- firmware/FIRMWARE_ARCHITECTURE.md — предыдущая версия архитектуры прошивки и safety contract.
- calibration/CALIBRATION_RECORD_TEMPLATES.md — шаблоны протоколов pH, EC и насосов.
- validation/VERIFICATION_AND_ACCEPTANCE_PLAN.md — подробный план проверок.

## Справочные материалы

- [Архив firmware reference](../references/firmware/README.md) — историческая прошивка, не предназначенная для загрузки в SW_Station.
- [Математический справочник CEA v0.1](../CEA_Mathematical_Reference_v0.1) — исходный математический материал.
- [Offline reference-модуль](../tools/cea_reference_math.py) и [его тесты](../tests/test_cea_reference_math.py).

## Статус

Документ, формула, тестовый модуль или успешная компиляция не доказывают работу физического оборудования. VERIFIED присваивается только при наличии записи с точной конфигурацией, версией прошивки, заранее заданным критерием, фактическим результатом и сохранённым доказательством.
