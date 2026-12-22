# Aeronautics E-Permitting Customer Portal — Playwright + Pytest Automation

Enterprise POM automation framework for the **NJDOT Aeronautics E-Permitting Customer Portal** (`https://u-njaerocp.bemcorp.net/Home/AccountEntra`).

## Architecture
- `conftest.py`: Session-scoped `storage_state` auth with `pytest-xdist` worker locking, isolated `page` context with tracing & failure screenshot/trace Allure attachment, and optional RAG diagnostics.
- `pages/core/`: `BasePage` and decoupled `KendoControls` (`KendoDropdown`, `KendoDatePicker`, `KendoNumericTextBox`, `KendoTabStrip`, `KendoDialog`).
- `pages/`: Feature Page Objects (`login/`, `dashboard/`).
- `fixtures/page_fixtures.py`: Dependency-injected Page Object fixtures.
- `utils/`: `config.py`, `data_reader.py`, `logger.py`, `rag_helper.py`.
- `testdata/`: JSON test data & dynamic upload fixtures.
- `tests/`: Pytest + Allure test suites (`login/`, `dashboard/`).

## Quick Start
```powershell
cd "C:\Users\Mohan(QAQC)\PlaywrightProjects\Aeronautics_EPermitting_Customer_portal"

# Run smoke suite (headed)
python -m pytest -m smoke -v --headed

# Run login & dashboard tests in parallel
python -m pytest -n auto -v

# View Allure report
allure open reports/allure-report
```

