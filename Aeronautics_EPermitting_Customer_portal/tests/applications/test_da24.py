import re
import allure
import pytest
from pages.dashboard.Applications.DA24_page import DA24Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA24_001 - End-to-End DA-24 Special Landing Strip Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.smoke
def test_da24_application_submission(da24_page: DA24Page, payment_page: PaymentPage):
    """
    Test Case ID: TC_AERO_DA24_001
    Verifies end-to-end DA-24 Special Landing Strip License submission reusing DA5Page logic:
      1. Open Create Application -> Applications Listing -> #Apply_DA24.
      2. Select 1st available Facility Type option.
      3. Fill Dates (From = today, To = +20 days), Times, Aero Activity = No, and Purpose (Faker).
      4. Add Facility & Location (selects No, hardcoded NJ address/GIS, Faker owner).
      5. Fill checklist radios + DA-24 Operational Information questions (No).
      6. Add Pilot and Aircraft records (Faker).
      7. Upload dummy PDFs across all visible supporting document widgets.
      8. Certify, submit DA-24 application, and confirm Success dialog.
      9. Handle post-submit routing (Payment Gateway or Dashboard).
    """
    with allure.step("1. Navigate to Create Application and open DA-24 form"):
        da24_page.open_da24_application()

    with allure.step("2. Select 1st available Facility Type option"):
        da24_page.select_facility_type()

    with allure.step("3. Fill Dates (To = +20 days), Times, Aero Activity, and Purpose"):
        da24_page.fill_dates_and_purpose(days_ahead=20)

    with allure.step("4. Add Facility and Location (hardcoded NJ address/GIS + Faker owner)"):
        da24_page.add_facility_location()

    with allure.step("5. Fill Public Event, checklist, and DA-24 Operational Information radios"):
        da24_page.fill_event_and_checklist()

    with allure.step("6. Add Pilot and Aircraft records (Faker)"):
        da24_page.add_pilot_and_aircraft()

    with allure.step("7. Upload unique dummy PDFs across all supporting document controls"):
        da24_page.upload_supporting_documents()

    with allure.step("8. Certify, submit DA-24 application, and confirm Success dialog"):
        da24_page.certify_and_submit()

    with allure.step("9. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da24_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da24_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da24_page.verify_redirected_to_dashboard()

