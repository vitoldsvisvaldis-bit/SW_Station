# Firmware SW_Station

В текущем состоянии репозитория **нет готовой прошивки, которую можно безопасно собрать и загрузить на контроллер SW_Station**.

До появления исходного firmware проекта обязательны:

1. [Требования к прошивке](../docs/ru/02_FIRMWARE_SPEC_RU.md).
2. [Аппаратная конфигурация и открытые вопросы](../docs/ru/01_HARDWARE_BASELINE_RU.md) и [список блокирующих решений](../docs/ru/05_OPEN_ITEMS_RU.md).
3. [Формулы и модели](../docs/ru/03_FORMULAS_RU.md).
4. [Порядок работы и испытаний](../docs/ru/04_EXECUTION_AND_ACCEPTANCE_RU.md).

Исходник IntegratedController.ino из formulas сохранён в references/firmware/legacy/ как текстовый архив. Он не является SW_Station firmware и не должен загружаться на плату как есть.

Не создавать src/main.cpp с вымышленным pin map. Сначала подтвердить плату, MCU, драйверы, OFF polarity, питание и разводку.