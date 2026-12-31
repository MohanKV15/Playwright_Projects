import re
from playwright.sync_api import Page, expect
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA6Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-6 Self-Inspection for Non-Public Use.
    Inherits shared listing, PDF uploads, certification, and submission from ApplicationBasePage.
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # DA-6 Trigger & Container
        self.da6_card_text = page.get_by_text("DA-6 Self-Inspection for Non-", exact=False)
        self.apply_da6_button = page.locator("#Apply_DA6")
        self.form_scroll = page.locator(".rulis-cp-app-form-scroll")

        # DA-6 Facility Dropdown & Inspection Fields
        self.facility_name_dropdown = page.locator("#FacilityDDdiv span.k-widget.k-dropdown")
        self.runway_length_input = page.get_by_role("textbox", name=re.compile(r"Runway Length", re.I))
        self.turf_option = page.get_by_text("Turf", exact=True)
        self.good_options = page.get_by_text("Good", exact=True)
        self.placeholder_1 = page.locator("#Text_PlaceHolder1")
        self.placeholder_2 = page.locator("#Text_PlaceHolder2")
        self.obstructed_option = page.get_by_text("Obstructed", exact=True)
        self.explain_obstruction_input = page.get_by_role("textbox", name=re.compile(r"Explain Obstruction \*", re.I))
        self.aircraft_type_input = page.get_by_role("textbox", name=re.compile(r"Type of Aircraft \*", re.I))
        self.annual_ops_input = page.get_by_role("textbox", name=re.compile(r"Number of Annual Operations \*", re.I))
        self.remarks_input = page.get_by_role("textbox", name=re.compile(r"Remarks \*", re.I))
        self.yes_option = page.get_by_text("Yes", exact=True)

    def open_da6_application(self) -> "DA6Page":
        """Navigates to Applications Listing, verifies DA-6 card, and clicks #Apply_DA6."""
        self.open_applications_listing()
        self.da6_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da6_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da6_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self._wait_for_loader()
        return self

    def fill_inspection_details(self) -> "DA6Page":
        """Fills all DA-6 self-inspection fields and radios using Faker."""
        self.logger.info("Filling DA-6 Self-Inspection details")
        if self.facility_name_dropdown.count() > 0 and self.facility_name_dropdown.first.is_visible():
            ddl = self.facility_name_dropdown.first
            ddl.wait_for(state="visible", timeout=15000)
            self.kendo_dropdown.select_first_loaded_option_by_id("Application_Id", fallback_locator=ddl)
            self._wait_for_loader()
            self.page.wait_for_timeout(400)

        self.runway_length_input.first.wait_for(state="visible", timeout=15000)
        self.fill_if_empty(self.runway_length_input, f"{fake.random_int(1500, 5000)} ft")

        if self.turf_option.count() > 0 and self.turf_option.first.is_visible():
            self.turf_option.first.scroll_into_view_if_needed()
            self.turf_option.first.click(force=True)

        if self.good_options.count() > 0 and self.good_options.nth(0).is_visible():
            self.good_options.nth(0).click(force=True)

        self.fill_if_empty(self.placeholder_1, fake.sentence(nb_words=3))
        self.fill_if_empty(self.placeholder_2, fake.sentence(nb_words=3))

        if self.obstructed_option.count() > 0 and self.obstructed_option.first.is_visible():
            self.obstructed_option.first.scroll_into_view_if_needed()
            self.obstructed_option.first.click(force=True)
            self.fill_if_empty(self.explain_obstruction_input, fake.sentence(nb_words=5))

        for idx in (1, 2):
            if self.good_options.count() > idx and self.good_options.nth(idx).is_visible():
                self.good_options.nth(idx).scroll_into_view_if_needed()
                self.good_options.nth(idx).click(force=True)

        self.fill_if_empty(
            self.aircraft_type_input,
            fake.random_element(["Cessna 172", "Piper PA-28", "Beechcraft Bonanza"]),
        )
        self.fill_if_empty(self.annual_ops_input, str(fake.random_int(20, 500)))
        self.fill_if_empty(self.remarks_input, fake.sentence(nb_words=6))

        if self.yes_option.count() > 0 and self.yes_option.first.is_visible():
            self.yes_option.first.scroll_into_view_if_needed()
            self.yes_option.first.click(force=True)
        return self

