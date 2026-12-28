import re
import allure
import pytest
from pages.dashboard.Applications.DA2_page import DA2Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA2_001 - End-to-End DA-2 Permit Transfer Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.parametrize(
    "license_type",
    [
        pytest.param("Facility License", id="facility_license", marks=[pytest.mark.smoke, pytest.mark.regression]),
        pytest.param("Activity License", id="activity_license"),
    ],
)
def test_da2_permit_transfer_submission(da2_page: DA2Page, payment_page: PaymentPage, license_type: str):
    """
    Test Case ID: TC_AERO_DA2_001
    Verifies end-to-end DA-2 Permit Transfer submission for both 'Facility License' and 'Activity License':
      1. Open Create Application -> Applications Listing -> #Apply_DA2.
      2. Select License Type ('Facility License' or 'Activity License').
      3. Fill only empty Manager/Owner (for Facility License) or Base/Activity Contacts &
         Operating Schedule (for Activity License), plus empty Alternate & Emergency Contacts (Faker).
      4. Upload unique dummy PDFs across all visible supporting document widgets.
      5. Certify with Faker Print Name & Title, click Submit Request, and click OK on Success dialog.
      6. Complete Credit/Debit Card payment if routed to Payment Gateway, or verify Dashboard redirect.
    """
    with allure.step("1. Navigate to Create Application and open DA-2 Permit Transfer form"):
        da2_page.open_da2_application()

    with allure.step(f"2. Select License Type '{license_type}'"):
        da2_page.select_license_type(license_type=license_type)

    if "activity" in license_type.lower():
        with allure.step("3a. Fill empty Alternate, Emergency, Base/Activity Contacts & Operating Schedule"):
            da2_page.fill_missing_alternate_and_emergency_contacts()
            da2_page.fill_activity_contacts_and_schedule()
    else:
        with allure.step("3b. Fill empty Manager, Owner, Alternate & Emergency Contact fields"):
            da2_page.fill_missing_manager_and_owner_details()
            da2_page.fill_missing_alternate_and_emergency_contacts()

    with allure.step("4. Upload unique dummy PDFs across all supporting document controls"):
        da2_page.upload_supporting_documents()

    with allure.step("5. Certify, submit DA-2 application, and confirm Success dialog"):
        da2_page.certify_and_submit()

    with allure.step("6. Handle post-submit routing (Payment Gateway or Dashboard)"):
        da2_page.page.wait_for_url(
            re.compile(r".*(Checkout/Payment|CustomerPortalDashboard)", re.I),
            timeout=60000,
        )
        if re.search(r"Checkout/Payment", da2_page.page.url, re.I):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
        else:
            da2_page.verify_redirected_to_dashboard()

