import logging
import re
from typing import Optional
from faker import Faker
from playwright.sync_api import Page, expect
from pages.dashboard.Applications.application_base_page import ApplicationBasePage

logger = logging.getLogger(__name__)
fake = Faker()


class DA1Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA1 Permanent Aeronautical Facility License.
    Inherits shared listing, location/GIS, PDF upload, and certification logic from ApplicationBasePage,
    and delegates all Kendo UI dropdown interactions to self.kendo_dropdown.
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # DA1 Trigger
        self.apply_da1_button = page.locator("#Apply_DA1")

        # DA1-Specific Elevation, Radios & Manager Info (target Kendo radio labels for visibility)
        self.elevation_input = page.locator("#ElevationMSL")
        self.is_hospital_no = page.locator("label[for='IsHospital_no_No'], #IsHospital_no_No")
        self.night_ops_no = page.locator("label[for='HasNightOperations_no_No'], #HasNightOperations_no_No")
        self.ifr_approaches_no = page.locator("label[for='HasIFRApproaches_no_No'], #HasIFRApproaches_no_No")
        self.elevated_site_no = page.locator("label[for='IsLandingSiteElevated_no_No'], #IsLandingSiteElevated_no_No")
        self.applicant_owns_yes = page.locator("label[for='ApplicantOwnsProperty_yes_Yes'], #ApplicantOwnsProperty_yes_Yes")
        self.same_as_facility_checkbox = page.get_by_text("Same as facility address?")
        self.manager_first_name_input = page.locator("#ManagerFirstName")
        self.manager_last_name_input = page.locator("#ManagerLastName")
        self.manager_phone_input = page.locator("#ManagerPhoneNumber")
        self.manager_email_input = page.locator("#ManagerEmail")

        # DA1-Specific Facility Type & Surfaces (#facility_TypeDiv)
        self.facility_type_div = page.locator("#facility_TypeDiv")
        self.facility_use_dropdown = page.locator("#facility_TypeDiv span.k-widget.k-dropdown:visible").nth(0)
        self.facility_type_dropdown = page.locator("#facility_TypeDiv span.k-widget.k-dropdown:visible").nth(1)
        self.ownership_dropdown = page.locator("#facility_TypeDiv span.k-widget.k-dropdown:visible").nth(2)
        self.asphalt_checkbox = page.get_by_text("Asphalt", exact=True)
        self.turf_checkbox = page.get_by_text("Turf", exact=True)

    def open_da1_application(self) -> "DA1Page":
        """Opens Applications listing and clicks #Apply_DA1."""
        self.open_applications_listing()
        self.apply_da1_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da1_button.first.click()
        self._wait_for_loader()
        self.facility_name_input.first.wait_for(state="visible", timeout=30000)
        return self

    def fill_elevation_and_manager_details(
        self,
        elevation: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
    ) -> "DA1Page":
        """Fills Elevation, radio selections, Same as facility address, and Manager details using Faker."""
        elev = elevation or str(fake.random_int(1, 50))
        f_name = first_name or fake.first_name()
        l_name = last_name or fake.last_name()
        ph = phone or fake.numerify("(973) 555-####")
        em = email or fake.email()

        self.logger.info(f"Filling Elevation '{elev}' and Manager '{f_name} {l_name}'")
        self.elevation_input.first.fill(elev)

        for radio in (self.is_hospital_no, self.night_ops_no, self.ifr_approaches_no, self.elevated_site_no):
            if radio.first.is_visible():
                radio.first.click(force=True)

        if self.same_as_facility_checkbox.first.is_visible():
            self.same_as_facility_checkbox.first.click()

        self.manager_first_name_input.first.fill(f_name)
        self.manager_last_name_input.first.fill(l_name)
        self.manager_phone_input.first.fill(ph)
        self.manager_email_input.first.fill(em)

        if self.applicant_owns_yes.first.is_visible():
            self.applicant_owns_yes.first.click(force=True)
            self.page.wait_for_timeout(500)

        expect(self.facility_type_div.first).to_be_visible(timeout=15000)
        return self

    def fill_facility_type_and_surfaces(
        self,
        facility_use: str = "Public Use",
        facility_type: str = "Airport",
        ownership: str = "Government",
    ) -> "DA1Page":
        """Selects Facility Use, Facility Type, Ownership via KendoDropdown, and Surface checkboxes."""
        self.logger.info(f"Selecting Facility Type details: {facility_use}, {facility_type}, {ownership}")
        self.kendo_dropdown.select_option(self.facility_use_dropdown.first, facility_use)
        self.kendo_dropdown.select_option(self.facility_type_dropdown.first, facility_type)
        self.kendo_dropdown.select_option(self.ownership_dropdown.first, ownership)

        for cb in (self.asphalt_checkbox, self.turf_checkbox):
            if cb.first.is_visible():
                cb.first.click()

        return self
