# Матрица прослеживаемости

Идентификаторы соответствуют TECHNICAL_SPEC.md. Условия развёртывания и будущая v2 — проектные ограничения, не выполненные внешние услуги.

| Требование | Реализация / документ | Подтверждение / область |
|---|---|---|
| AR-01 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-02 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-03 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-04 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-05 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-06 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-07 | app/main.py; docs/CHANGELOG.md | Одна v1; будущая v2 не создаётся |
| AR-08 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-09 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-10 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AR-11 | app/api/v1; app/controllers; app/db; migrations | tests/api/test_requirements.py; .coveragerc; alembic check |
| AU-01 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-02 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-03 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-04 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-05 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-06 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-07 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-08 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-09 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| AU-10 | app/core/security.py; app/core/dependencies.py; app/controllers/auth_controller.py; app/schemas/registration.py | tests/api/test_api.py; tests/api/test_requirements.py |
| FR-01 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-02 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-03 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-04 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-05 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-06 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-07 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-08 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-09 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-10 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-11 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-12 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-13 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-14 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-15 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-16 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-17 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-18 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-19 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-20 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| FR-21 | app/controllers; app/core/calculations.py; app/core/report_utils.py; scripts/seed.py | tests/api/test_api.py; tests/test_domain.py; scripts/browser_smoke.py |
| CT-01 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-02 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-03 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-04 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-05 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-06 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-07 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| CT-08 | app/schemas; app/api/errors.py; app/api/middleware.py; docs/openapi.json | tests/api/test_requirements.py; artifacts/contract.log |
| NF-01 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| NF-02 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| NF-03 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| NF-04 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| NF-05 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| NF-06 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| NF-07 | docs/OPERATIONS.md | Целевые RPO/RTO; автоматического расписания резервных копий нет |
| NF-08 | app/db/session.py; app/core; docs/OPERATIONS.md | artifacts/load.json; artifacts/bandit.json; artifacts/security_http.json; tests/api/test_database_failures.py |
| DC-01 | README.md; docs; scripts/build_diagrams.py; scripts/build_documents.py | Сверка документов и сформированных файлов |
| DC-02 | README.md; docs; scripts/build_diagrams.py; scripts/build_documents.py | Сверка документов и сформированных файлов |
| DC-03 | README.md; docs; scripts/build_diagrams.py; scripts/build_documents.py | Сверка документов и сформированных файлов |
| DC-04 | docs/CHANGELOG.md | Журнал v1; будущая v2 после замечаний |
| DC-05 | docs/diagrams/all_classes.svg; database.svg | 63 собственных класса, 18 таблиц; генерация из исходников |
| DC-06 | README.md; docs; scripts/build_diagrams.py; scripts/build_documents.py | Сверка документов и сформированных файлов |
| QA-01 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-02 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-03 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-04 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-05 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-06 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-07 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |
| QA-08 | README.md; .github/workflows/tests.yml | Локальные проверки; запуск GitHub Actions проверяется отдельно |
| QA-09 | tests; scripts/verify.py; scripts/load_check.py; scripts/security_check.py | artifacts/test_summary.json; artifacts/browser_flow.json; artifacts/contract.log |

## Требования индивидуального задания

| Пункт | ТЗ |
|---|---|
| Рецепты, описание, порции, категории | FR-01…FR-06 |
| Состав, единицы и изображения | FR-07, FR-08, FR-14 |
| История цен и стоимость | FR-09, FR-10 |
| Этапы, время, наследование и параллельность | FR-11…FR-13 |
| Word/Excel | FR-18 |
| Рейтинг 0…10 и предмодерация | FR-15, FR-16 |
| Истории приготовления | FR-17 |
| Гость, пользователь, администратор | Раздел 3 |
| FastAPI и Django, сроки | Разделы 2, 9, 10 |
