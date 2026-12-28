import re
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA2Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-2 Permit Transfer.
    Inherits shared listing, smart fill-if-empty helpers, KendoControls
    (kendo_dropdown, kendo_masked, kendo_dialog), PDF uploads, and submit from ApplicationBasePage.
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # DA-2 Trigger & License Type Radio
        self.da2_card_text = page.get_by_text("DA-2 Permit Transfer", exact=False)
        self.apply_da2_button = page.locator("#Apply_DA2")
        self.facility_license_radio = page.get_by_text("Facility License", exact=True)
        self.activity_license_radio = page.get_by_text("Activity License", exact=True)
        self.facility_or_activity_name_update = page.get_by_role(
            "textbox", name=re.compile(r"Facility or Activity Name", re.I)
        )

        # Manager Preferred Mailing Address
        self.manager_first_name = page.locator("#ManagerFirstName")
        self.manager_last_name = page.locator("#ManagerLastName")
        self.manager_phone = page.locator("#ManagerPhoneNumber")
        self.manager_email = page.locator("#ManagerEmail")
        self.manager_address1 = page.locator("#ManagerAddress1")
        self.manager_municipality = page.locator("#ManagerMunicipality")
        self.manager_state_dropdown = page.locator(
            "#facilityUpdateDIv span.k-widget.k-dropdown:has-text('--Select State--'), "
            "#facilityUpdateDIv span.k-widget.k-dropdown"
        )
        self.manager_zip = page.locator("#ManagerZipCode")

        # Property Ownership
        self.property_owner_name = page.locator("#PropertyOwnerName")
        self.property_owner_phone = page.locator("#PropertyOwnerPhone")
        self.property_owner_email = page.get_by_role("textbox", name=re.compile(r"Property Owner Email \*", re.I))

        # Alternate Contact
        self.alternate_first_name = page.get_by_role("textbox", name=re.compile(r"Alternate First Name \*", re.I))
        self.alternate_last_name = page.get_by_role("textbox", name=re.compile(r"Alternate Last Name \*", re.I))
        self.alternate_phone = page.locator("#AlternatePhoneNumber")
        self.alternate_address1 = page.locator("#AlternateAddress1")
        self.alternate_email = page.get_by_role("textbox", name=re.compile(r"Alternate Email \*", re.I))
        self.alternate_municipality = page.locator("#AlternateMunicipality")
        self.alternate_zip = page.locator("#AlternateZIPCode")

        # Emergency Contact
        self.emergency_first_name = page.get_by_role("textbox", name=re.compile(r"Emergency First Name \*", re.I))
        self.emergency_last_name = page.get_by_role("textbox", name=re.compile(r"Emergency Last Name \*", re.I))
        self.emergency_phone = page.locator("#EmergencyPhone")
        self.emergency_address1 = page.locator("#EmergencyAddress1")
        self.emergency_email = page.get_by_role("textbox", name=re.compile(r"Emergency Email \*", re.I))
        self.emergency_municipality = page.locator("#EmergencyMunicipality")
        self.emergency_state_dropdown = page.locator(
            "#FacilityUpdateInfoDiv span.k-widget.k-dropdown:has-text('--Select State--'), "
            "#FacilityUpdateInfoDiv span.k-widget.k-dropdown"
        )
        self.emergency_zip = page.locator("#EmergencyZipCode")

        # Base Contact Information (Activity License)
        self.base_first_name = page.get_by_role("textbox", name=re.compile(r"Base Contact First Name \*", re.I))
        self.base_last_name = page.locator("#BaseLastName")
        self.base_phone = page.locator("#BasePhone")
        self.base_emergency_cell = page.locator("#BaseEmergencyCell")
        self.base_email = page.locator("#BaseEmail")

        # Activity Contact Information (Activity License)
        self.activity_first_name = page.get_by_role("textbox", name=re.compile(r"Activity Contact First Name \*", re.I))
        self.activity_last_name = page.locator("#ActivityLastName")
        self.activity_phone = page.locator("#ActivityContactPhone")
        self.activity_email = page.locator("#ActivityEmail")

        # Operating Schedule (Activity License)
        self.sunday_label = page.get_by_text("Sunday", exact=True)
        self.sunday_hours_from = page.locator("#SundayHoursFrom")
        self.sunday_hours_to = page.locator("#SundayHoursTo")
        self.all_months_checkbox = page.locator(".d-inline-flex > .k-checkbox-label, label:has-text('All Months')")
        self.anticipated_ops_input = page.locator("#AllMonths")
        self.customer_comments_input = page.get_by_role("textbox", name=re.compile(r"Customer Comments", re.I))

    def open_da2_application(self) -> "DA2Page":
        """Navigates to Applications Listing, verifies DA-2 card, and clicks #Apply_DA2."""
        self.open_applications_listing()
        self.da2_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da2_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da2_button.first.click()
        self._wait_for_loader()
        self.manager_address1.first.wait_for(state="visible", timeout=30000)
        self._wait_for_loader()
        self.page.wait_for_timeout(1500)
        return self

    def select_license_type(self, license_type: str = "Facility License") -> "DA2Page":
        """Switches between 'Facility License' and 'Activity License' and waits for form reload."""
        if "activity" in license_type.lower():
            self.logger.info("Selecting 'Activity License' radio on DA-2 form")
            self.activity_license_radio.first.scroll_into_view_if_needed()
            self.activity_license_radio.first.click()
            self._wait_for_loader()
            self.page.wait_for_timeout(1500)
        self.fill_if_empty(self.facility_or_activity_name_update, f"{fake.company()} Activity")
        return self

    def fill_missing_manager_and_owner_details(self) -> "DA2Page":
        """Fills only empty fields in Manager Preferred Mailing Address and Property Ownership."""
        self.logger.info("Filling any empty Manager & Property Ownership fields on DA-2 form")
        self.fill_if_empty(self.manager_first_name, fake.first_name())
        self.fill_if_empty(self.manager_last_name, fake.last_name())
        self.kendo_masked.fill(self.manager_phone, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.manager_email, fake.email(), is_email=True)
        self.fill_if_empty(self.manager_address1, fake.street_address())
        self.fill_if_empty(self.manager_municipality, fake.city())
        self.select_kendo_if_default(self.manager_state_dropdown, "NJ")
        self.fill_if_empty(self.manager_zip, fake.numerify("08###"))

        self.fill_if_empty(self.property_owner_name, fake.company())
        self.kendo_masked.fill(self.property_owner_phone, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.property_owner_email, fake.email(), is_email=True)
        return self

    def fill_missing_alternate_and_emergency_contacts(self) -> "DA2Page":
        """Fills only empty fields in Alternate Contact and Emergency Contact sections."""
        self.logger.info("Filling any empty Alternate & Emergency Contact fields on DA-2 form")
        self.fill_if_empty(self.alternate_first_name, fake.first_name())
        self.fill_if_empty(self.alternate_last_name, fake.last_name())
        self.kendo_masked.fill(self.alternate_phone, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.alternate_address1, fake.street_address())
        self.fill_if_empty(self.alternate_email, fake.email(), is_email=True)
        self.fill_if_empty(self.alternate_municipality, fake.city())
        self.fill_if_empty(self.alternate_zip, fake.numerify("08###"))

        self.fill_if_empty(self.emergency_first_name, fake.first_name())
        self.fill_if_empty(self.emergency_last_name, fake.last_name())
        self.kendo_masked.fill(self.emergency_phone, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.emergency_address1, fake.street_address())
        self.fill_if_empty(self.emergency_email, fake.email(), is_email=True)
        self.fill_if_empty(self.emergency_municipality, fake.city())
        self.select_kendo_if_default(self.emergency_state_dropdown, "NJ")
        self.fill_if_empty(self.emergency_zip, fake.numerify("08###"))

        self.fill_all_default_dropdowns(r"--\s*Select State\s*--", "NJ")
        return self

    def fill_activity_contacts_and_schedule(self) -> "DA2Page":
        """Fills empty Base Contact, Activity Contact, and Operating Schedule fields for Activity License."""
        self.logger.info("Filling empty Base Contact, Activity Contact, and Operating Schedule fields")

        self.fill_if_empty(self.base_first_name, fake.first_name())
        self.fill_if_empty(self.base_last_name, fake.last_name())
        self.kendo_masked.fill(self.base_phone, fake.numerify("973555####"), only_if_empty=True)
        self.kendo_masked.fill(self.base_emergency_cell, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.base_email, fake.email(), is_email=True)

        self.fill_if_empty(self.activity_first_name, fake.first_name())
        self.fill_if_empty(self.activity_last_name, fake.last_name())
        self.kendo_masked.fill(self.activity_phone, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.activity_email, fake.email(), is_email=True)

        if self.sunday_label.count() > 0 and self.sunday_label.first.is_visible():
            self.sunday_label.first.scroll_into_view_if_needed()
            if not self.sunday_hours_from.first.is_visible():
                self.sunday_label.first.click()
                self.page.wait_for_timeout(300)

            if self.kendo_masked.fill(self.sunday_hours_from, "1100", min_digits=4, digits_only=True):
                sunday_row = self.sunday_hours_from.first.locator("xpath=ancestor::div[contains(@class,'row')][1]")
                ampm_dropdowns = sunday_row.locator("span.k-widget.k-dropdown:visible")
                if ampm_dropdowns.count() >= 2:
                    ampm_dropdowns.nth(0).scroll_into_view_if_needed()
                    self.kendo_dropdown.select_option(ampm_dropdowns.nth(0), "AM")
                    self.page.wait_for_timeout(300)
                    # Select PM BEFORE filling '02:00' so blur validation never sees '02:00 AM < 11:00 AM'
                    ampm_dropdowns.nth(1).scroll_into_view_if_needed()
                    self.kendo_dropdown.select_option(ampm_dropdowns.nth(1), "PM")
                    self.page.wait_for_timeout(300)
                    self.kendo_masked.fill(self.sunday_hours_to, "0200", min_digits=4, digits_only=True)
                    self.page.wait_for_timeout(300)
                    self.kendo_dialog.handle_alert(pattern=r"earlier|alert", button_text="OK")

        if self.all_months_checkbox.count() > 0 and self.all_months_checkbox.first.is_visible():
            self.all_months_checkbox.first.scroll_into_view_if_needed()
            self.all_months_checkbox.first.click()

        if self.anticipated_ops_input.count() > 0 and self.anticipated_ops_input.first.is_visible():
            self.anticipated_ops_input.first.fill(str(fake.random_int(5, 25)))
        self.fill_if_empty(self.customer_comments_input, fake.sentence(nb_words=6))
        return self
