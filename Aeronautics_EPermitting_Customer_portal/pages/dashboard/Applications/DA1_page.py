import re
from typing import Optional
from playwright.sync_api import Page, expect
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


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

        # DA1-Specific Elevation, Radios & Manager Info
        self.elevation_input = page.locator("#ElevationMSL")
        self.is_hospital_no = page.get_by_text("No", exact=True).nth(0)
        self.night_ops_no = page.get_by_text("No", exact=True).nth(1)
        self.ifr_approaches_no = page.get_by_text("No", exact=True).nth(2)
        self.elevated_site_no = page.get_by_text("No", exact=True).nth(3)
        self.applicant_owns_yes = page.get_by_text("Yes", exact=True).nth(4)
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

        # DA1 Special Use Extra Fields & Tables (Pilot & Aircraft)
        self.airport_question_radio = page.locator("#AirportQuestion > div:nth-child(4) > .k-radio-label")
        self.add_new_pilot_button = page.get_by_role("button", name=re.compile(r"Add New Pilot", re.I))
        self.pilot_name_input = page.get_by_role("textbox", name="Name *", exact=True)
        self.pilot_rating_input = page.get_by_role("textbox", name=re.compile(r"Rating \*", re.I))
        self.pilot_license_input = page.get_by_role("textbox", name=re.compile(r"License Number \*", re.I))

        self.add_new_aircraft_button = page.get_by_role("button", name=re.compile(r"Add New Aircraft", re.I))
        self.aircraft_make_input = page.get_by_role("textbox", name=re.compile(r"Make \*", re.I))
        self.aircraft_model_input = page.get_by_role("textbox", name=re.compile(r"Model \*", re.I))
        self.aircraft_faa_reg_input = page.get_by_role("textbox", name=re.compile(r"FAA Registration # \*", re.I))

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
            radio.first.scroll_into_view_if_needed()
            radio.first.click(force=True)
            self.page.wait_for_timeout(150)

        if self.same_as_facility_checkbox.first.is_visible():
            self.same_as_facility_checkbox.first.click()

        self.manager_first_name_input.first.fill(f_name)
        self.manager_last_name_input.first.fill(l_name)
        self.kendo_masked.fill(self.manager_phone_input, ph)
        self.manager_email_input.first.fill(em)

        if self.applicant_owns_yes.first.is_visible():
            self.applicant_owns_yes.first.click(force=True)
            self.page.wait_for_timeout(500)

        self.fill_missing_alternate_and_emergency_contacts()

        expect(self.facility_type_div.first).to_be_visible(timeout=15000)
        return self

    def fill_facility_type_and_surfaces(
        self,
        facility_use: str = "Public Use",
        facility_type: str = "Airport",
        ownership: str = "None",
    ) -> "DA1Page":
        """Selects Facility Use, Facility Type, Ownership via KendoDropdown, and Surface checkboxes."""
        self.logger.info(f"Selecting Facility Type details: {facility_use}, {facility_type}, {ownership}")
        self.kendo_dropdown.select_option(self.facility_use_dropdown.first, facility_use)
        self._wait_for_loader()
        self.kendo_dropdown.select_option(self.facility_type_dropdown.first, facility_type)
        self._wait_for_loader()

        if self.ownership_dropdown.count() > 0 and self.ownership_dropdown.first.is_visible():
            self.kendo_dropdown.select_option(self.ownership_dropdown.first, ownership)
            self._wait_for_loader()

        for cb in (self.asphalt_checkbox, self.turf_checkbox):
            if cb.first.is_visible():
                cb.first.click()

        if facility_use.strip().lower() == "special use":
            self._fill_special_use_fields()

        return self

    def _fill_special_use_fields(self) -> None:
        """Fills extra Airport Question, Pilot, and Aircraft details required for Special Use."""
        self.logger.info("Filling Special Use extra fields (Airport Question, Pilot, Aircraft)")
        if self.airport_question_radio.first.is_visible(timeout=5000):
            self.airport_question_radio.first.scroll_into_view_if_needed()
            self.airport_question_radio.first.click()

        # Add New Pilot
        self.add_new_pilot_button.first.scroll_into_view_if_needed()
        self.add_new_pilot_button.first.wait_for(state="visible", timeout=15000)
        self.add_new_pilot_button.first.click()
        self.pilot_name_input.first.wait_for(state="visible", timeout=15000)
        self.pilot_name_input.first.fill(fake.name())
        self.pilot_rating_input.first.fill(str(fake.random_int(1, 5)))
        self.pilot_license_input.first.fill(fake.numerify("LIC#####"))
        self.save_kendo_modal()

        # Add New Aircraft
        self.add_new_aircraft_button.first.scroll_into_view_if_needed()
        self.add_new_aircraft_button.first.wait_for(state="visible", timeout=15000)
        self.add_new_aircraft_button.first.click()
        self.aircraft_make_input.first.wait_for(state="visible", timeout=15000)
        self.aircraft_make_input.first.fill(fake.random_element(["Cessna", "Piper", "Beechcraft"]))
        self.aircraft_model_input.first.fill(fake.bothify("M-###"))
        self.aircraft_faa_reg_input.first.fill(fake.bothify("N#####"))
        self.save_kendo_modal()
