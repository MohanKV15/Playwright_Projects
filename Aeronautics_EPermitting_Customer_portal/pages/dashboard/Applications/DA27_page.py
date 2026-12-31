import re
from datetime import datetime, timedelta
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA27Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-27 Aerial Exhibition.
    Inherits shared listing, smart form helpers, PDF uploads, and certification/submission
    from ApplicationBasePage; delegates all Kendo UI interactions to self.kendo_*.
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # Trigger & Core Sections
        self.da27_card_text = page.get_by_text("DA-27 Aerial Exhibition", exact=False)
        self.apply_da27_button = page.locator("#Apply_DA27")
        self.form_scroll = page.locator(".rulis-cp-app-form-scroll")
        self.event_info_div = page.locator("#EventInfoDiv")
        self.staging_div = page.locator("#div_DA27StagingLocation1")
        self.staging_loc_div = page.locator("#StagingLocaDiv")
        self.location_info_div = page.locator("#LocationInfoDiv")

        # Event Type & Info
        self.air_show_option = page.get_by_text("Air Show", exact=True)
        self.acrobatics_option = page.get_by_text("Aerial Acrobatics", exact=True)
        self.event_info_yes = self.event_info_div.get_by_text("Yes", exact=True)
        self.event_info_no = self.event_info_div.get_by_text("No", exact=True)
        self.date_inputs = page.locator("input[data-role='datepicker']")

        # Staging Location ("No" manual fields) & Event Location
        self.staging_no = self.staging_loc_div.get_by_text("No", exact=True)
        self.staging_muni_dropdown = self.staging_loc_div.locator("span.k-widget.k-dropdown:visible")
        self.no_radios = page.get_by_text("No", exact=True)
        self.event_location_input = page.locator("#LocationofEvent")
        self.event_address1_input = page.locator("#AddressLine1")
        self.event_muni_dropdown = self.location_info_div.locator("span.k-widget.k-dropdown:visible")
        self.event_zip_input = page.locator("#EventFacilityZipCode")
        self.event_email_input = page.locator("#Email")
        self.event_phone_input = page.locator("#PhoneNumber")

        # Staging Location & Property Owner
        self.staging_yes = self.staging_div.get_by_text("Yes", exact=True)
        self.staging_facility_dropdown = self.staging_div.locator("span.k-widget.k-dropdown")
        self.yes_radios = page.get_by_text("Yes", exact=True)
        self.owner_first_name = page.locator("#OwnerFirstName")
        self.owner_last_name = page.locator("#LastName")
        self.owner_address1 = page.locator("#PropertyOwnerAddressLine1")
        self.owner_municipality = page.locator("#PropertyOwnerMunicipality")
        self.owner_zip = page.locator("#PropertyOwnerZipCode")
        self.owner_email = page.locator("#PropertyOwnerEmail")
        self.owner_phone = page.locator("#PropertyOwnerPhoneNumber")
        self.physician_option = page.get_by_text("Physician", exact=True)
        self.airplane_option = page.get_by_text("Airplane", exact=True)

        # Schedule of Events & Pilot Modals (modal_container inherited from ApplicationBasePage)
        self.add_event_button = page.get_by_role("button", name=re.compile(r"Add Event", re.I))
        self.add_pilot_button = page.get_by_role("button", name=re.compile(r"Add Pilot", re.I))
        self.schedule_time_input = page.locator("#ScheduleTime")

    def open_da27_application(self) -> "DA27Page":
        """Navigates to Applications Listing, verifies DA-27 card, and clicks #Apply_DA27."""
        self.open_applications_listing()
        self.da27_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da27_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da27_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self.event_info_div.first.wait_for(state="visible", timeout=20000)
        self._wait_for_loader()
        return self

    def fill_event_info(self, is_yes_flow: bool = True, days_ahead: int = 20) -> "DA27Page":
        """Selects Air Show / Aerial Acrobatics, Yes/No in EventInfoDiv, and Duration From=today to To=+20 days."""
        self.logger.info(f"Filling DA-27 Event Information (is_yes_flow={is_yes_flow})")
        for opt in (self.air_show_option, self.acrobatics_option):
            if opt.count() > 0 and opt.first.is_visible():
                opt.first.scroll_into_view_if_needed()
                opt.first.click(force=True)
                self.page.wait_for_timeout(150)

        event_radio = self.event_info_yes if is_yes_flow else self.event_info_no
        if event_radio.count() > 0 and event_radio.first.is_visible():
            event_radio.first.scroll_into_view_if_needed()
            event_radio.first.click(force=True)
            self._wait_for_loader()
            self.page.wait_for_timeout(300)

        from_date = datetime.today()
        from_str = from_date.strftime("%m/%d/%Y")
        to_str = (from_date + timedelta(days=days_ahead)).strftime("%m/%d/%Y")

        if self.date_inputs.count() >= 2:
            self.kendo_datepicker.set_date_verified(self.date_inputs.nth(0), from_str)
            self.kendo_datepicker.set_date_verified(self.date_inputs.nth(1), to_str)
            self.kendo_dialog.handle_alert(pattern=r"date|days|alert|ok", button_text="OK")
        return self

    def fill_staging_and_owner_details(self, is_yes_flow: bool = True) -> "DA27Page":
        """Fills Staging & Event Location (Yes=licensed facility, No=manual NJ address/GIS), Owner, Physician & Airplane."""
        self.logger.info(f"Filling DA-27 Staging/Event Location & Owner details (is_yes_flow={is_yes_flow})")
        if is_yes_flow:
            if self.staging_yes.count() > 0 and self.staging_yes.first.is_visible():
                self.staging_yes.first.scroll_into_view_if_needed()
                self.staging_yes.first.click(force=True)
                self._wait_for_loader()
            if self.staging_facility_dropdown.count() > 0 and self.staging_facility_dropdown.first.is_visible():
                self.kendo_dropdown.select_first_visible_option(self.staging_facility_dropdown.first)
                self._wait_for_loader()
            for idx in (2, 3):
                if self.yes_radios.count() > idx and self.yes_radios.nth(idx).is_visible():
                    self.yes_radios.nth(idx).scroll_into_view_if_needed()
                    self.yes_radios.nth(idx).click(force=True)
                    self.page.wait_for_timeout(150)
        else:
            if self.staging_no.count() > 0 and self.staging_no.first.is_visible():
                self.staging_no.first.scroll_into_view_if_needed()
                self.staging_no.first.click(force=True)
                self._wait_for_loader()
            self.fill_if_empty(
                self.staging_loc_div.get_by_role("textbox", name=re.compile(r"License # \*", re.I)),
                fake.bothify("LIC-####"),
            )
            self.fill_if_empty(
                self.staging_loc_div.get_by_role("textbox", name=re.compile(r"Facility Address Line 1 \*", re.I)),
                self.DEFAULT_ADDRESS,
            )
            if self.staging_muni_dropdown.count() > 0 and self.staging_muni_dropdown.first.is_visible():
                self.kendo_dropdown.select_first_visible_option(self.staging_muni_dropdown.first)
                self._wait_for_loader()
            self.fill_if_empty(
                self.staging_loc_div.get_by_role("textbox", name=re.compile(r"ZIP Code \*", re.I)),
                self.DEFAULT_ZIP_CODE,
            )

            if self.no_radios.count() > 2 and self.no_radios.nth(2).is_visible():
                self.no_radios.nth(2).scroll_into_view_if_needed()
                self.no_radios.nth(2).click(force=True)
                self._wait_for_loader()

            self.fill_if_empty(self.event_location_input, f"{fake.company()} Event Site")
            self.fill_if_empty(self.event_address1_input, self.DEFAULT_ADDRESS)
            if self.event_muni_dropdown.count() > 0 and self.event_muni_dropdown.first.is_visible():
                self.kendo_dropdown.select_first_visible_option(self.event_muni_dropdown.first, retries=4)
                self._wait_for_loader()
            self.fill_if_empty(self.event_zip_input, self.DEFAULT_ZIP_CODE)
            self.fill_if_empty(self.longitude_input, self.DEFAULT_LONGITUDE)
            self.fill_if_empty(self.latitude_input, self.DEFAULT_LATITUDE)
            self.fill_if_empty(self.event_email_input, fake.email(), is_email=True)
            self.kendo_masked.fill(self.event_phone_input, fake.numerify("973555####"), only_if_empty=True)

        self.fill_if_empty(self.owner_first_name, fake.first_name())
        self.fill_if_empty(self.owner_last_name, fake.last_name())
        self.fill_if_empty(self.owner_address1, self.DEFAULT_ADDRESS)
        self.fill_if_empty(self.owner_municipality, self.DEFAULT_MUNICIPALITY)
        self.fill_if_empty(self.owner_zip, self.DEFAULT_ZIP_CODE)
        self.fill_if_empty(self.owner_email, fake.email(), is_email=True)
        self.kendo_masked.fill(self.owner_phone, fake.numerify("973555####"), only_if_empty=True)

        for opt in (self.physician_option, self.airplane_option):
            if opt.count() > 0 and opt.first.is_visible():
                opt.first.scroll_into_view_if_needed()
                opt.first.click(force=True)
                self.page.wait_for_timeout(150)
        return self

    def add_schedule_event_and_pilot(self) -> "DA27Page":
        """Adds one Schedule of Events entry and one Pilot entry using Faker."""
        self.logger.info("Adding Schedule of Events & Pilot records on DA-27 form")
        today_str = datetime.today().strftime("%m/%d/%Y")

        # Add Event modal
        self.add_event_button.first.scroll_into_view_if_needed()
        self.add_event_button.first.wait_for(state="visible", timeout=15000)
        self.add_event_button.first.click()
        self._wait_for_loader()
        self.modal_container.wait_for(state="visible", timeout=15000)

        modal_date = self.modal_container.locator("input[data-role='datepicker']").first
        if modal_date.count() > 0 and modal_date.is_visible():
            self.kendo_datepicker.set_date_verified(modal_date, today_str)

        if self.schedule_time_input.count() > 0 and self.schedule_time_input.first.is_visible():
            if not self.kendo_masked.fill(self.schedule_time_input, "1200", min_digits=4, digits_only=True):
                self.fill_if_empty(self.schedule_time_input, "12:00")

        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Pilot's First Name \*", re.I)),
            fake.first_name(),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Pilot's Last Name \*", re.I)),
            fake.last_name(),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Type Of Activity \*", re.I)),
            fake.random_element(["Aerobatic Display", "Flyby", "Precision Landing"]),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Aircraft Type \*", re.I)),
            fake.random_element(["Cessna 172", "Piper PA-28", "Extra 300"]),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"FAA #", re.I)),
            fake.bothify("N#####"),
        )
        self.kendo_dialog.save_modal()
        self._wait_for_loader()

        # Add Pilot modal
        self.add_pilot_button.first.scroll_into_view_if_needed()
        self.add_pilot_button.first.wait_for(state="visible", timeout=15000)
        self.add_pilot_button.first.click()
        self._wait_for_loader()
        self.modal_container.wait_for(state="visible", timeout=15000)

        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Pilot's Name \*", re.I)),
            fake.name(),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Ratings \*", re.I)),
            str(fake.random_int(1, 5)),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Certificate # \*", re.I)),
            fake.numerify("CERT#####"),
        )
        self.kendo_dialog.save_modal()
        self._wait_for_loader()
        return self

