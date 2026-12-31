import re
import allure
import pytest
from pages.dashboard.Applications.DA3_page import DA3Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA3_001 - End-to-End DA-3 Alteration / Deactivation Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.parametrize(
    "application_type",
    [
        pytest.param(
            DA3Page.APPLICATION_TYPE_ALTERATION,
            id="alteration_construction",
            marks=[pytest.mark.smoke, pytest.mark.regression],
        ),
        pytest.param(DA3Page.APPLICATION_TYPE_DEACTIVATION, id="deactivation"),
        pytest.param(DA3Page.APPLICATION_TYPE_CONDITIONS, id="alteration_restricted_special_use"),
    ],
)
def test_da3_application_submission(da3_page: DA3Page, payment_page: PaymentPage, application_type: str):
    """
    Test Case ID: TC_AERO_DA3_001
    Verifies end-to-end DA-3 submission across all three Application Types:
      1. Alteration / Construction
      2. Deactivation
      3. Alteration of restricted Use or Special Use license conditions
    """
    with allure.step("1. Navigate to Create Application and open DA-3 form"):
        da3_page.open_da3_application()

    with allure.step(f"2. Select Application Type '{application_type}'"):
        da3_page.select_application_type(application_type=application_type)

    with allure.step("3. Select facility, answer radio questions, and fill FAA Location Identifier (Faker)"):
        da3_page.fill_facility_and_questions()

    with allure.step("4. Upload unique dummy PDFs across all visible supporting document controls"):
        da3_page.upload_supporting_documents()

    with allure.step("5. Certify, submit DA-3 application, and confirm Success dialog"):
        da3_page.certify_and_submit()

    with allure.step("6. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da3_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da3_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da3_page.verify_redirected_to_dashboard()

