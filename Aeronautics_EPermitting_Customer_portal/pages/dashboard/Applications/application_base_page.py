import os
import re
from typing import Optional
from faker import Faker
from playwright.sync_api import Locator, Page, expect
from pages.core.base_page import BasePage
from utils.config import Config

fake = Faker("en_US")


class ApplicationBasePage(BasePage):
    """
    Shared Base Page for all Aeronautics E-Permitting Applications (DA1, DA2, etc.).
    Encapsulates common application listing navigation, hardcoded NJ location/GIS fields,
    dummy PDF generation/uploads, certification/submission, and error verification.
    All Kendo UI interactions delegate to decoupled KendoControls (self.kendo_dropdown, self.kendo_dialog).
    """

    DEFAULT_PDF_FILENAME: str = "dummy_application_upload.pdf"

    # Hardcoded exact NJ location & GIS coordinates
    DEFAULT_ADDRESS: str = "2064 Oak Tree Rd"
    DEFAULT_COUNTY: str = "Middlesex"
    DEFAULT_MUNICIPALITY: str = "Edison Township"
    DEFAULT_ZIP_CODE: str = "08820"
    DEFAULT_LONGITUDE: str = "74-22-30.5733W"
    DEFAULT_LATITUDE: str = "40-34-33.2415N"

    def __init__(self, page: Page):
        super().__init__(page)

        # Shared Navigation & Applications Listing
        self.create_application_card = page.get_by_text("Create Application", exact=True)
        self.applications_header = page.get_by_text("Applications", exact=True)
        self.applications_listing_body = page.locator(".rulis-cp-app-listing-body")

        # Shared Facility Location & GIS Coordinate Fields
        self.facility_name_input = page.locator("#FacilityName")
        self.facility_address_input = page.locator("#FacilityAddress1")
        self.county_dropdown = page.locator(
            "#facility_InfoDiv span.k-widget.k-dropdown:has(#FacilityCounty), #facility_InfoDiv span[aria-owns='FacilityCounty_listbox']"
        )
        self.municipality_dropdown = page.locator(
            "#facility_InfoDiv span.k-widget.k-dropdown:has(#FacilityMunicipality), #facility_InfoDiv span[aria-owns='FacilityMunicipality_listbox']"
        )
        self.facility_zip_input = page.locator("#FacilityZipCode")
        self.longitude_input = page.locator("#Longitude")
        self.latitude_input = page.locator("#Latitude")

        # Shared File Uploads, Certification, Modals & Submit
        self.upload_widgets = page.locator(".k-upload")
        self.modal_container = page.locator(".k-window:visible, .k-dialog:visible").last
        self.ack_checkbox = page.locator("#ack-checkbox")
        self.ack_label = page.locator("label[for='ack-checkbox']")
        self.certification_checkbox = page.locator(".k-checkbox-wrap > .k-checkbox-label")
        self.last_reference_id: Optional[str] = None

        # Shared Manager Contact (DA-1 & DA-2)
        self.manager_first_name = page.locator("#ManagerFirstName")
        self.manager_last_name = page.locator("#ManagerLastName")
        self.manager_phone = page.locator("#ManagerPhoneNumber")
        self.manager_email = page.locator("#ManagerEmail")

        # Shared Alternate Contact (DA-1 & DA-2)
        self.alternate_first_name = page.get_by_role("textbox", name=re.compile(r"Alternate First Name \*", re.I))
        self.alternate_last_name = page.get_by_role("textbox", name=re.compile(r"Alternate Last Name \*", re.I))
        self.alternate_phone = page.locator("#AlternatePhoneNumber, #AlternatePhone")
        self.alternate_address1 = page.locator("#AlternateAddress1")
        self.alternate_email = page.get_by_role("textbox", name=re.compile(r"Alternate Email \*", re.I))
        self.alternate_municipality = page.locator("#AlternateMunicipality")
        self.alternate_zip = page.locator("#AlternateZIPCode, #AlternateZipCode")

        # Shared Emergency Contact (DA-1 & DA-2)
        self.emergency_first_name = page.get_by_role("textbox", name=re.compile(r"Emergency First Name \*", re.I))
        self.emergency_last_name = page.get_by_role("textbox", name=re.compile(r"Emergency Last Name \*", re.I))
        self.emergency_phone = page.locator("#EmergencyPhone, #EmergencyPhoneNumber")
        self.emergency_address1 = page.locator("#EmergencyAddress1")
        self.emergency_email = page.get_by_role("textbox", name=re.compile(r"Emergency Email \*", re.I))
        self.emergency_municipality = page.locator("#EmergencyMunicipality")
        self.emergency_state_dropdown = page.locator(
            "#FacilityUpdateInfoDiv span.k-widget.k-dropdown:has-text('--Select State--'), "
            "#FacilityUpdateInfoDiv span.k-widget.k-dropdown"
        )
        self.emergency_zip = page.locator("#EmergencyZipCode, #EmergencyZIPCode")
        self.print_name_input = page.locator("#PrintName")
        self.title_input = page.locator("#Title")
        self.submit_request_button = page.locator("#RES_SubmitBtn, button:has-text('Submit Request')")
        self.error_alerts = page.locator(".alert-danger:visible, .field-validation-error:visible, .k-alert-error:visible")

        # Shared Pilot & Aircraft Modals (DA-1 Special Use, DA-5, DA-5S, DA-24)
        self.add_new_pilot_button = page.get_by_role("button", name=re.compile(r"Add New Pilot", re.I))
        self.pilot_name_input = page.get_by_role("textbox", name="Name *", exact=True)
        self.pilot_rating_input = page.get_by_role("textbox", name=re.compile(r"Rating \*", re.I))
        self.pilot_license_input = page.get_by_role("textbox", name=re.compile(r"License Number \*", re.I))

        self.add_new_aircraft_button = page.get_by_role("button", name=re.compile(r"Add New Aircraft", re.I))
        self.aircraft_make_input = page.get_by_role("textbox", name=re.compile(r"Make \*", re.I))
        self.aircraft_model_input = page.get_by_role("textbox", name=re.compile(r"Model \*", re.I))
        self.aircraft_faa_reg_input = page.get_by_role("textbox", name=re.compile(r"FAA Registration # \*", re.I))

    def open_applications_listing(self) -> "ApplicationBasePage":
        """Navigates from Dashboard to Create Application listing."""
        self.logger.info("Opening Create Application listing")
        self._wait_for_loader()
        self.create_application_card.first.wait_for(state="visible", timeout=20000)
        self.create_application_card.first.click()
        self._wait_for_loader()
        try:
            expect(self.applications_header.first).to_be_visible(timeout=15000)
        except AssertionError:
            if self.create_application_card.first.is_visible():
                self.create_application_card.first.click()
                self._wait_for_loader()
            expect(self.applications_header.first).to_be_visible(timeout=20000)
        expect(self.applications_listing_body.first).to_be_visible(timeout=20000)
        return self

    def fill_facility_and_location(
        self,
        facility_name: Optional[str] = None,
        address: str = DEFAULT_ADDRESS,
        county: str = DEFAULT_COUNTY,
        municipality: str = DEFAULT_MUNICIPALITY,
        zip_code: str = DEFAULT_ZIP_CODE,
        longitude: str = DEFAULT_LONGITUDE,
        latitude: str = DEFAULT_LATITUDE,
    ) -> "ApplicationBasePage":
        """Fills Facility Name (Faker) and hardcoded NJ location + Longitude/Latitude."""
        f_name = facility_name or f"{fake.company()} Helipad"
        self.logger.info(
            f"Filling Facility '{f_name}' at '{address}, {municipality}, {county} {zip_code}' "
            f"(Lon={longitude}, Lat={latitude})"
        )

        self.facility_name_input.first.fill(f_name)
        self.facility_address_input.first.fill(address)
        self._wait_for_loader()
        expect(self.county_dropdown.first).to_have_attribute("aria-disabled", "false", timeout=15000)

        if not self.kendo_dropdown.select_option(self.county_dropdown.first, county):
            self.page.wait_for_timeout(1000)
            self.kendo_dropdown.select_option(self.county_dropdown.first, county)
        self._wait_for_loader()

        # Wait for cascading Municipality dropdown to become enabled after County selection
        try:
            expect(self.municipality_dropdown.first).to_have_attribute("aria-disabled", "false", timeout=10000)
        except AssertionError:
            self.logger.info("Municipality still disabled; retrying County selection...")
            self.kendo_dropdown.select_option(self.county_dropdown.first, county)
            self._wait_for_loader()
            expect(self.municipality_dropdown.first).to_have_attribute("aria-disabled", "false", timeout=15000)

        self.kendo_dropdown.select_option(self.municipality_dropdown.first, municipality)
        self.facility_zip_input.first.fill(zip_code)
        self.longitude_input.first.fill(longitude)
        self.latitude_input.first.fill(latitude)
        return self

    def _get_or_create_dummy_pdf(self, filename: Optional[str] = None) -> str:
        """Creates a valid minimal PDF file in testdata/ for Kendo file uploads."""
        testdata_dir = str(Config.TESTDATA_DIR)
        os.makedirs(testdata_dir, exist_ok=True)
        pdf_path = os.path.join(testdata_dir, filename or self.DEFAULT_PDF_FILENAME)
        if not os.path.exists(pdf_path):
            minimal_pdf = (
                b"%PDF-1.4\n"
                b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
                b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
                b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >> endobj\n"
                b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n"
                b"0000000058 00000 n \n0000000115 00000 n \n"
                b"trailer << /Size 4 /Root 1 0 R >>\nstartxref\n190\n%%EOF\n"
            )
            with open(pdf_path, "wb") as f:
                f.write(minimal_pdf)
        return pdf_path

    def upload_supporting_documents(self, pdf_path: Optional[str] = None) -> "ApplicationBasePage":
        """Uploads a unique dummy PDF across every visible Kendo upload widget on the form."""
        count = self.upload_widgets.count()
        self.logger.info(f"Uploading dummy PDFs across {count} Kendo upload widget(s)")

        for idx in range(count):
            widget = self.upload_widgets.nth(idx)
            try:
                if not widget.is_visible():
                    continue
                widget.scroll_into_view_if_needed()
                file_input = widget.locator("input[type='file']").first
                file_path = pdf_path or self._get_or_create_dummy_pdf(filename=f"dummy_doc_{idx + 1}.pdf")
                file_input.set_input_files(file_path)

                # Wait briefly for Kendo async upload to complete ('Done') on this widget
                try:
                    widget.locator(".k-upload-status-total, .k-file-success").first.wait_for(
                        state="visible", timeout=8000
                    )
                except Exception:
                    self.page.wait_for_timeout(500)

                self.kendo_dialog.handle_alert(pattern=r"already|alert", button_text="OK")
            except Exception as exc:
                self.logger.debug(f"Skipping upload widget index {idx}: {exc}")

        self._wait_for_loader()
        return self

    def certify_and_submit(
        self,
        print_name: Optional[str] = None,
        title: Optional[str] = None,
    ) -> "ApplicationBasePage":
        """Checks certification, fills Faker Print Name & Title, submits request, and verifies no errors."""
        p_name = print_name or fake.name()
        p_title = title or fake.job()
        self.logger.info(f"Certifying as '{p_name}' ({p_title}) and submitting Request")

        cert_box = self.ack_label.first if self.ack_label.count() > 0 else self.certification_checkbox.first
        cert_box.scroll_into_view_if_needed()
        cert_box.wait_for(state="visible", timeout=15000)
        if self.ack_checkbox.count() == 0 or not self.ack_checkbox.first.is_checked():
            cert_box.click()
        self.print_name_input.first.scroll_into_view_if_needed()
        self.print_name_input.first.wait_for(state="visible", timeout=15000)

        self.print_name_input.first.fill(p_name)
        self.title_input.first.fill(p_title)
        self.title_input.first.press("Tab")
        self.page.wait_for_timeout(500)

        self.submit_request_button.first.wait_for(state="visible", timeout=15000)
        self.submit_request_button.first.click()
        self._wait_for_loader()

        # Wait for the Success / Reference popup; retry via js_click if sticky footer click didn't fire
        self.last_reference_id = None
        success_dialog = self.page.locator(".k-dialog:visible, .k-window:visible").filter(
            has_text=re.compile(r"Success|Thank you|submission|Customer Reference|payment|submitted|saved", re.I)
        ).first
        try:
            success_dialog.wait_for(state="visible", timeout=10000)
        except Exception:
            self.logger.info("Retrying Submit Request click via JS...")
            self.js_click(self.submit_request_button.first)
            self._wait_for_loader()
            success_dialog.wait_for(state="visible", timeout=30000)
        self._wait_for_loader()

        dialog_text = success_dialog.inner_text()
        ref_match = re.search(r"#?(APG\d+)", dialog_text, re.I)
        if ref_match:
            self.last_reference_id = ref_match.group(1)
            self.logger.info(f"Captured Customer Reference ID: {self.last_reference_id}")

        ok_btn = success_dialog.locator("button, a, .k-button").filter(
            has_text=re.compile(r"^\s*OK\s*$", re.I)
        ).first
        ok_btn.wait_for(state="visible", timeout=10000)
        self.page.wait_for_timeout(300)
        ok_btn.click(force=True, no_wait_after=True)
        self._wait_for_loader()
        return self

    def verify_redirected_to_dashboard(self, timeout_ms: int = 30000) -> "ApplicationBasePage":
        """Verifies redirect back to the Home/Dashboard page after confirming submission."""
        self.page.wait_for_url(re.compile(r".*CustomerPortalDashboard", re.I), timeout=timeout_ms)
        expect(self.create_application_card.first).to_be_visible(timeout=timeout_ms)
        self.logger.info(f"Redirected to Dashboard: {self.page.url}")
        return self

    # ------------------------------------------------------------------
    # Shared Smart Form Helpers (Reusable Across DA1, DA2, etc.)
    # All Kendo UI operations live in pages/core/kendo_controls.py.
    # ------------------------------------------------------------------
    def answer_yes_no_by_label(self, label_patterns: tuple, answer: str = "No") -> None:
        """Selects Yes/No radio option inside the row matching each visible question label."""
        for pattern in label_patterns:
            q_lbl = self.page.locator("label").filter(has_text=re.compile(pattern, re.I))
            if q_lbl.count() > 0 and q_lbl.first.is_visible():
                option = q_lbl.first.locator("xpath=ancestor::div[contains(@class,'row')][1]").locator(
                    "label.k-radio-label"
                ).filter(has_text=re.compile(rf"^\s*{re.escape(answer)}\s*$", re.I)).first
                if option.count() > 0 and option.is_visible():
                    option.scroll_into_view_if_needed()
                    option.click(force=True)

    def fill_if_empty(self, locator: Locator, value: str, is_email: bool = False) -> None:
        """Fills a text input only if empty (or invalid email when is_email=True); preserves valid values."""
        if locator.count() == 0:
            return
        target = locator.first
        if not target.is_visible() or not target.is_editable():
            return
        current = (target.input_value() or "").strip()
        if not current or (is_email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", current)):
            target.scroll_into_view_if_needed()
            target.fill(value)

    def fill_missing_alternate_and_emergency_contacts(self) -> "ApplicationBasePage":
        """Fills only empty Alternate Contact and Emergency Contact fields using Faker (shared by DA-1 & DA-2)."""
        self.logger.info("Filling any empty Alternate & Emergency Contact fields")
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
        self.kendo_dropdown.select_if_default(self.emergency_state_dropdown, "NJ")
        self.fill_if_empty(self.emergency_zip, fake.numerify("08###"))

        self.kendo_dropdown.fill_all_default_dropdowns(r"--\s*Select State\s*--", "NJ")
        return self

    def add_pilot_and_aircraft(self, require_visible: bool = False) -> "ApplicationBasePage":
        """Adds one Pilot and one Aircraft record using Faker (shared by DA-1, DA-5, DA-5S, DA-24)."""
        self.logger.info("Adding Pilot and Aircraft records")
        if require_visible or (
            self.add_new_pilot_button.count() > 0 and self.add_new_pilot_button.first.is_visible()
        ):
            self.add_new_pilot_button.first.scroll_into_view_if_needed()
            self.add_new_pilot_button.first.wait_for(state="visible", timeout=15000)
            self.add_new_pilot_button.first.click()
            self.pilot_name_input.first.wait_for(state="visible", timeout=15000)
            self.pilot_name_input.first.fill(fake.name())
            self.pilot_rating_input.first.fill(str(fake.random_int(1, 5)))
            self.pilot_license_input.first.fill(fake.numerify("LIC#####"))
            self.kendo_dialog.save_modal()
            self._wait_for_loader()

        if require_visible or (
            self.add_new_aircraft_button.count() > 0 and self.add_new_aircraft_button.first.is_visible()
        ):
            self.add_new_aircraft_button.first.scroll_into_view_if_needed()
            self.add_new_aircraft_button.first.wait_for(state="visible", timeout=15000)
            self.add_new_aircraft_button.first.click()
            self.aircraft_make_input.first.wait_for(state="visible", timeout=15000)
            self.aircraft_make_input.first.fill(fake.random_element(["Cessna", "Piper", "Beechcraft"]))
            self.aircraft_model_input.first.fill(fake.bothify("M-###"))
            self.aircraft_faa_reg_input.first.fill(fake.bothify("N#####"))
            self.kendo_dialog.save_modal()
            self._wait_for_loader()
        return self

    def verify_no_errors(self) -> "ApplicationBasePage":
        """Verifies zero visible validation or alert errors."""
        if self.error_alerts.count() > 0:
            errors = [t.strip() for t in self.error_alerts.all_inner_texts() if t.strip()]
            self.logger.error(f"Visible validation/alert errors: {errors}")
            assert not errors, f"Expected no validation/alert errors, but found: {errors}"
        expect(self.error_alerts).to_have_count(0, timeout=5000)
        return self

