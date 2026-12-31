import re
import allure
import pytest
from pages.dashboard.Applications.DA31_page import DA31Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA31_001 - End-to-End DA-31 Creation or Expansion Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.smoke
def test_da31_application_submission(da31_page: DA31Page, payment_page: PaymentPage):
    """
    Test Case ID: TC_AERO_DA31_001
    Verifies end-to-end DA-31 Creation or Expansion submission:
      1. Open Create Application -> Applications Listing -> #Apply_DA31.
      2. Fill Narrative, Yes radios, hardcoded NJ property/GIS coordinates, County & checkboxes (Faker).
      3. Add Expert entry (1st Expert Type + Faker contact/address).
      4. Upload dummy PDFs across all visible supporting document controls.
      5. Certify, submit DA-31 application, and confirm Success dialog.
      6. Handle post-submit routing (Payment Gateway or Dashboard).
    """
    with allure.step("1. Navigate to Create Application and open DA-31 form"):
        da31_page.open_da31_application()

    with allure.step("2. Fill Narrative, Property & GIS coordinates (Faker + hardcoded NJ location)"):
        da31_page.fill_narrative_and_property_details()

    with allure.step("3. Add Expert details (Faker)"):
        da31_page.add_expert_details()

    with allure.step("4. Upload unique dummy PDFs across all supporting document controls"):
        da31_page.upload_supporting_documents()

    with allure.step("5. Certify, submit DA-31 application, and confirm Success dialog"):
        da31_page.certify_and_submit()

    with allure.step("6. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da31_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da31_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da31_page.verify_redirected_to_dashboard()

