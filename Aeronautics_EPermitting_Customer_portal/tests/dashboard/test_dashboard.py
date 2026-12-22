import allure
import pytest
from pages.dashboard.dashboard_page import DashboardPage


@allure.epic("Aeronautics E-Permitting Customer Portal")
@allure.feature("Customer Dashboard")
@allure.story("TC_AERO_DASH_001 - Dashboard Verification")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.dashboard
@pytest.mark.smoke
@pytest.mark.authenticated
def test_dashboard_cards_visible(dashboard_page: DashboardPage):
    """
    Test Case ID: TC_AERO_DASH_001
    Verifies post-login Customer Portal Dashboard loads cleanly with all core cards:
      1. Navigate to Customer Portal Dashboard.
      2. Verify #partial-form and all 4 dashboard cards (Create Application, Action Items,
         Applications/License List, Payment Activity) with zero error alerts.
    """
    with allure.step("1. Navigate to Customer Portal Dashboard"):
        dashboard_page.navigate_to_dashboard()

    with allure.step("2. Verify dashboard container and all 4 cards are visible without errors"):
        dashboard_page.verify_dashboard_loaded()
