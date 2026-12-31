import re
from datetime import datetime, timedelta
from typing import Optional
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA5Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-5 / DA-5S / DA-24 Temporary Facility.
    Delegates all Kendo UI interactions to self.kendo_dropdown, self.kendo_datepicker,
    self.kendo_masked, and self.kendo_dialog.
    """

    APP_TYPE_DA5 = "DA 5"
    APP_TYPE_DA5S = "DA 5S"
    APP_TYPE_DA24 = "DA 24"

    def __init__(self, page: Page):
        super().__init__(page)

        # Trigger & Core Sections
        self.da5_card_text = page.get_by_text("DA-5 Temporary Aeronautical", exact=False)
        self.apply_da5_button = page.locator("#Apply_DA5")
        self.form_scroll = page.locator(".rulis-cp-app-form-scroll")
        self.facility_type_div = page.locator("#facility_TypeDiv")
        self.facility_type_dropdown = page.locator("#facility_TypeDiv span.k-widget.k-dropdown")

        # Dates & Times of Operation
        self.date_inputs = page.locator("input[data-role='datepicker']")
        self.time_limited_yes = page.get_by_text("Yes", exact=True)
        self.time_from_input = page.get_by_role("textbox", name=re.compile(r"Time of Operations - From", re.I))
        self.time_to_input = page.get_by_role("textbox", name=re.compile(r"Time of Operations - To", re.I))

        # Aeronautical Activity & Purpose
        self.aero_activity_no = page.locator("#AeroActivityDiv").get_by_text("No", exact=True)
        self.purpose_input = page.get_by_role("textbox", name=re.compile(r"Purpose \*", re.I))

        # Facility and Location Modal ("Add New")
        self.add_new_location_btn = page.locator("#TempFacilityAddNew")
        self.modal_container = page.locator(".k-window:visible, .k-dialog:visible").last
        self.city_input = page.locator("#cityname")
        self.loc_zip_input = page.locator("#LocZipCode")
        self.owner_phone_input = page.locator("#comphone")
        self.owner_city_input = page.locator("#PropertyOwnerCityname")
        self.owner_zip_input = page.locator("#PropertyOwnerZipcode")

        # Public Event & Safety Checklist (Pilot & Aircraft inherited from ApplicationBasePage)
        self.public_event_no = page.locator("#isPublicEventDiv").get_by_text("No", exact=True)
        self.checklist_first_radio = page.locator(".row.py-1 > .col-md-2 > div > .k-radio-label")

    def open_da5_application(self) -> "DA5Page":
        """Navigates to Applications Listing, verifies DA-5 card, and clicks #Apply_DA5."""
        self.open_applications_listing()
        self.da5_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da5_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da5_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self.facility_type_div.first.wait_for(state="visible", timeout=20000)
        self._wait_for_loader()
        return self

    def select_application_type(self, application_type: str = APP_TYPE_DA5) -> "DA5Page":
        """Selects DA 5, DA 5S, or DA 24 Application Type card/radio and waits for partial reload."""
        self.logger.info(f"Selecting DA-5 Application Type: '{application_type}'")
        card = self.page.get_by_text(application_type, exact=True).first
        card.scroll_into_view_if_needed()
        card.wait_for(state="visible", timeout=15000)
        card.click(force=True)
        self._wait_for_loader()

        header_map = {
            self.APP_TYPE_DA5S: "Special Temporary",
            self.APP_TYPE_DA24: "Special Landing Strip",
        }
        expected_header = header_map.get(application_type)
        if expected_header:
            self.page.get_by_text(expected_header, exact=False).first.wait_for(state="visible", timeout=20000)

        self._wait_for_loader()
        self.page.wait_for_timeout(500)
        self.kendo_dialog.handle_alert(pattern=r"alert|confirm|note|ok", button_text="OK")
        return self

    def select_facility_type(self) -> "DA5Page":
        """Always selects the 1st available option in Facility Type if visible."""
        if self.facility_type_dropdown.count() > 0 and self.facility_type_dropdown.first.is_visible():
            self.logger.info("Selecting 1st option in DA-5 Facility Type dropdown")
            self.kendo_dropdown.select_first_visible_option(self.facility_type_dropdown.first)
            self._wait_for_loader()
        return self

    def fill_dates_and_purpose(self, days_ahead: int = 20) -> "DA5Page":
        """Sets From=today, To=today + days_ahead (15-20+ days future), specific times, and Purpose."""
        from_date = datetime.today()
        from_str = from_date.strftime("%m/%d/%Y")
        to_str = (from_date + timedelta(days=days_ahead)).strftime("%m/%d/%Y")
        self.logger.info(f"Filling DA-5 dates: From={from_str}, To={to_str} (+{days_ahead} days)")

        if self.date_inputs.count() >= 2:
            for idx, value in ((0, from_str), (1, to_str)):
                inp = self.date_inputs.nth(idx)
                inp.scroll_into_view_if_needed()
                inp_id = inp.get_attribute("id")
                if not (inp_id and self.kendo_datepicker.set_date_by_id(inp_id, value)):
                    inp.fill(value)
                    inp.press("Tab")
                self.page.wait_for_timeout(200)
                if not (inp.input_value() or "").strip():
                    inp.fill(value)
                    inp.dispatch_event("change")
                    inp.press("Tab")
                    self.page.wait_for_timeout(200)
            self.kendo_dialog.handle_alert(pattern=r"date|days|alert|ok", button_text="OK")

        if self.time_limited_yes.count() > 0 and self.time_limited_yes.first.is_visible():
            self.time_limited_yes.first.click(force=True)
            self.fill_if_empty(self.time_from_input, "08:00")
            self.fill_if_empty(self.time_to_input, "17:00")

        if self.aero_activity_no.count() > 0 and self.aero_activity_no.first.is_visible():
            self.aero_activity_no.first.scroll_into_view_if_needed()
            self.aero_activity_no.first.click(force=True)
            self.kendo_dialog.handle_alert(pattern=r"alert|confirm|note|ok", button_text="OK")

        self.fill_if_empty(self.purpose_input, fake.sentence(nb_words=5))
        return self

    def add_facility_location(self, facility_name: Optional[str] = None) -> "DA5Page":
        """Opens the Facility and Location modal, selects 1st facility (or fills empty NJ fields), and saves."""
        if self.add_new_location_btn.count() == 0 or not self.add_new_location_btn.first.is_visible():
            return self

        self.logger.info("Opening DA-5 Facility and Location modal")
        self.add_new_location_btn.first.scroll_into_view_if_needed()
        self.add_new_location_btn.first.click()
        self._wait_for_loader()
        try:
            self.modal_container.wait_for(state="visible", timeout=6000)
        except Exception:
            self.js_click(self.add_new_location_btn.first)
            self._wait_for_loader()
            self.modal_container.wait_for(state="visible", timeout=15000)

        # Select "No" for "Will this operation take place at a licensed facility?" via JS + change (no scroll delay)
        modal_no_label = self.modal_container.locator("label.k-radio-label").filter(
            has_text=re.compile(r"^\s*No\s*$", re.I)
        ).first
        if modal_no_label.count() > 0:
            modal_no_for = modal_no_label.get_attribute("for")
            if modal_no_for:
                no_input = self.modal_container.locator(f"input[id='{modal_no_for}']").first
                if no_input.count() > 0 and not no_input.is_checked():
                    self.js_click(no_input)
                    no_input.dispatch_event("change")
                    self.page.wait_for_timeout(400)
            else:
                self.js_click(modal_no_label)
                self.page.wait_for_timeout(400)

        # Fill manual location/owner fields only when visible and editable
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Actual Landing Location \*", re.I)),
            f"{fake.company()} Landing Area",
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Address Line 1 \*", re.I)),
            self.DEFAULT_ADDRESS,
        )
        self.fill_if_empty(self.city_input, self.DEFAULT_MUNICIPALITY)
        self.fill_if_empty(self.loc_zip_input, self.DEFAULT_ZIP_CODE)
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Longitude \*", re.I)),
            self.DEFAULT_LONGITUDE,
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Latitude \*", re.I)),
            self.DEFAULT_LATITUDE,
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Property Owner Name \*", re.I)),
            fake.company(),
        )
        self.kendo_masked.fill(self.owner_phone_input, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Property Owner Email \*", re.I)),
            fake.email(),
            is_email=True,
        )
        self.fill_if_empty(
            self.modal_container.get_by_role("textbox", name=re.compile(r"Address 1 \*", re.I)),
            fake.street_address(),
        )
        self.fill_if_empty(self.owner_city_input, fake.city())
        self.kendo_dropdown.select_if_default(
            self.modal_container.locator("span.k-widget.k-dropdown:visible").filter(
                has_text=re.compile(r"--\s*Select State\s*--", re.I)
            ),
            "NJ",
        )
        self.fill_if_empty(self.owner_zip_input, fake.numerify("08###"))

        self.kendo_dialog.save_modal()
        self._wait_for_loader()
        return self

    def fill_event_and_checklist(self) -> "DA5Page":
        """Sets Public Event = No, answers checklist rows, and answers DA 24 agriculture question."""
        if self.public_event_no.count() > 0 and self.public_event_no.first.is_visible():
            self.public_event_no.first.scroll_into_view_if_needed()
            self.public_event_no.first.click(force=True)

        for idx in range(self.checklist_first_radio.count()):
            radio = self.checklist_first_radio.nth(idx)
            if radio.is_visible():
                radio.scroll_into_view_if_needed()
                radio.click(force=True)

        # DA 24 extra required questions under Operational Information
        for q_pattern in (
            r"agriculture aircraft operator certificate",
            r"NJDEP Pesticide Applicators Certification",
        ):
            q_label = self.page.locator("label").filter(has_text=re.compile(q_pattern, re.I))
            if q_label.count() > 0 and q_label.first.is_visible():
                q_no = q_label.first.locator("xpath=ancestor::div[contains(@class,'row')][1]").locator(
                    "label.k-radio-label"
                ).filter(has_text=re.compile(r"^\s*No\s*$", re.I)).first
                if q_no.count() > 0 and q_no.is_visible():
                    q_no.scroll_into_view_if_needed()
                    q_no.click(force=True)
        return self
