import re
import allure
import pytest
from pages.dashboard.Applications.DA5_page import DA5Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA5_001 - End-to-End DA-5 / DA-5S / DA-24 Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.parametrize(
    "application_type",
    [
        pytest.param(DA5Page.APP_TYPE_DA5, id="da5", marks=[pytest.mark.smoke, pytest.mark.regression]),
        pytest.param(DA5Page.APP_TYPE_DA5S, id="da5s"),
        pytest.param(DA5Page.APP_TYPE_DA24, id="da24"),
    ],
)
def test_da5_application_submission(da5_page: DA5Page, payment_page: PaymentPage, application_type: str):
    """
    Test Case ID: TC_AERO_DA5_001
    Verifies end-to-end submission across all three Temporary Facility Application Types:
      1. DA 5  - Temporary Aeronautical Facility (default)
      2. DA 5S - Special Temporary Aeronautical Facility
      3. DA 24 - Special Landing Strip License
    """
    with allure.step("1. Navigate to Create Application and open DA-5 form"):
        da5_page.open_da5_application()

    with allure.step(f"2. Select Application Type '{application_type}'"):
        da5_page.select_application_type(application_type=application_type)

    with allure.step("3. Select 1st available Facility Type option"):
        da5_page.select_facility_type()

    with allure.step("4. Fill Dates (To = +20 days), Times, Aero Activity, and Purpose"):
        da5_page.fill_dates_and_purpose(days_ahead=20)

    with allure.step("5. Add Facility and Location (hardcoded NJ address/GIS + Faker owner)"):
        da5_page.add_facility_location()

    with allure.step("6. Fill Public Event and safety checklist radios"):
        da5_page.fill_event_and_checklist()

    with allure.step("7. Add Pilot and Aircraft records (Faker)"):
        da5_page.add_pilot_and_aircraft()

    with allure.step("8. Upload unique dummy PDFs across all supporting document controls"):
        da5_page.upload_supporting_documents()

    with allure.step("9. Certify, submit application, and confirm Success dialog"):
        da5_page.certify_and_submit()

    with allure.step("10. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da5_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da5_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da5_page.verify_redirected_to_dashboard()
