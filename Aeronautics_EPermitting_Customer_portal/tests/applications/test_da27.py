import re
import allure
import pytest
from pages.dashboard.Applications.DA27_page import DA27Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA27_001 - End-to-End DA-27 Aerial Exhibition Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.parametrize(
    "is_yes_flow",
    [
        pytest.param(True, id="yes_licensed_event", marks=[pytest.mark.smoke, pytest.mark.regression]),
        pytest.param(False, id="no_unlicensed_event"),
    ],
)
def test_da27_application_submission(da27_page: DA27Page, payment_page: PaymentPage, is_yes_flow: bool):
    """
    Test Case ID: TC_AERO_DA27_001
    Verifies end-to-end DA-27 Aerial Exhibition submission for both Yes (licensed facility)
    and No (manual staging/event address + hardcoded NJ GIS coordinates) flows:
      1. Open Create Application -> Applications Listing -> #Apply_DA27.
      2. Select Air Show, Aerial Acrobatics, Yes/No in Event Info, and Duration (today -> +20 days).
      3. Fill Staging/Event Location, Property Owner (Faker), Physician & Airplane.
      4. Add Schedule of Events entry and Pilot entry (Faker).
      5. Upload dummy PDFs across all visible supporting document controls.
      6. Certify, submit DA-27 application, and confirm Success dialog.
      7. Handle post-submit routing (Payment Gateway or Dashboard).
    """
    with allure.step("1. Navigate to Create Application and open DA-27 form"):
        da27_page.open_da27_application()

    with allure.step(f"2. Fill Event Information (is_yes_flow={is_yes_flow}, From=today, To=+20 days)"):
        da27_page.fill_event_info(is_yes_flow=is_yes_flow, days_ahead=20)

    with allure.step("3. Fill Staging/Event Location, Property Owner (Faker), Physician & Airplane"):
        da27_page.fill_staging_and_owner_details(is_yes_flow=is_yes_flow)

    with allure.step("4. Add Schedule of Events and Pilot records (Faker)"):
        da27_page.add_schedule_event_and_pilot()

    with allure.step("5. Upload unique dummy PDFs across all supporting document controls"):
        da27_page.upload_supporting_documents()

    with allure.step("6. Certify, submit DA-27 application, and confirm Success dialog"):
        da27_page.certify_and_submit()

    with allure.step("7. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da27_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da27_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da27_page.verify_redirected_to_dashboard()
