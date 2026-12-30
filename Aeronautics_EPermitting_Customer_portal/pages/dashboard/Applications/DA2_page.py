import re
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA2Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-2 Permit Transfer.
    Inherits shared listing, smart fill-if-empty helpers, KendoControls
    (kendo_dropdown, kendo_masked, kendo_dialog), PDF uploads, and submit from ApplicationBasePage.
    """

    # Hardcoded Operating Schedule defaults (Activity License)
    OPERATING_DAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
    DEFAULT_SCHEDULE_DAY: str = "Sunday"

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
        self.property_owner_email = page.locator("#PropertyOwnerEmail")
        self.property_owner_address1 = page.locator("#OwnerAddress1")
        self.property_owner_municipality = page.locator("#OwnerMunicipality")
        self.property_owner_state_dropdown = page.locator(
            "span.k-widget.k-dropdown:has(#OwnerState), span[aria-owns='OwnerState_listbox']"
        )
        self.property_owner_zip = page.locator("#OwnerZipCode")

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
            earlier_alert = self.page.locator(".k-dialog:visible, .k-window:visible").filter(
                has_text=re.compile(r"cannot be earlier", re.I)
            ).first
            self.page.add_locator_handler(
                earlier_alert,
                lambda dlg: dlg.locator("button, a, .k-button").filter(
                    has_text=re.compile(r"^\s*OK\s*$", re.I)
                ).first.click(force=True),
            )
            self.kendo_dialog.handle_alert(pattern=r"earlier|alert", button_text="OK")
            self._uncheck_all_operating_days()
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
        self.fill_if_empty(self.property_owner_address1, fake.street_address())
        self.fill_if_empty(self.property_owner_municipality, fake.city())
        self.select_kendo_if_default(self.property_owner_state_dropdown, "NJ")
        self.fill_if_empty(self.property_owner_zip, fake.numerify("08###"))
        return self

    def _get_day_checkbox(self, day_label):
        """Returns the checkbox input associated with an Operating Schedule day label."""
        checkbox = day_label.locator("xpath=preceding-sibling::input[@type='checkbox'][1]")
        if checkbox.count() == 0:
            checkbox = day_label.locator("xpath=ancestor::div[1]//input[@type='checkbox'][1]")
        return checkbox

    def _uncheck_all_operating_days(self) -> None:
        """Unchecks all currently checked Operating Schedule days right when the form opens."""
        for day in self.OPERATING_DAYS:
            self.kendo_dialog.handle_alert(pattern=r"earlier|alert", button_text="OK")
            day_label = self.page.get_by_text(day, exact=True).first
            if day_label.count() == 0 or not day_label.is_visible():
                continue
            checkbox = self._get_day_checkbox(day_label)
            if checkbox.count() > 0 and checkbox.first.is_checked():
                self.logger.info(f"Unchecking pre-selected Operating Schedule day: {day}")
                day_label.scroll_into_view_if_needed()
                day_label.click()
                self.page.wait_for_timeout(200)

    def _select_single_operating_day(self, target_day: str) -> None:
        """Ensures only target_day is checked after the rest of the form is filled."""
        self.kendo_dialog.handle_alert(pattern=r"earlier|alert", button_text="OK")
        for day in self.OPERATING_DAYS:
            self.kendo_dialog.handle_alert(pattern=r"earlier|alert", button_text="OK")
            day_label = self.page.get_by_text(day, exact=True).first
            if day_label.count() == 0 or not day_label.is_visible():
                continue

            checkbox = self._get_day_checkbox(day_label)
            is_checked = checkbox.first.is_checked() if checkbox.count() > 0 else False
            if day.lower() != target_day.lower():
                if is_checked:
                    self.logger.info(f"Unchecking Operating Schedule day: {day}")
                    day_label.scroll_into_view_if_needed()
                    day_label.click()
                    self.page.wait_for_timeout(200)
            else:
                hours_from = self.page.locator(f"#{day}HoursFrom")
                if not is_checked or not hours_from.first.is_visible():
                    self.logger.info(f"Checking hardcoded Operating Schedule day: {day}")
                    day_label.scroll_into_view_if_needed()
                    day_label.click()
                    self.page.wait_for_timeout(300)

    def fill_activity_contacts_and_schedule(self, schedule_day: str = DEFAULT_SCHEDULE_DAY) -> "DA2Page":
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

        self._select_single_operating_day(schedule_day)

        hours_from = self.page.locator(f"#{schedule_day}HoursFrom")
        hours_to = self.page.locator(f"#{schedule_day}HoursTo")
        if hours_from.count() > 0 and hours_from.first.is_visible():
            if self.kendo_masked.fill(hours_from, "1100", min_digits=4, digits_only=True):
                day_row = hours_from.first.locator("xpath=ancestor::div[contains(@class,'row')][1]")
                ampm_dropdowns = day_row.locator("span.k-widget.k-dropdown:visible")
                if ampm_dropdowns.count() >= 2:
                    ampm_dropdowns.nth(0).scroll_into_view_if_needed()
                    self.kendo_dropdown.select_option(ampm_dropdowns.nth(0), "AM")
                    self.page.wait_for_timeout(300)
                    # Select PM BEFORE filling '02:00' so blur validation never sees '02:00 AM < 11:00 AM'
                    ampm_dropdowns.nth(1).scroll_into_view_if_needed()
                    self.kendo_dropdown.select_option(ampm_dropdowns.nth(1), "PM")
                    self.page.wait_for_timeout(300)
                    self.kendo_masked.fill(hours_to, "0200", min_digits=4, digits_only=True)
                    self.page.wait_for_timeout(300)
                    self.kendo_dialog.handle_alert(pattern=r"earlier|alert", button_text="OK")

        if self.all_months_checkbox.count() > 0 and self.all_months_checkbox.first.is_visible():
            self.all_months_checkbox.first.scroll_into_view_if_needed()
            all_months_input = self.all_months_checkbox.first.locator(
                "xpath=preceding-sibling::input[@type='checkbox'][1]"
            )
            if all_months_input.count() == 0 or not all_months_input.first.is_checked():
                self.all_months_checkbox.first.click()

        if self.anticipated_ops_input.count() > 0 and self.anticipated_ops_input.first.is_visible():
            self.anticipated_ops_input.first.fill(str(fake.random_int(5, 25)))
        self.fill_if_empty(self.customer_comments_input, fake.sentence(nb_words=6))
        return self
