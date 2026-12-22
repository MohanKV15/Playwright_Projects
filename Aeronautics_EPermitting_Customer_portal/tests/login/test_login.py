import allure
import pytest
from pages.login.login_page import LoginPage
from utils.config import Config
from utils.data_reader import DataReader

LOGIN_DATA = DataReader.load_json(Config.TESTDATA_DIR / "login_data.json")


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Authentication")
@allure.story("TC_AERO_LOG_001 - Valid Login Workflow")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.login
@pytest.mark.smoke
def test_valid_login(login_page: LoginPage):
    """
    Test Case ID: TC_AERO_LOG_001 (Positive)
    Verifies valid user login to Aeronautics E-Permitting Customer Portal.
    """
    valid = LOGIN_DATA["valid_credentials"]

    with allure.step("1. Navigate to Aeronautics Customer Portal Login page"):
        login_page.navigate_to_login()

    with allure.step("2. Verify login form elements are visible"):
        login_page.verify_login_page_elements()

    with allure.step(f"3. Fill Email ({valid['email']}) and Password, then click Login"):
        login_page.login(email=valid["email"], password=valid["password"])

    with allure.step("4. Verify successful landing on Customer Portal Dashboard"):
        login_page.verify_successful_login()


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Authentication")
@allure.story("TC_AERO_LOG_002 - Invalid Credentials Validation")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.login
@pytest.mark.smoke
@pytest.mark.regression
def test_invalid_login(login_page: LoginPage):
    """
    Test Case ID: TC_AERO_LOG_002 (Negative)
    Verifies invalid credentials are rejected cleanly with an error modal and dismissed.
    """
    data = LOGIN_DATA["invalid_credentials"]

    with allure.step("1. Navigate to Aeronautics Customer Portal Login page"):
        login_page.navigate_to_login()

    with allure.step(f"2. Submit invalid credentials ({data['email']})"):
        login_page.fill_email(data["email"])
        login_page.fill_password(data["password"])
        login_page.click_login()

    with allure.step("3. Verify error notification appears and dismiss it"):
        login_page.verify_invalid_login_popup(expected_text=data.get("expected_error"))
        login_page.dismiss_error_modal()


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Authentication")
@allure.story("TC_AERO_LOG_003 - Empty Credentials Validation")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.login
@pytest.mark.smoke
@pytest.mark.regression
def test_empty_credentials(login_page: LoginPage):
    """
    Test Case ID: TC_AERO_LOG_003 (Empty / Boundary)
    Verifies submitting empty credentials keeps user on Login and displays required field validations.
    """
    data = LOGIN_DATA["empty_credentials"]

    with allure.step("1. Navigate to Aeronautics Customer Portal Login page"):
        login_page.navigate_to_login()

    with allure.step("2. Click Login with blank Email and Password"):
        login_page.fill_email(data["email"])
        login_page.fill_password(data["password"])
        login_page.click_login()

    with allure.step("3. Verify page remains on Login and shows mandatory field validations"):
        login_page.verify_empty_field_validations(
            expected_email_error=data.get("expected_email_error"),
            expected_password_error=data.get("expected_password_error"),
        )
