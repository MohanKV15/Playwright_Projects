import allure
import pytest
from pages.dashboard.Applications.DA1_page import DA1Page


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Applications")
@allure.story("TC_AERO_DA1_001 - End-to-End DA1 Application Submission")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.applications
@pytest.mark.regression
def test_da1_application_submission(da1_page: DA1Page):
    """
    Test Case ID: TC_AERO_DA1_001
    Verifies end-to-end DA1 Application submission on Aeronautics Customer Portal:
      1. Open Create Application -> Applications Listing -> #Apply_DA1.
      2. Fill Facility Name (Faker) and hardcoded NJ location + GIS coordinates
         ('2064 Oak Tree Rd', Middlesex, Edison Township, 08820, Lon: 74-22-30.5733W, Lat: 40-34-33.2415N).
      3. Fill Elevation, radios, Same as facility address, and Manager details (Faker).
      4. Select Facility Use, Facility Type, Ownership, and Surface checkboxes.
      5. Upload dummy PDF across all supporting document widgets.
      6. Certify with Faker Print Name & Title, click Submit Request, click OK on Success dialog,
         and verify redirect back to Home/Dashboard.
    """
    with allure.step("1. Navigate to Create Application and open DA1 form"):
        da1_page.open_da1_application()

    with allure.step("2. Fill Facility Name (Faker) and hardcoded NJ location + Longitude/Latitude"):
        da1_page.fill_facility_and_location()

    with allure.step("3. Fill Elevation, radio options, and Manager details (Faker)"):
        da1_page.fill_elevation_and_manager_details()

    with allure.step("4. Select Facility Use, Facility Type, Ownership, and Surface options"):
        da1_page.fill_facility_type_and_surfaces()

    with allure.step("5. Upload dummy PDF across supporting document controls"):
        da1_page.upload_supporting_documents()

    with allure.step("6. Certify, submit DA1 application, click OK, and verify Dashboard redirect"):
        da1_page.certify_and_submit()
