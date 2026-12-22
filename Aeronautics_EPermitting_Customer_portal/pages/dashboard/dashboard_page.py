import logging
from playwright.sync_api import Page, expect
from pages.core.base_page import BasePage
from utils.config import Config

logger = logging.getLogger(__name__)


class DashboardPage(BasePage):
    """
    Page Object representing the Aeronautics E-Permitting Customer Portal Dashboard.
    Verifies post-login dashboard container, all core action cards, and zero error alerts.
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # Dashboard Container & Cards
        self.dashboard_form = page.locator("#partial-form")
        self.create_application_card = page.get_by_text("Create Application **NOT FOR")
        self.action_items_card = page.get_by_text("Action Items Complete saved")
        self.applications_license_list_card = page.get_by_text(
            "Applications/License List View status of submitted applications and licenses."
        )
        self.payment_activity_card = page.get_by_text("Payment Activity View your")

        # Error Alerts
        self.error_alerts = page.locator(".alert-danger:visible, .field-validation-error:visible, .k-alert-error:visible")

    def navigate_to_dashboard(self) -> "DashboardPage":
        """Navigates to the Customer Portal Dashboard if not already there."""
        if "4321CustomerPortalDashboardFull" not in self.page.url:
            self.navigate(Config.DASHBOARD_URL)
        self._wait_for_loader()
        expect(self.dashboard_form.first).to_be_visible(timeout=20000)
        return self

    def verify_dashboard_loaded(self, timeout_ms: int = 15000) -> "DashboardPage":
        """Verifies #partial-form, all four dashboard cards, and zero error alerts."""
        self.logger.info("Verifying Aeronautics Customer Portal dashboard container and cards")
        for element in (
            self.dashboard_form,
            self.create_application_card,
            self.action_items_card,
            self.applications_license_list_card,
            self.payment_activity_card,
        ):
            expect(element.first).to_be_visible(timeout=timeout_ms)
        expect(self.error_alerts).to_have_count(0, timeout=5000)
        return self
