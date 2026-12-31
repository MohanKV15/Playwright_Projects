import re
import allure
import pytest
from pages.dashboard.Applications.DA1042_page import DA1042Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA1042_001 - End-to-End DA-1042 Aeronautical Activity Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.parametrize(
    "activity_type",
    [
        pytest.param(
            DA1042Page.ACTIVITY_AERIAL_APPLICATION,
            id="aerial_application",
            marks=[pytest.mark.smoke, pytest.mark.regression],
        ),
        pytest.param(DA1042Page.ACTIVITY_AERIAL_ADVERTISING, id="aerial_advertising"),
        pytest.param(DA1042Page.ACTIVITY_SPORT_PARACHUTE, id="sport_parachute_center"),
    ],
)
def test_da1042_application_submission(da1042_page: DA1042Page, payment_page: PaymentPage, activity_type: str):
    """
    Test Case ID: TC_AERO_DA1042_001
    Verifies end-to-end DA-1042 Aeronautical Activity submission across all three Activity Types:
      1. Aerial Application
      2. Aerial Advertising
      3. Sport Parachute Center
    """
    with allure.step("1. Navigate to Create Application and open DA-1042 form"):
        da1042_page.open_da1042_application()

    with allure.step(f"2. Select Activity Type '{activity_type}', Office (1st option), and Base Contact"):
        da1042_page.select_activity_and_office_details(activity_type=activity_type)

    with allure.step("3. Add Location and Facility (1st option, Faker contact, Sunday schedule)"):
        da1042_page.add_location_and_facility()

    with allure.step("4. Fill Appendix A questions"):
        da1042_page.fill_appendix_questions()

    with allure.step("5. Add Additional Pilot and Aircraft records (Faker + NJ defaults)"):
        da1042_page.add_additional_pilot_and_aircraft()

    with allure.step("6. Upload unique dummy PDFs across all supporting document controls"):
        da1042_page.upload_supporting_documents()

    with allure.step("7. Certify, submit DA-1042 application, and confirm Success dialog"):
        da1042_page.certify_and_submit()

    with allure.step("8. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da1042_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da1042_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da1042_page.verify_redirected_to_dashboard()

