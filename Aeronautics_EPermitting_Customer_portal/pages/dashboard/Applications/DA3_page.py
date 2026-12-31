import re
from typing import Optional
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA3Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-3 Alteration to or Deactivation
    of a Licensed Aeronautical Facility.
    Inherits shared listing, PDF uploads, certification, and submission from ApplicationBasePage,
    and delegates all Kendo UI interactions to self.kendo_dropdown / self.kendo_dialog.
    """

    APPLICATION_TYPE_ALTERATION = "Alteration / Construction"
    APPLICATION_TYPE_DEACTIVATION = "Deactivation"
    APPLICATION_TYPE_CONDITIONS = "Alteration of restricted Use or Special Use license conditions"

    def __init__(self, page: Page):
        super().__init__(page)

        # DA-3 Trigger & Sections
        self.da3_card_text = page.get_by_text("DA-3 Alteration to or", exact=False)
        self.apply_da3_button = page.locator("#Apply_DA3")
        self.form_scroll = page.locator(".rulis-cp-app-form-scroll")
        self.app_type_div = page.locator("#App_TypeDiv")
        self.facility_info_div = page.locator("#facility_InfoDiv")

        # DA-3 Facility Dropdown & Fields
        self.facility_dropdown = page.locator("#facility_InfoDiv span.k-widget.k-dropdown")
        self.yes_radios = page.locator("#facility_InfoDiv label.k-radio-label").filter(
            has_text=re.compile(r"^\s*Yes\s*$", re.I)
        )
        self.faa_location_identifier = page.locator("#FAALocationIdentifier")

    def open_da3_application(self) -> "DA3Page":
        """Navigates to Applications Listing, verifies DA-3 card, and clicks #Apply_DA3."""
        self.open_applications_listing()
        self.da3_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da3_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da3_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self.app_type_div.first.wait_for(state="visible", timeout=20000)
        self._wait_for_loader()
        self.page.wait_for_timeout(800)
        return self

    def select_application_type(self, application_type: str = APPLICATION_TYPE_ALTERATION) -> "DA3Page":
        """Selects one of the three DA-3 Application Type radio options and verifies it is checked."""
        self.logger.info(f"Selecting DA-3 Application Type: '{application_type}'")
        radio_input = self.app_type_div.locator(f"input[type='radio'][value='{application_type}']").first
        radio_label = self.app_type_div.locator("label.k-radio-label").filter(
            has_text=re.compile(rf"^\s*{re.escape(application_type.strip())}\s*$", re.I)
        ).first

        radio_label.scroll_into_view_if_needed()
        radio_label.wait_for(state="visible", timeout=15000)

        for attempt in range(3):
            if radio_input.count() > 0 and radio_input.is_checked():
                break
            if attempt == 0:
                radio_label.click(force=True)
            else:
                self.js_click(radio_input)
                radio_input.dispatch_event("change")
            self.page.wait_for_timeout(400)

        assert radio_input.count() == 0 or radio_input.is_checked(), (
            f"DA-3 Application Type radio '{application_type}' could not be selected."
        )
        self._wait_for_loader()
        self.page.wait_for_timeout(800)
        self.kendo_dialog.handle_alert(pattern=r"alert|confirm", button_text="OK")
        return self

    def fill_facility_and_questions(
        self,
        facility_name: Optional[str] = None,
        faa_id: Optional[str] = None,
    ) -> "DA3Page":
        """Selects a facility via KendoDropdown, answers visible Yes radios, and fills FAA ID (Faker)."""
        self.logger.info("Selecting facility and filling DA-3 details")
        if self.facility_dropdown.count() > 0 and self.facility_dropdown.first.is_visible():
            if facility_name:
                self.kendo_dropdown.select_option(self.facility_dropdown.first, facility_name)
            else:
                self.kendo_dropdown.select_first_option(self.facility_dropdown.first)
            self._wait_for_loader()
            self.page.wait_for_timeout(600)

        for idx in range(self.yes_radios.count()):
            radio = self.yes_radios.nth(idx)
            if radio.is_visible():
                radio.scroll_into_view_if_needed()
                radio.click(force=True)
                self.page.wait_for_timeout(300)

        try:
            self.faa_location_identifier.first.wait_for(state="visible", timeout=5000)
        except Exception:
            pass
        self.fill_if_empty(self.faa_location_identifier, faa_id or fake.bothify("???#").upper())
        return self

