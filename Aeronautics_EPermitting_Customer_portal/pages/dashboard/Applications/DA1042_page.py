import re
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA1042Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-1042 Aeronautical Activity License.
    Supports 'Aerial Application', 'Aerial Advertising', and 'Sport Parachute Center'.
    Delegates all Kendo UI interactions to self.kendo_dropdown, self.kendo_masked, and self.kendo_dialog.
    """

    ACTIVITY_AERIAL_APPLICATION = "Aerial Application"
    ACTIVITY_AERIAL_ADVERTISING = "Aerial Advertising"
    ACTIVITY_SPORT_PARACHUTE = "Sport Parachute Center"

    def __init__(self, page: Page):
        super().__init__(page)

        # Trigger & Core Sections
        self.da1042_card_text = page.get_by_text("DA-1042 Aeronautical Activity", exact=False)
        self.apply_da1042_button = page.locator("#Apply_DA1042")
        self.form_scroll = page.locator(".rulis-cp-app-form-scroll")
        self.business_office_div = page.locator("#div_BusinessOffice")
        self.appendix_div = page.locator("#div_DA1042AppendixA")

        # Activity, Aircraft Type & History Details
        self.airplane_option = page.get_by_text("Airplane", exact=True)
        self.helicopter_option = page.get_by_text("Helicopter", exact=True)
        self.yes_radios = page.get_by_text("Yes", exact=True)
        self.nj_license_details = page.locator("#DetailsNJlicense")
        self.suspended_details = page.locator("#DetailsSuspended")

        # Business Office & Base Contact
        self.office_yes = self.business_office_div.get_by_text("Yes", exact=True)
        self.office_airport_dropdown = self.business_office_div.locator("span.k-widget.k-dropdown:visible")
        self.base_first_name = page.get_by_role("textbox", name=re.compile(r"Base Contact First Name \*", re.I))
        self.base_last_name = page.get_by_role("textbox", name=re.compile(r"^Last Name \*$", re.I))
        self.base_phone = page.locator("#BasePhone")
        self.emergency_cell = page.locator("#EmergencyCell")
        self.base_email = page.get_by_role("textbox", name=re.compile(r"^Email \*$", re.I))
        self.activity_name = page.locator("#ActivityName")

        # Buttons for Child Modals
        self.add_location_btn = page.get_by_role("button", name=re.compile(r"Add Location and Facility", re.I))
        self.add_pilot_btn = page.get_by_text("Add Additional Pilots", exact=False)
        self.add_aircraft_btn = page.get_by_text("Add Additional Aircraft", exact=False)

    def open_da1042_application(self) -> "DA1042Page":
        """Navigates to Applications Listing, verifies DA-1042 card, and clicks #Apply_DA1042."""
        self.open_applications_listing()
        self.da1042_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da1042_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da1042_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self._wait_for_loader()
        return self

    def select_activity_and_office_details(self, activity_type: str = ACTIVITY_AERIAL_APPLICATION) -> "DA1042Page":
        """Selects Activity Type, aircraft types, history radios, Business Office airport (1st option), and Base Contact."""
        self.logger.info(f"Selecting DA-1042 Activity Type: '{activity_type}'")
        activity_opt = self.page.get_by_text(activity_type, exact=True).first
        activity_opt.scroll_into_view_if_needed()
        activity_opt.wait_for(state="visible", timeout=15000)
        activity_opt.click(force=True)
        self._wait_for_loader()
        self.page.wait_for_timeout(400)

        for opt in (self.airplane_option, self.helicopter_option):
            if opt.count() > 0 and opt.first.is_visible():
                opt.first.click(force=True)
                self.page.wait_for_timeout(150)

        if self.yes_radios.count() > 0 and self.yes_radios.nth(0).is_visible():
            self.yes_radios.nth(0).click(force=True)
            self.fill_if_empty(self.nj_license_details, fake.sentence(nb_words=3))

        suspended_no = self.page.locator(
            "input[id^='SuspendedRevokedDenied'][value='No'], input[name='SuspendedRevokedDenied'][value='No']"
        ).first
        suspended_no_lbl = self.page.locator("label[for^='SuspendedRevokedDenied']").filter(
            has_text=re.compile(r"^\s*No\s*$", re.I)
        ).first
        if suspended_no_lbl.count() > 0 and suspended_no_lbl.is_visible():
            suspended_no_lbl.scroll_into_view_if_needed()
            suspended_no_lbl.click(force=True)
        if suspended_no.count() > 0 and not suspended_no.is_checked():
            self.js_click(suspended_no)
            suspended_no.dispatch_event("change")

        if self.office_yes.count() > 0 and self.office_yes.first.is_visible():
            self.office_yes.first.scroll_into_view_if_needed()
            self.office_yes.first.click(force=True)
            self._wait_for_loader()
            self.page.wait_for_timeout(500)

        try:
            self.office_airport_dropdown.first.wait_for(state="visible", timeout=10000)
            self.kendo_dropdown.select_first_visible_option(
                self.office_airport_dropdown.first,
                placeholder_pattern=r"--\s*Select",
                retries=4,
            )
            self._wait_for_loader()
        except Exception as exc:
            self.logger.warning(f"Airport Name dropdown selection skipped: {exc}")

        self.fill_if_empty(self.base_first_name, fake.first_name())
        self.fill_if_empty(self.base_last_name, fake.last_name())
        self.kendo_masked.fill(self.base_phone, fake.numerify("973555####"), only_if_empty=True)
        self.kendo_masked.fill(self.emergency_cell, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.base_email, fake.email(), is_email=True)
        self.fill_if_empty(self.activity_name, f"{fake.company()} Activity")
        return self

    def add_location_and_facility(self) -> "DA1042Page":
        """Opens Add Location and Facility modal, selects 1st facility, fills Faker contact & Sunday schedule."""
        if self.add_location_btn.count() == 0 or not self.add_location_btn.first.is_visible():
            return self

        self.logger.info("Adding DA-1042 Location and Facility")
        self.add_location_btn.first.scroll_into_view_if_needed()
        self.add_location_btn.first.click()
        self._wait_for_loader()
        self.modal_container.wait_for(state="visible", timeout=15000)

        facility_ddl = self.modal_container.locator("span.k-widget.k-dropdown:visible").first
        if facility_ddl.count() > 0 and facility_ddl.is_visible():
            self.kendo_dropdown.select_first_visible_option(facility_ddl)
            self._wait_for_loader()

        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Elevation \(MSL\) \*", re.I)),
            str(fake.random_int(10, 500)),
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Activity Contact First Name \*", re.I)),
            fake.first_name(),
        )
        self.fill_if_empty(self.modal_container.locator("#LastName"), fake.last_name())
        self.kendo_masked.fill(self.modal_container.locator("#ActivityContactPhone"), fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.modal_container.locator("#Email"), fake.email(), is_email=True)

        for month in ("Jan", "Feb"):
            m_lbl = self.modal_container.get_by_text(month, exact=True).first
            if m_lbl.count() > 0 and m_lbl.is_visible():
                m_lbl.click(force=True)

        ops_input = self.modal_container.locator("#AnticipatednumberofOperations")
        if ops_input.count() > 0 and ops_input.first.is_visible():
            ops_input.first.fill(str(fake.random_int(5, 25)))

        sunday_lbl = self.modal_container.get_by_text("Sunday", exact=True).first
        if sunday_lbl.count() > 0 and sunday_lbl.is_visible():
            sunday_lbl.scroll_into_view_if_needed()
            sunday_lbl.click(force=True)
            self.page.wait_for_timeout(300)
            self.kendo_masked.fill(self.modal_container.locator("#SundayHoursFrom"), "0200", min_digits=4, digits_only=True)
            self.kendo_masked.fill(self.modal_container.locator("#SundayHoursTo"), "0400", min_digits=4, digits_only=True)

        self.kendo_dialog.save_modal()
        self._wait_for_loader()
        self.kendo_dialog.handle_alert(pattern=r"alert|confirm|ok|hours|day", button_text="OK")
        return self

    def fill_appendix_questions(self) -> "DA1042Page":
        """Answers visible Appendix A / B / C radio questions and fills required textareas with Faker."""
        if self.appendix_div.count() > 0 and self.appendix_div.first.is_visible():
            radios = self.appendix_div.locator(".k-radio-label:visible")
            if radios.count() > 0:
                radios.first.scroll_into_view_if_needed()
                radios.first.click(force=True)

        # Answer visible Aeronautical Activity Questions & Appendix A radios cleanly
        self.answer_yes_no_by_label(
            (r"require an FAA waiver", r"require an FAA form 337", r"NJDEP Certification of Pesticide Application"),
            answer="No",
        )

        # Fill any empty visible Appendix B textarea (banner towing briefing) with Faker
        appendix_b_textarea = self.page.locator("#div_DA1042AppendixB textarea:visible, textarea:visible")
        for idx in range(appendix_b_textarea.count()):
            ta = appendix_b_textarea.nth(idx)
            if ta.is_visible() and ta.is_editable():
                current = (ta.input_value() or "").strip()
                if not current:
                    ta.scroll_into_view_if_needed()
                    ta.fill(fake.sentence(nb_words=10))
        return self

    def add_additional_pilot_and_aircraft(self) -> "DA1042Page":
        """Adds one Additional Pilot and one Additional Aircraft record using Faker and NJ address defaults."""
        if self.add_pilot_btn.count() > 0 and self.add_pilot_btn.first.is_visible():
            self.logger.info("Adding DA-1042 Additional Pilot")
            self.add_pilot_btn.first.scroll_into_view_if_needed()
            self.add_pilot_btn.first.click()
            self._wait_for_loader()
            self.modal_container.wait_for(state="visible", timeout=15000)

            self.fill_if_empty(self.modal_container.get_by_label("Name *", exact=True), fake.name())
            self.fill_if_empty(self.modal_container.get_by_label("License # *"), fake.numerify("LIC#####"))
            self.fill_if_empty(self.modal_container.get_by_label("Rating *"), str(fake.random_int(1, 5)))
            self.fill_if_empty(self.modal_container.get_by_label("Address *"), self.DEFAULT_ADDRESS)
            self.fill_if_empty(self.modal_container.get_by_label("Municipality *"), self.DEFAULT_MUNICIPALITY)
            self.fill_if_empty(self.modal_container.locator("#ZIPCode"), self.DEFAULT_ZIP_CODE)
            self.kendo_dialog.save_modal()
            self._wait_for_loader()

        if self.add_aircraft_btn.count() > 0 and self.add_aircraft_btn.first.is_visible():
            self.logger.info("Adding DA-1042 Additional Aircraft")
            self.add_aircraft_btn.first.scroll_into_view_if_needed()
            self.add_aircraft_btn.first.click()
            self._wait_for_loader()
            self.modal_container.wait_for(state="visible", timeout=15000)

            self.fill_if_empty(self.modal_container.locator("#Make"), fake.random_element(["Cessna", "Piper", "Beechcraft"]))
            self.fill_if_empty(self.modal_container.locator("#ModelField"), fake.bothify("M-###"))
            self.fill_if_empty(self.modal_container.locator("#FAARegistration"), fake.bothify("N#####"))
            self.fill_if_empty(self.modal_container.locator("#RegisteredOwnerName"), fake.name())
            self.fill_if_empty(self.modal_container.locator("#Address"), self.DEFAULT_ADDRESS)
            self.fill_if_empty(self.modal_container.get_by_label("Municipality *"), self.DEFAULT_MUNICIPALITY)
            self.fill_if_empty(self.modal_container.locator("#AirZIPCode"), self.DEFAULT_ZIP_CODE)
            self.kendo_dialog.save_modal()
            self._wait_for_loader()
        return self

