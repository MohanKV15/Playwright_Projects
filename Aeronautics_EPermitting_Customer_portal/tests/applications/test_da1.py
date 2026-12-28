import allure
import pytest
from pages.dashboard.Applications.DA1_page import DA1Page
from pages.payment.payment_page import PaymentPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA1_001 - End-to-End DA1 Application Submission & Payment")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
@pytest.mark.parametrize(
    "facility_use, facility_type, ownership, expects_payment",
    [
        pytest.param(
            "Public Use", "Airport", "None", True,
            id="public_use_none_paid",
            marks=[pytest.mark.smoke, pytest.mark.regression],
        ),
        pytest.param("Restricted Use", "Airport", "None", True, id="restricted_use_none_paid"),
        pytest.param("Special Use", "Airport", "None", True, id="special_use_none_paid"),
        pytest.param("Public Use", "Airport", "Government", False, id="public_use_government_exempt"),
        pytest.param("Public Use", "Airport", "Military", False, id="public_use_military_exempt"),
        pytest.param("Public Use", "Airport", "NJ State Police", False, id="public_use_nj_state_police_exempt"),
    ],
)
def test_da1_application_submission(
    da1_page: DA1Page,
    payment_page: PaymentPage,
    facility_use: str,
    facility_type: str,
    ownership: str,
    expects_payment: bool,
):
    """
    Test Case ID: TC_AERO_DA1_001
    Verifies end-to-end DA1 Application submission across all Facility Use types
    ('Public Use', 'Restricted Use', 'Special Use') and Ownership ('None' paid vs exempt):
      1. Open Create Application -> Applications Listing -> #Apply_DA1.
      2. Fill Facility Name (Faker) and hardcoded NJ location + GIS coordinates
         ('2064 Oak Tree Rd', Middlesex, Edison Township, 08820, Lon: 74-22-30.5733W, Lat: 40-34-33.2415N).
      3. Fill Elevation, radios, Same as facility address, and Manager details (Faker).
      4. Select Facility Use, Facility Type, Ownership (when visible), Surfaces, and Special Use
         extra fields (Airport Question, Pilot, Aircraft) when Facility Use is 'Special Use'.
      5. Upload dummy PDF across all supporting document widgets.
      6. Certify with Faker Print Name & Title, click Submit Request, and click OK on Success dialog.
      7. If fee applies (expects_payment=True), complete Credit/Debit Card payment on Payment Gateway;
         if fee-exempt (expects_payment=False), verify direct redirect to Home/Dashboard.
    """
    with allure.step("1. Navigate to Create Application and open DA1 form"):
        da1_page.open_da1_application()

    with allure.step("2. Fill Facility Name (Faker) and hardcoded NJ location + Longitude/Latitude"):
        da1_page.fill_facility_and_location()

    with allure.step("3. Fill Elevation, radio options, and Manager details (Faker)"):
        da1_page.fill_elevation_and_manager_details()

    with allure.step(f"4. Select Facility Use ('{facility_use}'), Type ('{facility_type}'), Ownership ('{ownership}'), and Surfaces"):
        da1_page.fill_facility_type_and_surfaces(
            facility_use=facility_use,
            facility_type=facility_type,
            ownership=ownership,
        )

    with allure.step("5. Upload dummy PDF across supporting document controls"):
        da1_page.upload_supporting_documents()

    with allure.step("6. Certify, submit DA1 application, and confirm Success dialog"):
        da1_page.certify_and_submit()

    if expects_payment:
        with allure.step("7. Complete Credit/Debit Card payment on Payment Gateway"):
            payment_page.select_credit_debit_card()
            payment_page.fill_customer_information()
            payment_page.fill_card_details()
            payment_page.submit_payment()
            payment_page.verify_payment_success()
    else:
        with allure.step("7. Verify fee-exempt redirect directly to Home/Dashboard"):
            da1_page.verify_redirected_to_dashboard()
