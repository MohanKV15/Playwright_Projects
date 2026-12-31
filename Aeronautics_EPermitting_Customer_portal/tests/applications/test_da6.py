import allure
import pytest
from pages.dashboard.Applications.DA6_page import DA6Page


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA6_001 - End-to-End DA-6 Self-Inspection Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.smoke
def test_da6_application_submission(da6_page: DA6Page):
    """
    Test Case ID: TC_AERO_DA6_001
    Verifies end-to-end DA-6 Self-Inspection for Non-Public Use submission:
      1. Open Create Application -> Applications Listing -> #Apply_DA6.
      2. Fill inspection details, radios, and remarks (Faker).
      3. Upload dummy PDFs across visible supporting document widgets.
      4. Certify with Faker Print Name & Title, click Submit Request, and click OK on confirmation.
      5. Verify redirect back to Home/Dashboard.
    """
    with allure.step("1. Navigate to Create Application and open DA-6 form"):
        da6_page.open_da6_application()

    with allure.step("2. Fill DA-6 inspection details, radios, and remarks (Faker)"):
        da6_page.fill_inspection_details()

    with allure.step("3. Upload dummy PDFs across all visible supporting document controls"):
        da6_page.upload_supporting_documents()

    with allure.step("4. Certify, submit DA-6 application, and click OK on confirmation dialog"):
        da6_page.certify_and_submit()

    with allure.step("5. Verify redirect back to Dashboard"):
        da6_page.verify_redirected_to_dashboard()

