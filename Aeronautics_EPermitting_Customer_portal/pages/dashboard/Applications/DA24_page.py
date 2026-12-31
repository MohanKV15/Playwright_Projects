from playwright.sync_api import Page
from pages.dashboard.Applications.DA5_page import DA5Page


class DA24Page(DA5Page):
    """
    Page Object Model for Aeronautics E-Permitting - DA-24 Special Landing Strip License.
    Inherits all form, modal, checklist, pilot/aircraft, upload, and submission logic
    directly from DA5Page to avoid duplication — overrides only the DA-24 entry trigger.
    """

    def __init__(self, page: Page):
        super().__init__(page)
        self.da24_card_text = page.get_by_text("DA-24 Special Landing Strip", exact=False)
        self.apply_da24_button = page.locator("#Apply_DA24")

    def open_da24_application(self) -> "DA24Page":
        """Navigates to Applications Listing, verifies DA-24 card, and clicks #Apply_DA24."""
        self.open_applications_listing()
        self.da24_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da24_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da24_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self.page.get_by_text("Special Landing Strip", exact=False).first.wait_for(state="visible", timeout=20000)
        self.facility_type_div.first.wait_for(state="visible", timeout=20000)
        self._wait_for_loader()
        self.page.wait_for_timeout(2000)
        self._wait_for_loader()
        return self

